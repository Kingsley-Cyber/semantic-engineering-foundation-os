---
name: firetv-control
description: Control a connected Fire TV or Android TV with ADB, recover valid screenshots from noisy ADB output, inject text through ADBKeyboard, and use the configured Hermes auxiliary vision endpoint for screen-driven actions. Use when Codex needs to operate a Fire TV UI, enter text into a TV app, find on-screen text, wait for an element, or automate TV navigation.
---

# Fire TV control

Use `scripts/firetv_control.py`. It discovers the only connected ADB device unless the caller supplies a serial number.

## Preflight

1. Run `adb devices -l` and require exactly one device, or pass `--serial HOST:PORT`.
2. Run `python3 scripts/firetv_control.py --serial HOST:PORT screenshot`.
3. If a screenshot fails, stop and report the ADB error. Do not switch to `uiautomator dump`; Fire TV commonly fails its idle-state check.

The screenshot method uses `adb exec-out screencap -p`, then discards every byte before the PNG signature. The connected Fire TV prepends `Init wrapper sys mutex successful...` before the image. Passing that corrupt stream to vision causes invalid-image failures or provider-side 500s.

## Python API

```python
from firetv_control import FireTV

tv = FireTV(serial="192.168.1.77:5555")
frame = tv.screenshot()
tv.tap(1580, 560)                    # returns immediately
tv.type_text("730116")               # ADBKeyboard broadcast first
found = tv.wait_for("The Movie DB", timeout=30)
result = tv.nav_to("The Movie DB", max_steps=8)
```

`tap()` and `key()` start ADB asynchronously, so one slow ADB command does not stall the control loop. `screenshot()`, `input_text()`, and vision calls wait for a response because their result determines the next action.

## Text input

`type_text()` first sends:

```text
adb shell am broadcast -a ADB_INPUT_TEXT --es msg "TEXT"
```

This requires `com.android.adbkeyboard` to be installed and an editable field to have focus. A successful broadcast confirms delivery to ADBKeyboard, not that the app accepted the text. Capture a frame or use `wait_for()` when the screen must prove the result.

Use the coordinate fallback only when the caller supplies a measured keyboard map. Custom keyboards move keys between layouts, so the script does not invent coordinates.

## Vision routing

`locate()`, `wait_for()`, and `nav_to()` read `~/.hermes/config.yaml` at runtime. They call the configured `auxiliary.vision` OpenAI-compatible endpoint directly, so each frame avoids a full Claude CLI turn. Override the endpoint only when needed with `FIRETV_VISION_BASE_URL`, `FIRETV_VISION_MODEL`, and `FIRETV_VISION_API_KEY`.

`nav_to()` takes one bounded action per frame: tap visible target text, press one direction, select, wait, or stop. It validates vision-provided coordinates against the display size and stops after `max_steps`; it does not blindly loop.

## CLI

```text
python3 scripts/firetv_control.py --serial 192.168.1.77:5555 screenshot
python3 scripts/firetv_control.py --serial 192.168.1.77:5555 type "730116"
python3 scripts/firetv_control.py --serial 192.168.1.77:5555 wait-for "The Movie DB" --timeout 30
python3 scripts/firetv_control.py --serial 192.168.1.77:5555 nav-to "The Movie DB" --max-steps 8
```

## Verify

```text
python3 -m py_compile scripts/firetv_control.py
python3 scripts/firetv_control.py --serial HOST:PORT screenshot
```
