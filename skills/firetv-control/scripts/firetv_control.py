#!/usr/bin/env python3
"""ADB and Hermes-vision control primitives for one Fire TV device."""

from __future__ import annotations

import argparse
import base64
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import time
from typing import Any, Mapping, Sequence
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ADB_KEYBOARD_PACKAGE = "com.android.adbkeyboard"
VALID_NAV_KEYS = {"up", "down", "left", "right", "center", "back", "home"}
ANDROID_KEYCODES = {
    "up": "KEYCODE_DPAD_UP",
    "down": "KEYCODE_DPAD_DOWN",
    "left": "KEYCODE_DPAD_LEFT",
    "right": "KEYCODE_DPAD_RIGHT",
    "center": "KEYCODE_DPAD_CENTER",
    "back": "KEYCODE_BACK",
    "home": "KEYCODE_HOME",
}


class FireTVError(RuntimeError):
    """Raised when a device command or vision call cannot produce a safe result."""


@dataclass(frozen=True)
class VisionConfig:
    """OpenAI-compatible image endpoint configured for Hermes auxiliary vision."""

    base_url: str
    model: str
    api_key: str = ""


@dataclass(frozen=True)
class VisionDecision:
    """One model recommendation for the next UI action."""

    action: str
    x: int | None = None
    y: int | None = None
    key: str | None = None
    confidence: float = 0.0
    reason: str = ""


def _decode_yaml_scalar(value: str) -> str:
    """Decode the simple scalar forms used by Hermes auxiliary config."""
    value = value.split(" #", 1)[0].strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def load_hermes_vision_config(path: Path | None = None) -> VisionConfig:
    """Load only the flat auxiliary.vision values required by this script."""
    config_path = path or Path.home() / ".hermes" / "config.yaml"
    try:
        lines = config_path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise FireTVError(f"Cannot read Hermes config at {config_path}: {exc}") from exc

    in_auxiliary = False
    in_vision = False
    values: dict[str, str] = {}
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        key, separator, raw_value = line.strip().partition(":")
        if not separator:
            continue
        if indent == 0:
            in_auxiliary = key == "auxiliary"
            in_vision = False
            continue
        if in_auxiliary and indent == 2:
            in_vision = key == "vision"
            continue
        if in_vision and indent >= 4 and key in {"base_url", "model", "api_key"}:
            values[key] = _decode_yaml_scalar(raw_value)
        elif in_vision and indent <= 2:
            in_vision = False

    base_url = os.environ.get("FIRETV_VISION_BASE_URL", values.get("base_url", "")).strip()
    model = os.environ.get("FIRETV_VISION_MODEL", values.get("model", "")).strip()
    api_key = os.environ.get("FIRETV_VISION_API_KEY", values.get("api_key", "")).strip()
    if not base_url or not model:
        raise FireTVError(
            "No OpenAI-compatible Hermes auxiliary.vision endpoint is configured. "
            "Set auxiliary.vision.base_url and model, or FIRETV_VISION_BASE_URL and FIRETV_VISION_MODEL."
        )
    return VisionConfig(base_url=base_url, model=model, api_key=api_key)


class HermesVision:
    """Direct, small request client for the configured Hermes vision backend."""

    def __init__(self, config: VisionConfig | None = None, timeout: float = 15.0) -> None:
        self.config = config or load_hermes_vision_config()
        self.timeout = timeout

    @property
    def completions_url(self) -> str:
        base = self.config.base_url.rstrip("/")
        return f"{base}/chat/completions" if base.endswith("/v1") else f"{base}/v1/chat/completions"

    def ask_image(self, image_path: Path, prompt: str, max_tokens: int = 240) -> str:
        """Ask the vision endpoint about one PNG and return its content text."""
        image = image_path.read_bytes()
        if not image.startswith(PNG_SIGNATURE):
            raise FireTVError(f"{image_path} is not a valid PNG screenshot")
        payload = {
            "model": self.config.model,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {
                        "url": "data:image/png;base64," + base64.b64encode(image).decode("ascii"),
                    }},
                ],
            }],
            "temperature": 0,
            "max_tokens": max_tokens,
        }
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"
        request = Request(
            self.completions_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read(500).decode("utf-8", errors="replace")
            raise FireTVError(f"Vision endpoint returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise FireTVError(f"Vision endpoint request failed: {exc}") from exc
        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise FireTVError("Vision endpoint returned no completion content") from exc
        if isinstance(content, list):
            content = "".join(
                item.get("text", "") for item in content if isinstance(item, dict)
            )
        if not isinstance(content, str) or not content.strip():
            raise FireTVError("Vision endpoint returned an empty completion")
        return content.strip()


class FireTV:
    """Control one Fire TV with ADB and the local Hermes vision route."""

    def __init__(
        self,
        serial: str | None = None,
        *,
        adb: str = "adb",
        vision: HermesVision | None = None,
        adb_timeout: float = 12.0,
    ) -> None:
        self.adb = adb
        self.serial = serial or self._discover_serial()
        self.vision = vision or HermesVision()
        self.adb_timeout = adb_timeout
        self._screen_size: tuple[int, int] | None = None

    def _discover_serial(self) -> str:
        completed = subprocess.run(
            [self.adb, "devices"], capture_output=True, text=True, timeout=self.adb_timeout,
        )
        if completed.returncode != 0:
            raise FireTVError(f"ADB device discovery failed: {completed.stderr.strip()}")
        devices = []
        for line in completed.stdout.splitlines()[1:]:
            fields = line.split()
            if len(fields) >= 2 and fields[1] == "device":
                devices.append(fields[0])
        if len(devices) != 1:
            raise FireTVError(
                f"Expected exactly one connected ADB device, found {len(devices)}. Pass serial= explicitly."
            )
        return devices[0]

    def _adb_args(self, *args: str) -> list[str]:
        return [self.adb, "-s", self.serial, *args]

    def _run_adb(self, *args: str, timeout: float | None = None) -> subprocess.CompletedProcess[str]:
        try:
            completed = subprocess.run(
                self._adb_args(*args), capture_output=True, text=True,
                timeout=timeout or self.adb_timeout,
            )
        except subprocess.TimeoutExpired as exc:
            raise FireTVError(f"ADB command timed out: {' '.join(args[:3])}") from exc
        if completed.returncode != 0:
            error = (completed.stderr or completed.stdout).strip()
            raise FireTVError(f"ADB command failed: {error or 'unknown ADB error'}")
        return completed

    def _run_shell(self, *args: str, timeout: float | None = None) -> subprocess.CompletedProcess[str]:
        command = " ".join(shlex.quote(str(arg)) for arg in args)
        return self._run_adb("shell", command, timeout=timeout)

    def screen_size(self) -> tuple[int, int]:
        """Read and cache the physical screen size reported by Android."""
        if self._screen_size is not None:
            return self._screen_size
        output = self._run_shell("wm", "size").stdout
        match = re.search(r"Physical size:\s*(\d+)x(\d+)", output)
        if not match:
            raise FireTVError(f"Cannot parse Fire TV screen size: {output.strip()}")
        self._screen_size = (int(match.group(1)), int(match.group(2)))
        return self._screen_size

    def screenshot(self, output_path: str | Path | None = None) -> Path:
        """Capture a valid PNG, removing any text inserted before the PNG stream."""
        try:
            capture = subprocess.run(
                self._adb_args("exec-out", "screencap", "-p"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=self.adb_timeout,
            )
        except subprocess.TimeoutExpired as exc:
            raise FireTVError("ADB screenshot timed out") from exc
        if capture.returncode != 0:
            error = capture.stderr.decode("utf-8", errors="replace").strip()
            raise FireTVError(f"ADB screenshot failed: {error or 'unknown ADB error'}")
        offset = capture.stdout.find(PNG_SIGNATURE)
        if offset < 0:
            prefix = capture.stdout[:160].decode("utf-8", errors="replace").strip()
            raise FireTVError(f"ADB screenshot has no PNG payload: {prefix}")
        png = capture.stdout[offset:]
        if output_path is None:
            stamp = time.strftime("%Y%m%d-%H%M%S")
            output = Path(tempfile.gettempdir()) / f"firetv-{stamp}-{time.time_ns()}.png"
        else:
            output = Path(output_path).expanduser()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(png)
        return output

    def tap(self, x: int, y: int) -> None:
        """Send a touch event without waiting for a potentially stuck ADB shell."""
        width, height = self.screen_size()
        if not (0 <= x < width and 0 <= y < height):
            raise FireTVError(f"Tap ({x}, {y}) is outside the {width}x{height} display")
        command = " ".join(shlex.quote(part) for part in ("input", "tap", str(x), str(y)))
        subprocess.Popen(
            self._adb_args("shell", command),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    def key(self, key: str) -> None:
        """Send one remote key without waiting for ADB."""
        normalized = key.lower().removeprefix("keycode_")
        if normalized not in VALID_NAV_KEYS:
            raise FireTVError(f"Unsupported navigation key: {key}")
        command = " ".join(shlex.quote(part) for part in ("input", "keyevent", ANDROID_KEYCODES[normalized]))
        subprocess.Popen(
            self._adb_args("shell", command),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    def adb_keyboard_available(self) -> bool:
        """Return whether the required ADBKeyboard package is installed."""
        completed = self._run_shell("pm", "path", ADB_KEYBOARD_PACKAGE)
        return bool(completed.stdout.strip())

    def input_text(self, text: str) -> None:
        """Inject text through ADBKeyboard into the field that currently has focus."""
        if not text:
            return
        if not self.adb_keyboard_available():
            raise FireTVError(f"{ADB_KEYBOARD_PACKAGE} is not installed")
        self._run_shell(
            "am", "broadcast", "-a", "ADB_INPUT_TEXT", "--es", "msg", text,
            timeout=self.adb_timeout,
        )

    def type_text(
        self,
        text: str,
        *,
        keyboard_map: Mapping[str, Sequence[int]] | None = None,
        submit: Sequence[int] | None = None,
        key_delay: float = 0.12,
    ) -> str:
        """Prefer ADBKeyboard. Use measured coordinates only if broadcast delivery fails."""
        try:
            self.input_text(text)
            return "adbkeyboard"
        except FireTVError:
            if keyboard_map is None:
                raise
        for character in text:
            coordinate = keyboard_map.get(character)
            if coordinate is None or len(coordinate) != 2:
                raise FireTVError(f"No measured keyboard coordinate for {character!r}")
            self.tap(int(coordinate[0]), int(coordinate[1]))
            time.sleep(key_delay)
        if submit is not None:
            if len(submit) != 2:
                raise FireTVError("submit must contain exactly two coordinates")
            self.tap(int(submit[0]), int(submit[1]))
        return "coordinates"

    def _parse_decision(self, response: str) -> VisionDecision:
        """Extract one strict JSON action from a model response."""
        candidates = [response]
        candidates.extend(re.findall(r"\{(?:[^{}]|\{[^{}]*\})*\}", response, flags=re.DOTALL))
        for candidate in candidates:
            candidate = candidate.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            try:
                data = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if not isinstance(data, dict):
                continue
            action = str(data.get("action", "")).lower()
            if action not in {"tap", "key", "wait", "not_found", "done"}:
                continue
            try:
                confidence = float(data.get("confidence", 0))
            except (TypeError, ValueError):
                confidence = 0.0
            x = data.get("x")
            y = data.get("y")
            key = data.get("key")
            return VisionDecision(
                action=action,
                x=int(x) if isinstance(x, (int, float, str)) and str(x).isdigit() else None,
                y=int(y) if isinstance(y, (int, float, str)) and str(y).isdigit() else None,
                key=str(key).lower() if key is not None else None,
                confidence=confidence,
                reason=str(data.get("reason", ""))[:240],
            )
        raise FireTVError(f"Vision response did not contain a valid action JSON: {response[:300]}")

    def locate(self, target_text: str, screenshot: Path | None = None) -> VisionDecision:
        """Find visible target text and return a tap action or not_found."""
        frame = screenshot or self.screenshot()
        width, height = self.screen_size()
        prompt = (
            f"Find the exact visible UI text {target_text!r} in this {width}x{height} Fire TV screenshot. "
            "If it is selectable, return only JSON: "
            '{"action":"tap","x":INTEGER,"y":INTEGER,"confidence":0.0-1.0,"reason":"short"}. '
            "Use the center of the selectable tile or row, in full screenshot pixels. "
            "If the exact text is absent, return only JSON: "
            '{"action":"not_found","confidence":0.0-1.0,"reason":"short"}. '
            "Do not guess a partial string."
        )
        return self._parse_decision(self.vision.ask_image(frame, prompt))

    def wait_for(self, target_text: str, timeout: float = 30.0, interval: float = 1.0) -> VisionDecision:
        """Poll recovered screenshots until target text becomes tappable or time expires."""
        deadline = time.monotonic() + timeout
        last_reason = "no screenshots captured"
        while time.monotonic() < deadline:
            decision = self.locate(target_text)
            if decision.action == "tap":
                return decision
            last_reason = decision.reason or "target text is not visible"
            time.sleep(interval)
        raise FireTVError(f"Timed out waiting for {target_text!r}: {last_reason}")

    def nav_to(
        self,
        target_text: str,
        *,
        max_steps: int = 8,
        settle_seconds: float = 0.8,
    ) -> list[VisionDecision]:
        """Use one vision-guided action per screenshot until the target is selected or stopped."""
        if max_steps < 1:
            raise FireTVError("max_steps must be at least 1")
        width, height = self.screen_size()
        history: list[VisionDecision] = []
        for _ in range(max_steps):
            frame = self.screenshot()
            prompt = (
                f"Control a {width}x{height} Fire TV UI. Goal: select the exact item {target_text!r}. "
                "Inspect the screenshot. Return only one JSON object. If the target is visible, use "
                '{"action":"tap","x":INTEGER,"y":INTEGER,"confidence":0.0-1.0,"reason":"short"}. '
                "If it is not visible but one directional remote action is justified, use "
                '{"action":"key","key":"up|down|left|right|center|back|home","confidence":0.0-1.0,"reason":"short"}. '
                "If the screen is changing, use {\"action\":\"wait\",\"confidence\":0.0-1.0,\"reason\":\"short\"}. "
                "If there is no safe next action, use {\"action\":\"not_found\",\"confidence\":0.0-1.0,\"reason\":\"short\"}. "
                "Never invent text or coordinates."
            )
            decision = self._parse_decision(self.vision.ask_image(frame, prompt))
            history.append(decision)
            if decision.action == "tap":
                if decision.x is None or decision.y is None:
                    raise FireTVError("Vision selected tap without coordinates")
                self.tap(decision.x, decision.y)
                return history
            if decision.action == "key":
                if decision.key not in VALID_NAV_KEYS:
                    raise FireTVError(f"Vision selected an unsupported key: {decision.key}")
                self.key(decision.key)
            elif decision.action in {"not_found", "done"}:
                return history
            time.sleep(settle_seconds)
        return history


def _print_result(value: Any) -> None:
    if isinstance(value, Path):
        print(json.dumps({"screenshot": str(value)}))
    elif isinstance(value, VisionDecision):
        print(json.dumps(asdict(value)))
    elif isinstance(value, list) and all(isinstance(item, VisionDecision) for item in value):
        print(json.dumps([asdict(item) for item in value]))
    else:
        print(json.dumps({"result": value}))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", help="ADB serial. Auto-detect when exactly one device is connected.")
    parser.add_argument("--adb", default="adb", help="ADB executable path")
    subcommands = parser.add_subparsers(dest="command", required=True)
    screenshot_parser = subcommands.add_parser("screenshot")
    screenshot_parser.add_argument("--out", help="PNG destination")
    tap_parser = subcommands.add_parser("tap")
    tap_parser.add_argument("x", type=int)
    tap_parser.add_argument("y", type=int)
    key_parser = subcommands.add_parser("key")
    key_parser.add_argument("key", choices=sorted(VALID_NAV_KEYS))
    type_parser = subcommands.add_parser("type")
    type_parser.add_argument("text")
    wait_parser = subcommands.add_parser("wait-for")
    wait_parser.add_argument("target_text")
    wait_parser.add_argument("--timeout", type=float, default=30.0)
    nav_parser = subcommands.add_parser("nav-to")
    nav_parser.add_argument("target_text")
    nav_parser.add_argument("--max-steps", type=int, default=8)
    args = parser.parse_args()
    try:
        tv = FireTV(serial=args.serial, adb=args.adb)
        if args.command == "screenshot":
            result = tv.screenshot(args.out)
        elif args.command == "tap":
            tv.tap(args.x, args.y)
            result = "sent"
        elif args.command == "key":
            tv.key(args.key)
            result = "sent"
        elif args.command == "type":
            result = tv.type_text(args.text)
        elif args.command == "wait-for":
            result = tv.wait_for(args.target_text, timeout=args.timeout)
        else:
            result = tv.nav_to(args.target_text, max_steps=args.max_steps)
    except FireTVError as exc:
        parser.exit(2, f"firetv-control: {exc}\n")
    _print_result(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
