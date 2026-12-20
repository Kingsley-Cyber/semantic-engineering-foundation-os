"""OKF v0.3 helpers: stdlib YAML-subset frontmatter parser + link/footnote checks.

Prefers PyYAML when installed, always falls back to a solid subset parser so
the kit works immediately on any Mac, Linux, or Windows box with Python >= 3.10.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DATE_FIELD_NAMES = {
    "stale_after",
    "created",
    "updated",
    "date",
    "published",
    "verified_at",
    "generated_at",
}

# Date (YYYY-MM-DD) or date-time (RFC-3339 / ISO-8601 profile).
RFC3339_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RFC3339_DATETIME = re.compile(
    r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)

WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
FOOTNOTE_RE = re.compile(r"\[\^([^\]]+)\]")
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")

ALLOWED_STATUS = {"draft", "stable", "deprecated"}


class YamlSubsetError(ValueError):
    pass


def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    out = []
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "'" and not in_double:
            in_single = not in_single
            out.append(ch)
        elif ch == '"' and not in_single:
            if i > 0 and line[i - 1] == "\\":
                out.append(ch)
            else:
                in_double = not in_double
                out.append(ch)
        elif ch == "#" and not in_single and not in_double:
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out).rstrip()


def _quoted_closed(value: str) -> bool:
    """Return True when value is not a quoted scalar, or the quotes close."""
    value = value.strip()
    if not value or value[0] not in "'\"":
        return True
    quote = value[0]
    i = 1
    while i < len(value):
        ch = value[i]
        if quote == '"' and ch == "\\":
            i += 2
            continue
        if ch == quote:
            if quote == "'" and i + 1 < len(value) and value[i + 1] == "'":
                i += 2
                continue
            return value[i + 1 :].strip() == ""
        i += 1
    return False


def _unquote(value: str) -> Any:
    value = value.strip()
    if value == "" or value in (">", "|", ">-", "|-"):
        return value
    if (value.startswith('"') and value.endswith('"') and _quoted_closed(value)) or (
        value.startswith("'") and value.endswith("'") and _quoted_closed(value)
    ):
        inner = value[1:-1]
        if value.startswith('"'):
            inner = (
                inner.replace(r"\"", '"')
                .replace(r"\n", "\n")
                .replace(r"\t", "\t")
                .replace(r"\\", "\\")
            )
        else:
            inner = inner.replace("''", "'")
        return inner
    if value[:1] in "'\"" and not _quoted_closed(value):
        raise YamlSubsetError(f"Unclosed quoted scalar: {value}")
    lower = value.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    if lower in {"null", "~", "none"}:
        return None
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    if value.startswith("[") and value.endswith("]"):
        return _parse_inline_list(value)
    if value.startswith("{") and value.endswith("}"):
        return _parse_inline_dict(value)
    return value


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    in_single = False
    in_double = False
    for ch in text:
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
            continue
        if not in_single and not in_double:
            if ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
                continue
        buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_inline_list(text: str) -> list[Any]:
    inner = text.strip()[1:-1].strip()
    if not inner:
        return []
    return [_unquote(p) for p in _split_top_level(inner, ",") if p != ""]


def _parse_inline_dict(text: str) -> dict[str, Any]:
    inner = text.strip()[1:-1].strip()
    if not inner:
        return {}
    result: dict[str, Any] = {}
    for part in _split_top_level(inner, ","):
        if not part:
            continue
        key, _, val = part.partition(":")
        result[str(_unquote(key.strip()))] = _unquote(val.strip())
    return result


def parse_yaml_subset(text: str) -> Any:
    """Parse a practical YAML subset: scalars, inline lists/dicts, block lists and maps."""
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    # Drop trailing spaces; keep indent.
    lines = [_strip_comment(line.rstrip()) for line in raw_lines]
    # Remove fully empty lines but remember they can end a block; filter later.

    def indent_of(line: str) -> int:
        return len(line) - len(line.lstrip(" "))

    def parse_block(index: int, min_indent: int) -> tuple[Any, int]:
        # Skip blank lines
        while index < len(lines) and lines[index].strip() == "":
            index += 1
        if index >= len(lines):
            return None, index
        ind = indent_of(lines[index])
        if ind < min_indent:
            return None, index
        if lines[index].lstrip().startswith("- "):
            return parse_list(index, ind)
        return parse_map(index, ind)

    def parse_list(index: int, list_indent: int) -> tuple[list[Any], int]:
        items: list[Any] = []
        while index < len(lines):
            line = lines[index]
            if line.strip() == "":
                index += 1
                continue
            ind = indent_of(line)
            if ind < list_indent:
                break
            if ind > list_indent and not line.lstrip().startswith("- "):
                # continuation belonging to previous item should have been consumed
                break
            if not line.lstrip().startswith("- "):
                break
            if ind != list_indent:
                break
            payload = line.lstrip()[2:]  # after '- '
            # Case: `- key: value` or `- key:` (nested map item).
            # A colon is a mapping separator only when a space or the end follows it.
            map_sep = False
            if payload and not payload.startswith(("[", "{", "'", '"')):
                sep_at = payload.find(":")
                map_sep = sep_at > 0 and (sep_at == len(payload) - 1 or payload[sep_at + 1] == " ")
            if map_sep:
                key, _, rest = payload.partition(":")
                key = key.strip()
                rest = rest.strip()
                item: dict[str, Any] = {}
                if rest:
                    item[key] = _unquote(rest)
                    index += 1
                else:
                    # nested value on following lines
                    child, index = parse_block(index + 1, list_indent + 1)
                    item[key] = child
                # More keys on the same list item (standard YAML is indented 2 past "- ").
                peek = index
                while peek < len(lines) and lines[peek].strip() == "":
                    peek += 1
                if peek < len(lines):
                    peek_ind = indent_of(lines[peek])
                    if peek_ind > list_indent and not lines[peek].lstrip().startswith("- "):
                        extra, index = parse_map(index, peek_ind)
                        if isinstance(extra, dict):
                            item.update(extra)
                items.append(item)
            elif payload == "":
                child, index = parse_block(index + 1, list_indent + 1)
                items.append(child)
            else:
                items.append(_unquote(payload))
                index += 1
        return items, index

    def parse_map(index: int, map_indent: int) -> tuple[dict[str, Any], int]:
        result: dict[str, Any] = {}
        while index < len(lines):
            line = lines[index]
            if line.strip() == "":
                index += 1
                continue
            ind = indent_of(line)
            if ind < map_indent:
                break
            if line.lstrip().startswith("- "):
                break
            if ind != map_indent:
                # unexpected deeper line without a parent key
                break
            if ":" not in line:
                raise YamlSubsetError(f"Expected key: value at line {index + 1}: {line}")
            key, _, rest = line.lstrip().partition(":")
            key = key.strip()
            rest = rest.strip()
            if rest:
                raw, index = consume_scalar(index, map_indent, rest)
                result[key] = raw if rest in (">", "|", ">-", "|-") else _unquote(raw)
            else:
                # Look ahead: list, map, or empty
                nxt = index + 1
                while nxt < len(lines) and lines[nxt].strip() == "":
                    nxt += 1
                if nxt >= len(lines):
                    result[key] = None
                    index = nxt
                else:
                    nxt_ind = indent_of(lines[nxt])
                    next_is_list = lines[nxt].lstrip().startswith("- ")
                    # YAML allows block lists at the same indent as the parent key.
                    if nxt_ind > map_indent or (next_is_list and nxt_ind == map_indent):
                        child, index = parse_block(index + 1, nxt_ind)
                        result[key] = child
                    else:
                        result[key] = None
                        index += 1
        return result, index

    def consume_scalar(index: int, parent_indent: int, first: str) -> tuple[str, int]:
        """Read a plain, quoted, or block scalar, including wrapped continuation lines."""
        if first in (">", "|", ">-", "|-"):
            folded = first.startswith(">")
            chomp = first.endswith("-")
            index += 1
            block: list[str] = []
            block_indent: int | None = None
            while index < len(lines):
                line = lines[index]
                if line.strip() == "":
                    block.append("")
                    index += 1
                    continue
                ind = indent_of(line)
                if ind <= parent_indent:
                    break
                if block_indent is None:
                    block_indent = ind
                if ind < (block_indent or 0):
                    break
                block.append(line[block_indent:] if block_indent is not None else line.lstrip())
                index += 1
            while block and block[-1] == "":
                block.pop()
            if folded:
                text = " ".join(part.strip() for part in block if part.strip() != "")
            else:
                text = "\n".join(block)
            if not chomp and text:
                text += "\n" if not folded else ""
            return text, index

        parts = [first]
        index += 1
        while index < len(lines):
            line = lines[index]
            if line.strip() == "":
                nxt = index + 1
                while nxt < len(lines) and lines[nxt].strip() == "":
                    nxt += 1
                if nxt >= len(lines) or indent_of(lines[nxt]) <= parent_indent:
                    break
                if first[:1] not in "'\"" or _quoted_closed(" ".join(parts)):
                    break
                parts.append("")
                index += 1
                continue
            ind = indent_of(line)
            if ind <= parent_indent:
                break
            parts.append(line.strip())
            index += 1
            joined = " ".join(p for p in parts if p != "")
            if first[:1] in "'\"" and _quoted_closed(joined):
                break
        raw = " ".join(p for p in parts if p != "")
        if first[:1] in "'\"" and not _quoted_closed(raw):
            raise YamlSubsetError(f"Unclosed quoted scalar: {raw}")
        return raw, index

    # Skip leading blanks
    i = 0
    while i < len(lines) and lines[i].strip() == "":
        i += 1
    if i >= len(lines):
        return {}
    data, end = parse_block(i, indent_of(lines[i]))
    while end < len(lines) and lines[end].strip() == "":
        end += 1
    if end < len(lines):
        raise YamlSubsetError(
            f"Unparsed YAML content at line {end + 1}: {lines[end]}"
        )
    return data if data is not None else {}


def load_yaml(text: str) -> Any:
    """Load YAML: PyYAML if installed, otherwise the stdlib subset parser."""
    stripped = text.strip("\n")
    if not stripped.strip():
        return {}
    try:
        import yaml  # type: ignore

        loaded = yaml.safe_load(text)
        return {} if loaded is None else loaded
    except ImportError:
        return parse_yaml_subset(text)


def split_frontmatter(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """Return (meta, body, error). meta is None if no frontmatter present."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if not text.startswith("---"):
        # Allow UTF-8 BOM
        if text.startswith("\ufeff---"):
            text = text.lstrip("\ufeff")
        else:
            return None, text, None
    rest = text[3:]
    if rest.startswith("\n"):
        rest = rest[1:]
    close = re.search(r"^---\s*$", rest, flags=re.MULTILINE)
    if not close:
        return None, text, "Unclosed YAML frontmatter (missing closing ---)"
    yaml_text = rest[: close.start()]
    body = rest[close.end() :]
    if body.startswith("\n"):
        body = body[1:]
    try:
        meta = load_yaml(yaml_text)
    except Exception as exc:  # noqa: BLE001 — surface parse errors as data
        return None, body, f"YAML frontmatter parse error: {exc}"
    if meta is None:
        meta = {}
    if not isinstance(meta, dict):
        return None, body, "YAML frontmatter must be a mapping"
    return meta, body, None


def is_rfc3339(value: str) -> bool:
    if not isinstance(value, str):
        return False
    value = value.strip()
    return bool(RFC3339_DATE.fullmatch(value) or RFC3339_DATETIME.fullmatch(value))


def looks_like_date(value: str) -> bool:
    if not isinstance(value, str):
        return False
    value = value.strip()
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}", value))


def collect_date_fields(meta: dict[str, Any], prefix: str = "") -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for key, val in (meta or {}).items():
        path = f"{prefix}{key}"
        if isinstance(val, dict):
            found.extend(collect_date_fields(val, path + "."))
        elif isinstance(val, list):
            for i, item in enumerate(val):
                if isinstance(item, dict):
                    found.extend(collect_date_fields(item, f"{path}[{i}]."))
                elif isinstance(item, str) and (key in DATE_FIELD_NAMES or key == "at" or looks_like_date(item)):
                    found.append((f"{path}[{i}]", item))
        elif isinstance(val, str) and (key in DATE_FIELD_NAMES or key == "at" or (key.endswith("_at") and looks_like_date(val))):
            found.append((path, val))
        elif isinstance(val, str) and looks_like_date(val) and key in DATE_FIELD_NAMES:
            found.append((path, val))
    return found


def extract_source_ids(meta: dict[str, Any]) -> list[str]:
    sources = meta.get("sources") or []
    ids: list[str] = []
    if isinstance(sources, list):
        for item in sources:
            if isinstance(item, dict) and "id" in item:
                ids.append(str(item["id"]))
            elif isinstance(item, str):
                ids.append(item)
    return ids


def iter_md_files(bundle: Path) -> list[Path]:
    files: list[Path] = []
    if not bundle.is_dir():
        return files
    for path in sorted(bundle.rglob("*.md")):
        if any(part in EXCLUDE_WALK for part in path.parts):
            continue
        files.append(path)
    return files


EXCLUDE_WALK = {".git", ".venv", "node_modules", "__pycache__"}


@dataclass
class Issue:
    path: str
    level: str  # error | warning
    code: str
    message: str


@dataclass
class ValidationReport:
    bundle: str
    ok: bool
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    files_checked: int = 0
    stub_count: int = 0

    def add(self, issue: Issue) -> None:
        if issue.level == "error":
            self.errors.append(issue)
            self.ok = False
        else:
            self.warnings.append(issue)
            if issue.code == "unresolved_link":
                self.stub_count += 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "bundle": self.bundle,
            "ok": self.ok,
            "files_checked": self.files_checked,
            "stub_count": self.stub_count,
            "errors": [issue.__dict__ for issue in self.errors],
            "warnings": [issue.__dict__ for issue in self.warnings],
        }


def _is_external_href(href: str) -> bool:
    lower = href.strip().lower()
    return bool(re.match(r"^(https?://|mailto:|tel:|data:)", lower))


def resolve_md_target(source_file: Path, href: str, bundle: Path) -> Path | None:
    href = href.strip().strip("<>").strip()
    if not href or href.startswith("#") or _is_external_href(href):
        return None
    path_part = href.split("#", 1)[0].split("?", 1)[0]
    if not path_part:
        return None
    # Only treat markdown (and directory) targets as knowledge stubs
    target = (source_file.parent / path_part).resolve()
    return target


def validate_bundle(bundle: Path) -> ValidationReport:
    bundle = bundle.resolve()
    report = ValidationReport(bundle=str(bundle), ok=True)
    if not bundle.is_dir():
        report.add(Issue(".", "error", "missing_bundle", f"OKF bundle directory not found: {bundle}"))
        return report

    index = bundle / "index.md"
    log = bundle / "log.md"
    if not index.is_file():
        report.add(Issue("index.md", "error", "missing_index", "Reserved file index.md is missing"))
    if not log.is_file():
        report.add(Issue("log.md", "error", "missing_log", "Reserved file log.md is missing"))

    reserved_present = {index.resolve(), log.resolve()} if index.is_file() or log.is_file() else set()
    files = iter_md_files(bundle)
    for path in files:
        rel = path.relative_to(bundle).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body, err = split_frontmatter(text)
        is_reserved = path.resolve() in reserved_present or path.name in {"index.md", "log.md"} and path.parent == bundle

        if err:
            report.add(Issue(rel, "error", "frontmatter_parse", err))
            continue
        if meta is None:
            # Allow README / .gitkeep-adjacent notes without frontmatter, but not reserved files.
            if is_reserved:
                report.add(Issue(rel, "error", "missing_frontmatter", "Reserved OKF file must have YAML frontmatter"))
            continue

        report.files_checked += 1
        if "type" not in meta or meta.get("type") in (None, ""):
            report.add(Issue(rel, "error", "missing_type", "Frontmatter field 'type' is required"))
        status = meta.get("status")
        if status is None or status == "":
            report.add(Issue(rel, "error", "missing_status", "Frontmatter field 'status' is required"))
        elif status not in ALLOWED_STATUS:
            report.add(
                Issue(
                    rel,
                    "error",
                    "invalid_status",
                    f"status must be one of {sorted(ALLOWED_STATUS)}; got {status!r}",
                )
            )
        if status == "deprecated" and not meta.get("superseded_by"):
            report.add(
                Issue(
                    rel,
                    "error",
                    "missing_superseded_by",
                    "status: deprecated requires superseded_by",
                )
            )

        if path.name == "index.md" and path.parent == bundle:
            version = meta.get("okf_version")
            if str(version) != "0.3":
                report.add(
                    Issue(
                        rel,
                        "error",
                        "okf_version",
                        f'index.md must declare okf_version: "0.3" (got {version!r})',
                    )
                )

        # Canon / draft hygiene warnings
        parts = path.relative_to(bundle).parts
        if "_canon" in parts and status == "draft":
            report.add(
                Issue(rel, "warning", "canon_draft", "Draft status inside knowledge/_canon/; promote or move to _drafts/")
            )
        if "_drafts" in parts and status == "stable":
            report.add(
                Issue(
                    rel,
                    "warning",
                    "draft_marked_stable",
                    "status: stable inside knowledge/_drafts/; promotion into _canon/ should be explicit",
                )
            )

        for field_path, raw in collect_date_fields(meta):
            if not is_rfc3339(raw):
                report.add(
                    Issue(
                        rel,
                        "error",
                        "invalid_date",
                        f"{field_path} must be RFC-3339 date or date-time; got {raw!r}",
                    )
                )

        source_ids = extract_source_ids(meta)
        for match in FOOTNOTE_RE.finditer(body):
            fid = match.group(1)
            # Skip markdown footnote *definitions* of the form [^id]:
            after = body[match.end() : match.end() + 1]
            if after == ":":
                continue
            if fid not in source_ids:
                report.add(
                    Issue(
                        rel,
                        "error",
                        "unresolved_footnote",
                        f"Footnote [^{fid}] does not resolve to sources[].id",
                    )
                )

        for match in WIKILINK_RE.finditer(body):
            report.add(
                Issue(
                    rel,
                    "error",
                    "wikilink",
                    f"OKF v0.3 disallows wikilinks; replace [[{match.group(1)}]] with a Markdown link",
                )
            )

        for match in MD_LINK_RE.finditer(body):
            href = match.group(2).strip()
            target = resolve_md_target(path, href, bundle)
            if target is None:
                continue
            # Only warn for markdown (or missing) knowledge targets, not binaries.
            href_path = href.split("#", 1)[0]
            looks_md = href_path.endswith(".md") or href_path.endswith("/") or Path(href_path).suffix == ""
            if not looks_md and target.suffix.lower() not in {"", ".md"}:
                continue
            if not target.exists():
                report.add(
                    Issue(
                        rel,
                        "warning",
                        "unresolved_link",
                        f"Unresolved Markdown link [ {match.group(1)} ]({href}) is a backlog stub",
                    )
                )

    return report
