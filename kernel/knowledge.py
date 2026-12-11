"""Mechanical OKF knowledge verification, typed schemas, promotion gate, census, export and retrieval.

sef-implements: C-records, C-query, C-adapters
"""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from typing import Any

from kernel.sef import KernelError, git, load_manifest, project_path

HOME = Path(__file__).resolve().parents[1]
SCRIPTS = HOME / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from _okf import (  # noqa: E402
    ALLOWED_STATUS,
    FOOTNOTE_RE,
    MD_LINK_RE,
    WIKILINK_RE,
    _is_external_href,
    collect_date_fields,
    is_rfc3339,
    iter_md_files,
    load_yaml,
    split_frontmatter,
    validate_bundle,
)

COMMANDS = ("knowledge",)
SUBCOMMANDS = ("census", "verify", "promote", "retrieve", "export")
POLICY_REL = "skills/okf-authoring/SKILL.md"
POLICY_HEADING = "## Canon quarantine"

SCALAR_FIELD_TYPES = {"int", "float", "bool", "str", "enum", "node_ref", "card_ref"}
ALL_FIELD_TYPES = SCALAR_FIELD_TYPES | {"list", "dict"}

DIRECT_RELATIONS = {
    "complements",
    "enables",
    "extends",
    "refines",
    "contradicts",
    "supersedes",
    "derives_from",
    "references",
    "part_of",
}
SKOS_RELATION_MAP = {
    "broader": ("part_of", "broader"),
    "narrower": ("extends", "narrower"),
    "related": ("complements", "related"),
}
ALLOWED_RELATIONS = DIRECT_RELATIONS | set(SKOS_RELATION_MAP.keys())

SCHEMA_SECTION_RE = re.compile(
    r"^#\s+Schema\s*$.*?```(?:yaml|yml)\s*\n(.*?)```",
    re.MULTILINE | re.DOTALL,
)


def is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_ws(text: str) -> str:
    return " ".join(text.split())


def today_iso() -> str:
    return datetime.date.today().isoformat()


def dump_frontmatter(meta: dict[str, Any], body: str) -> str:
    import yaml

    rendered = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, default_flow_style=False).strip()
    sep_body = body if not body or body.endswith("\n") else body + "\n"
    return f"---\n{rendered}\n---\n\n{sep_body.lstrip(chr(10))}"


def resolve_bundle(root: Path, bundle_arg: str | None = None) -> Path:
    if bundle_arg:
        rel = Path(bundle_arg)
        target = (root / rel) if not rel.is_absolute() else rel
        if not is_within(target, root):
            raise KernelError(f"Knowledge bundle escapes repository root: {bundle_arg}")
        return target.resolve()
    if (root / "foundation.toml").is_file():
        roles = load_manifest(root).get("roles", {})
        mapped = roles.get("knowledge") or roles.get("knowledge_engineering")
        if mapped:
            first = mapped[0] if isinstance(mapped, list) else mapped
            candidate = project_path(root, first)
            return candidate.parent if candidate.suffix == ".md" else candidate
    return (root / "knowledge").resolve()


def known_graph_nodes(root: Path) -> set[str] | None:
    """Return known graph node IDs when a compiled or indexed graph exists, else None."""
    ids: set[str] = set()
    found = False
    sqlite_path = root / ".sef/local/graph.sqlite"
    if sqlite_path.is_file() and is_within(sqlite_path, root):
        db = sqlite3.connect(sqlite_path.as_uri() + "?mode=ro", uri=True)
        try:
            ids.update(row[0] for row in db.execute("SELECT id FROM nodes"))
            found = True
        finally:
            db.close()
    graph_json = root / "architecture/graph/graph.json"
    if graph_json.is_file() and is_within(graph_json, root):
        doc = json.loads(graph_json.read_text(encoding="utf-8"))
        for n in doc.get("nodes", []):
            if isinstance(n, dict) and "id" in n:
                ids.add(n["id"])
        found = True
    elif (root / "architecture/graph/vocabulary.yaml").is_file():
        from tools.sef_graph import load

        g = load(root, quiet=True)
        ids.update(g.nodes.keys())
        found = True
    return ids if found else None


def accepted_decisions(root: Path) -> set[str]:
    """Parse accepted D-### rows from DECISIONS.md or mapped decisions role."""
    candidates: list[Path] = []
    if (root / "foundation.toml").is_file():
        mapped = load_manifest(root).get("roles", {}).get("decisions", [])
        for rel in ([mapped] if isinstance(mapped, str) else mapped):
            p = project_path(root, rel)
            if p.is_file():
                candidates.append(p)
    default_dec = root / "development/DECISIONS.md"
    if default_dec.is_file() and default_dec not in candidates:
        candidates.append(default_dec)
    accepted: set[str] = set()
    for path in candidates:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and re.fullmatch(r"D-\d{3,}", cells[0]) and cells[2] == "accepted":
                accepted.add(cells[0])
    return accepted


def card_tier(rel_to_bundle: str, meta: dict[str, Any] | None, hashes_fresh: bool = True) -> str:
    parts = Path(rel_to_bundle).parts
    if len(parts) == 1 and parts[0] in {"index.md", "log.md"}:
        return "reserved"
    if not meta:
        return "unmanaged"
    status = meta.get("status")
    verified = meta.get("verified") is True
    if status == "deprecated":
        return "deprecated"
    if "_canon" in parts:
        if status == "stable" and verified:
            return "canon" if hashes_fresh else "stale_canon"
        return "invalid_canon"
    if "_drafts" in parts:
        if status == "stable":
            return "invalid_draft"
        return "verified_draft" if verified else "unverified_draft"
    if status == "stable" and verified:
        return "canon" if hashes_fresh else "stale_canon"
    return "verified_draft" if verified else "unverified_draft"


def iter_cards(bundle: Path) -> list[Path]:
    cards: list[Path] = []
    for path in iter_md_files(bundle):
        if path.parent == bundle and path.name in {"index.md", "log.md"}:
            continue
        meta, _, err = split_frontmatter(path.read_text(encoding="utf-8"))
        rel_parts = path.relative_to(bundle).parts
        if err is not None or meta is not None or "_canon" in rel_parts or "_drafts" in rel_parts:
            cards.append(path)
    return cards


def extract_body_schema_fields(body: str) -> tuple[dict[str, Any] | None, str | None]:
    """Extract optional YAML fields specification from a '# Schema' fenced YAML block."""
    match = SCHEMA_SECTION_RE.search(body)
    if not match:
        return None, None
    try:
        parsed = load_yaml(match.group(1))
    except Exception as exc:  # noqa: BLE001
        return None, f"Failed to parse '# Schema' YAML block: {exc}"
    if not isinstance(parsed, dict):
        return None, "'# Schema' YAML block must be a mapping"
    fields = parsed.get("fields", parsed)
    if not isinstance(fields, dict) or not fields:
        return None, "'# Schema' YAML block must define non-empty fields"
    return fields, None


def validate_field_spec(field_path: str, spec: Any) -> list[str]:
    """Validate one schema slot definition; return error descriptions."""
    if not isinstance(spec, dict):
        return [f"Field spec '{field_path}' must be a mapping"]
    ftype = spec.get("type")
    if ftype not in ALL_FIELD_TYPES:
        return [f"Field '{field_path}' has unsupported type {ftype!r}; allowed: {sorted(ALL_FIELD_TYPES)}"]
    errs: list[str] = []
    if "required" in spec and not isinstance(spec["required"], bool):
        errs.append(f"Field '{field_path}'.required must be a boolean")
    if ftype == "enum":
        vals = spec.get("values")
        if not isinstance(vals, list) or not vals:
            errs.append(f"Enum field '{field_path}' requires a non-empty 'values' list")
        elif any(isinstance(v, (dict, list, bool)) or v is None for v in vals):
            errs.append(f"Enum field '{field_path}' values must be strings or numbers")
    elif ftype == "str":
        if "pattern" in spec:
            if not isinstance(spec["pattern"], str):
                errs.append(f"Field '{field_path}'.pattern must be a regex string")
            else:
                try:
                    re.compile(spec["pattern"])
                except re.error as exc:
                    errs.append(f"Field '{field_path}'.pattern is invalid regex: {exc}")
        if "allow_empty" in spec and not isinstance(spec["allow_empty"], bool):
            errs.append(f"Field '{field_path}'.allow_empty must be a boolean")
    elif ftype in {"int", "float"}:
        for bound in ("min", "max"):
            if bound in spec and (not isinstance(spec[bound], (int, float)) or isinstance(spec[bound], bool)):
                errs.append(f"Field '{field_path}'.{bound} must be numeric")
        if "min" in spec and "max" in spec and isinstance(spec["min"], (int, float)) and isinstance(spec["max"], (int, float)):
            if spec["min"] > spec["max"]:
                errs.append(f"Field '{field_path}' has min > max")
    elif ftype == "list":
        for bound in ("min_length", "max_length"):
            if bound in spec and (not isinstance(spec[bound], int) or isinstance(spec[bound], bool) or spec[bound] < 0):
                errs.append(f"Field '{field_path}'.{bound} must be a non-negative integer")
        item_spec = spec.get("item_type")
        if item_spec is not None:
            if isinstance(item_spec, str):
                if item_spec not in SCALAR_FIELD_TYPES:
                    errs.append(f"Field '{field_path}'.item_type {item_spec!r} must be one of {sorted(SCALAR_FIELD_TYPES)}")
                elif item_spec == "enum":
                    vals = spec.get("values")
                    if not isinstance(vals, list) or not vals:
                        errs.append(f"List-of-enum field '{field_path}' requires non-empty 'values'")
            elif isinstance(item_spec, dict):
                errs.extend(validate_field_spec(f"{field_path}[]", item_spec))
            else:
                errs.append(f"Field '{field_path}'.item_type must be a type name or spec mapping")
    elif ftype == "dict":
        sub_fields = spec.get("fields")
        if not isinstance(sub_fields, dict) or not sub_fields:
            errs.append(f"Dict field '{field_path}' requires a non-empty 'fields' mapping")
        else:
            for k, sub in sub_fields.items():
                errs.extend(validate_field_spec(f"{field_path}.{k}", sub))
    return errs


def validate_fields_mapping(fields: Any, prefix: str = "") -> list[str]:
    if not isinstance(fields, dict) or not fields:
        return ["Schema 'fields' must be a non-empty mapping"]
    errs: list[str] = []
    for key, spec in fields.items():
        name = f"{prefix}{key}"
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", key):
            errs.append(f"Invalid field identifier {key!r}")
            continue
        errs.extend(validate_field_spec(name, spec))
    return errs


def _exact_in_enum(val: Any, allowed: list[Any]) -> bool:
    for candidate in allowed:
        if type(val) is type(candidate) and val == candidate:
            return True
    return False


def build_bundle_catalog(root: Path, bundle: Path) -> dict[str, Any]:
    """Index all bundle cards by id/path and collect active type: Schema definitions."""
    cards_by_id: dict[str, dict[str, Any]] = {}
    cards_by_rel: dict[str, dict[str, Any]] = {}
    duplicate_ids: list[tuple[str, str, str]] = []
    schemas_by_type: dict[str, dict[str, Any]] = {}
    duplicate_schemas: list[tuple[str, str, str]] = []

    if not bundle.is_dir():
        return {
            "cards_by_id": cards_by_id,
            "cards_by_rel": cards_by_rel,
            "duplicate_ids": duplicate_ids,
            "schemas_by_type": schemas_by_type,
            "duplicate_schemas": duplicate_schemas,
        }

    for card in iter_cards(bundle):
        rel_repo = card.resolve().relative_to(root.resolve()).as_posix()
        rel_bundle = card.resolve().relative_to(bundle.resolve()).as_posix()
        meta, body, err = split_frontmatter(card.read_text(encoding="utf-8", errors="replace"))
        if err or not isinstance(meta, dict):
            continue
        cid = str(meta.get("id") or card.stem)
        tier = card_tier(rel_bundle, meta, hashes_fresh=True)
        entry = {
            "id": cid,
            "path": rel_repo,
            "bundle_path": rel_bundle,
            "card_path": card,
            "type": str(meta.get("type") or ""),
            "status": meta.get("status"),
            "verified": meta.get("verified") is True,
            "tier": tier,
            "meta": meta,
            "body": body,
        }
        cards_by_rel[rel_repo] = entry
        if meta.get("status") != "deprecated":
            if cid in cards_by_id:
                duplicate_ids.append((cid, cards_by_id[cid]["path"], rel_repo))
            else:
                cards_by_id[cid] = entry

        if meta.get("type") == "Schema" and meta.get("status") != "deprecated":
            defines = meta.get("defines_type")
            if isinstance(defines, str) and defines.strip():
                dtype = defines.strip()
                fm_fields = meta.get("fields")
                body_fields, body_err = extract_body_schema_fields(body)
                fields = fm_fields if isinstance(fm_fields, dict) else body_fields
                if dtype in schemas_by_type:
                    duplicate_schemas.append((dtype, schemas_by_type[dtype]["path"], rel_repo))
                else:
                    schemas_by_type[dtype] = {
                        "schema_id": cid,
                        "defines_type": dtype,
                        "path": rel_repo,
                        "bundle_path": rel_bundle,
                        "tier": tier,
                        "fields": fields,
                        "additional_fields": meta.get("additional_fields") is True,
                        "body_err": body_err,
                    }

    return {
        "cards_by_id": cards_by_id,
        "cards_by_rel": cards_by_rel,
        "duplicate_ids": duplicate_ids,
        "schemas_by_type": schemas_by_type,
        "duplicate_schemas": duplicate_schemas,
    }


def resolve_target_reference(
    root: Path,
    card_path: Path,
    raw_ref: str,
    graph_ids: set[str] | None,
    catalog: dict[str, Any],
) -> tuple[str | None, str | None]:
    """Resolve a node_ref / card_ref / x-relations target to a canonical node ID and target tier (if a card)."""
    ref = raw_ref.strip()
    if not ref:
        return None, None
    cards_by_id = catalog["cards_by_id"]
    cards_by_rel = catalog["cards_by_rel"]

    if ref in cards_by_id:
        entry = cards_by_id[ref]
        return "F:" + entry["path"], entry["tier"]

    if ref.startswith("F:") and ref[2:] in cards_by_rel:
        entry = cards_by_rel[ref[2:]]
        return ref, entry["tier"]

    if graph_ids is not None and ref in graph_ids:
        rel_key = ref[2:] if ref.startswith("F:") else None
        tier = cards_by_rel[rel_key]["tier"] if rel_key and rel_key in cards_by_rel else None
        return ref, tier

    # Relative path from card or repo-relative file path.
    for candidate in ((card_path.parent / ref).resolve(), (root / ref).resolve()):
        if is_within(candidate, root) and candidate.is_file() and not candidate.is_symlink():
            rel_repo = candidate.relative_to(root.resolve()).as_posix()
            tier = cards_by_rel[rel_repo]["tier"] if rel_repo in cards_by_rel else None
            return "F:" + rel_repo, tier

    if graph_ids is None and re.fullmatch(r"[A-Za-z]+:[A-Za-z0-9_./:-]+|[A-Z]+-[A-Za-z0-9_-]+", ref):
        # When no graph index has been built yet, allow well-formed graph IDs unless card_ref was specifically requested.
        return ref, None

    return None, None


def validate_typed_value(
    field_path: str,
    val: Any,
    spec: dict[str, Any],
    root: Path,
    card_path: Path,
    is_canon_card: bool,
    graph_ids: set[str] | None,
    catalog: dict[str, Any],
) -> tuple[Any, list[tuple[str, str]]]:
    """Validate and normalize one typed value against its field spec."""
    ftype = spec["type"]
    errors: list[tuple[str, str]] = []

    if ftype == "int":
        if not isinstance(val, int) or isinstance(val, bool):
            errors.append(("type_mismatch", f"Field '{field_path}' expected int, got {type(val).__name__}"))
            return val, errors
        if "min" in spec and val < spec["min"]:
            errors.append(("out_of_range", f"Field '{field_path}'={val} is below min {spec['min']}"))
        if "max" in spec and val > spec["max"]:
            errors.append(("out_of_range", f"Field '{field_path}'={val} exceeds max {spec['max']}"))
        return val, errors

    if ftype == "float":
        if not isinstance(val, (int, float)) or isinstance(val, bool):
            errors.append(("type_mismatch", f"Field '{field_path}' expected float, got {type(val).__name__}"))
            return val, errors
        fval = float(val)
        if "min" in spec and fval < float(spec["min"]):
            errors.append(("out_of_range", f"Field '{field_path}'={fval} is below min {spec['min']}"))
        if "max" in spec and fval > float(spec["max"]):
            errors.append(("out_of_range", f"Field '{field_path}'={fval} exceeds max {spec['max']}"))
        return fval, errors

    if ftype == "bool":
        if not isinstance(val, bool):
            errors.append(("type_mismatch", f"Field '{field_path}' expected bool, got {type(val).__name__}"))
        return val, errors

    if ftype == "str":
        if not isinstance(val, str):
            errors.append(("type_mismatch", f"Field '{field_path}' expected str, got {type(val).__name__}"))
            return val, errors
        if not spec.get("allow_empty", False) and val.strip() == "":
            errors.append(("empty_string", f"Field '{field_path}' cannot be empty"))
        if "pattern" in spec and not re.fullmatch(spec["pattern"], val):
            errors.append(("pattern_mismatch", f"Field '{field_path}'={val!r} does not match pattern {spec['pattern']!r}"))
        return val, errors

    if ftype == "enum":
        if not _exact_in_enum(val, spec["values"]):
            errors.append(("invalid_enum_value", f"Field '{field_path}'={val!r} must be one of {spec['values']}"))
        return val, errors

    if ftype == "node_ref":
        if not isinstance(val, str) or not val.strip():
            errors.append(("type_mismatch", f"Field '{field_path}' expected node_ref string"))
            return val, errors
        resolved, target_tier = resolve_target_reference(root, card_path, val, graph_ids, catalog)
        if resolved is None:
            errors.append(("unknown_node_ref", f"Field '{field_path}' references unknown graph node or card '{val}'"))
            return val, errors
        if is_canon_card and target_tier in {"verified_draft", "unverified_draft", "invalid_draft"}:
            errors.append(("canon_references_draft", f"Canonical card field '{field_path}' cannot reference draft '{val}'"))
        return val, errors

    if ftype == "card_ref":
        if not isinstance(val, str) or not val.strip():
            errors.append(("type_mismatch", f"Field '{field_path}' expected card_ref string"))
            return val, errors
        cards_by_id = catalog["cards_by_id"]
        cards_by_rel = catalog["cards_by_rel"]
        entry = cards_by_id.get(val)
        if entry is None:
            cand = (card_path.parent / val).resolve()
            if is_within(cand, root) and cand.is_file():
                entry = cards_by_rel.get(cand.relative_to(root.resolve()).as_posix())
        if entry is None:
            errors.append(("unknown_card_ref", f"Field '{field_path}' references unknown OKF card '{val}'"))
            return val, errors
        if is_canon_card and entry["tier"] not in {"canon", "stale_canon"}:
            errors.append(("canon_references_draft", f"Canonical card field '{field_path}' cannot reference non-canonical card '{val}'"))
        return entry["id"], errors

    if ftype == "list":
        if not isinstance(val, list):
            errors.append(("type_mismatch", f"Field '{field_path}' expected list, got {type(val).__name__}"))
            return val, errors
        if "min_length" in spec and len(val) < spec["min_length"]:
            errors.append(("list_length", f"Field '{field_path}' length {len(val)} < min_length {spec['min_length']}"))
        if "max_length" in spec and len(val) > spec["max_length"]:
            errors.append(("list_length", f"Field '{field_path}' length {len(val)} > max_length {spec['max_length']}"))
        item_spec_raw = spec.get("item_type")
        if item_spec_raw is None:
            return list(val), errors
        if isinstance(item_spec_raw, str):
            item_spec = {"type": item_spec_raw}
            if item_spec_raw == "enum":
                item_spec["values"] = spec.get("values", [])
        else:
            item_spec = item_spec_raw
        norm_list = []
        for idx, item in enumerate(val):
            norm_item, sub_errs = validate_typed_value(
                f"{field_path}[{idx}]",
                item,
                item_spec,
                root,
                card_path,
                is_canon_card,
                graph_ids,
                catalog,
            )
            norm_list.append(norm_item)
            errors.extend(sub_errs)
        return norm_list, errors

    if ftype == "dict":
        if not isinstance(val, dict):
            errors.append(("type_mismatch", f"Field '{field_path}' expected mapping, got {type(val).__name__}"))
            return val, errors
        return validate_data_mapping(
            val,
            spec["fields"],
            root,
            card_path,
            is_canon_card,
            graph_ids,
            catalog,
            additional_fields=spec.get("additional_fields") is True,
            prefix=f"{field_path}.",
        )

    return val, errors


def validate_data_mapping(
    data: dict[str, Any],
    fields: dict[str, Any],
    root: Path,
    card_path: Path,
    is_canon_card: bool,
    graph_ids: set[str] | None,
    catalog: dict[str, Any],
    additional_fields: bool = False,
    prefix: str = "",
) -> tuple[dict[str, Any], list[tuple[str, str]]]:
    """Closed-world validation and default-filling for a card's typed data mapping."""
    errors: list[tuple[str, str]] = []
    normalized: dict[str, Any] = {}

    if not additional_fields:
        for key in data:
            if key not in fields:
                errors.append(("unknown_data_field", f"Undeclared field '{prefix}{key}' in typed data"))

    for key, spec in fields.items():
        fpath = f"{prefix}{key}"
        required = spec.get("required", True)
        if key not in data or data[key] is None:
            if "default" in spec:
                default_copy = copy.deepcopy(spec["default"])
                norm_val, sub_errs = validate_typed_value(
                    fpath, default_copy, spec, root, card_path, is_canon_card, graph_ids, catalog
                )
                normalized[key] = norm_val
                errors.extend(sub_errs)
            elif required:
                errors.append(("missing_required_field", f"Missing required typed field '{fpath}'"))
            continue
        norm_val, sub_errs = validate_typed_value(
            fpath, data[key], spec, root, card_path, is_canon_card, graph_ids, catalog
        )
        normalized[key] = norm_val
        errors.extend(sub_errs)

    if additional_fields:
        for key, val in data.items():
            if key not in fields:
                normalized[key] = copy.deepcopy(val)

    return normalized, errors


def verify_card(
    root: Path,
    bundle: Path,
    card_path: Path,
    graph_ids: set[str] | None = None,
    check_recorded_hashes: bool = True,
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Mechanically check one OKF card's schema, typed fields, relations, citations, links, hashes and anchors."""
    if not is_within(card_path, root) or card_path.is_symlink():
        raise KernelError(f"Card path must be a regular in-repository file: {card_path}")
    if not card_path.is_file():
        raise KernelError(f"Card file does not exist: {card_path}")
    if catalog is None:
        catalog = build_bundle_catalog(root, bundle)

    rel_repo = card_path.resolve().relative_to(root.resolve()).as_posix()
    rel_bundle = card_path.resolve().relative_to(bundle.resolve()).as_posix() if is_within(card_path, bundle) else card_path.name
    parts = Path(rel_bundle).parts
    is_canon_card = "_canon" in parts
    text = card_path.read_text(encoding="utf-8")
    meta, body, err = split_frontmatter(text)
    errors: list[dict[str, str]] = []

    def fail(code: str, message: str) -> None:
        errors.append({"path": rel_repo, "code": code, "message": message})

    if err:
        fail("frontmatter_parse", err)
        return {"path": rel_repo, "bundle_path": rel_bundle, "ok": False, "tier": "invalid", "errors": errors}
    if meta is None:
        fail("missing_frontmatter", "OKF card requires YAML frontmatter")
        return {"path": rel_repo, "bundle_path": rel_bundle, "ok": False, "tier": "invalid", "errors": errors}

    for required_key in ("type", "title", "description", "status"):
        val = meta.get(required_key)
        if val is None or str(val).strip() == "":
            fail(f"missing_{required_key}", f"Frontmatter field '{required_key}' is required")

    concept_id = str(meta.get("id") or card_path.stem)
    if "id" in meta and (not isinstance(meta["id"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]*", meta["id"])):
        fail("invalid_id", f"Frontmatter 'id' must be a clean identifier; got {meta['id']!r}")
    for dup_id, first_path, second_path in catalog["duplicate_ids"]:
        if dup_id == concept_id and rel_repo in {first_path, second_path}:
            fail("duplicate_concept_id", f"Duplicate concept id '{concept_id}' across {first_path} and {second_path}")

    card_type = str(meta.get("type") or "")
    status = meta.get("status")
    if status and status not in ALLOWED_STATUS:
        fail("invalid_status", f"status must be one of {sorted(ALLOWED_STATUS)}; got {status!r}")
    if status == "deprecated":
        sup = meta.get("superseded_by")
        if not sup:
            fail("missing_superseded_by", "status: deprecated requires superseded_by")
        else:
            sup_target = (card_path.parent / str(sup)).resolve()
            if not is_within(sup_target, root) or not sup_target.is_file():
                fail("invalid_superseded_by", f"superseded_by target does not exist in repository: {sup}")

    # Strict SEF tier boundary checks.
    if is_canon_card:
        if status == "draft":
            fail("canon_tier_violation", "Draft status inside _canon/ is prohibited")
        if status == "stable" and meta.get("verified") is not True:
            fail("canon_unverified", "Stable card inside _canon/ must have verified: true")
    if "_drafts" in parts and status == "stable":
        fail("draft_tier_violation", "status: stable inside _drafts/ is prohibited; promote into _canon/")

    for field_path, raw in collect_date_fields(meta):
        if not is_rfc3339(raw):
            fail("invalid_date", f"{field_path} must be RFC-3339 date or date-time; got {raw!r}")

    # Sources and footnote closure.
    raw_sources = meta.get("sources")
    if not isinstance(raw_sources, list) or not raw_sources:
        fail("missing_sources", "Frontmatter 'sources' must be a non-empty list of {id, title, url}")
        raw_sources = []

    source_map: dict[str, dict[str, Any]] = {}
    computed_hashes: dict[str, str] = {}
    source_repo_paths: dict[str, str] = {}
    for idx, item in enumerate(raw_sources):
        if not isinstance(item, dict) or not item.get("id") or not item.get("url"):
            fail("invalid_source_entry", f"sources[{idx}] requires 'id' and 'url'")
            continue
        sid = str(item["id"])
        if sid in source_map:
            fail("duplicate_source_id", f"Duplicate sources[].id: {sid}")
            continue
        source_map[sid] = item
        url = str(item["url"]).strip()
        if not _is_external_href(url):
            url_path = url.split("#", 1)[0].split("?", 1)[0]
            resolved = (card_path.parent / url_path).resolve()
            if not is_within(resolved, root):
                fail("source_escapes_repo", f"Source '{sid}' escapes repository root: {url}")
            elif resolved.is_symlink():
                fail("source_is_symlink", f"Source '{sid}' cannot be a symlink: {url}")
            elif not resolved.is_file():
                fail("missing_source_file", f"Source '{sid}' file not found: {url}")
            else:
                computed_hashes[sid] = sha256_bytes(resolved.read_bytes())
                source_repo_paths[sid] = resolved.relative_to(root.resolve()).as_posix()

    if source_map and not computed_hashes:
        fail("no_local_anchor", "At least one source must resolve to an in-repository file for mechanical verification")

    cited_ids: set[str] = set()
    for match in FOOTNOTE_RE.finditer(body):
        fid = match.group(1)
        if body[match.end() : match.end() + 1] == ":":
            continue
        cited_ids.add(fid)
        if fid not in source_map:
            fail("unresolved_footnote", f"Footnote [^{fid}] does not resolve to sources[].id")

    if not cited_ids:
        fail("ungrounded_body", "Card body contains no [^source] claim citations")
    for sid in source_map:
        if sid not in cited_ids:
            fail("uncited_source", f"Declared source '{sid}' is never cited in card body")

    for match in WIKILINK_RE.finditer(body):
        fail("wikilink", f"OKF v0.3 disallows wikilinks: [[{match.group(1)}]]")

    for match in MD_LINK_RE.finditer(body):
        href = match.group(2).strip().strip("<>").strip()
        if not href or href.startswith("#") or _is_external_href(href):
            continue
        href_path = href.split("#", 1)[0].split("?", 1)[0]
        if not href_path:
            continue
        target = (card_path.parent / href_path).resolve()
        if not is_within(target, root):
            fail("link_escapes_repo", f"Markdown link escapes repository root: {href}")
        elif not target.exists():
            fail("unresolved_link", f"Unresolved Markdown link [{match.group(1)}]({href})")

    # Optional verbatim quote anchors.
    quotes = meta.get("x-quotes")
    if quotes is not None:
        if not isinstance(quotes, list) or not quotes:
            fail("invalid_quotes", "x-quotes must be a non-empty list of {source, quote}")
        else:
            for idx, q in enumerate(quotes):
                if not isinstance(q, dict) or not q.get("source") or not q.get("quote"):
                    fail("invalid_quote_entry", f"x-quotes[{idx}] requires 'source' and 'quote'")
                    continue
                sid = str(q["source"])
                if sid not in source_repo_paths:
                    fail("quote_source_unavailable", f"x-quotes[{idx}] cites unknown or non-local source '{sid}'")
                    continue
                src_text = normalize_ws((root / source_repo_paths[sid]).read_text(encoding="utf-8", errors="replace"))
                needle = normalize_ws(str(q["quote"]))
                if needle not in src_text:
                    fail("quote_not_found", f"x-quotes[{idx}] quote not found verbatim in source '{sid}'")

    # Recorded hash freshness check.
    hashes_fresh = True
    recorded_hashes = meta.get("x-source-hashes")
    if is_canon_card and status == "stable" and not isinstance(recorded_hashes, dict):
        fail("missing_source_hashes", "Canonical card requires x-source-hashes map")
        hashes_fresh = False
    elif isinstance(recorded_hashes, dict) and check_recorded_hashes:
        for sid, actual in computed_hashes.items():
            recorded = recorded_hashes.get(sid)
            if recorded != actual:
                hashes_fresh = False
                fail("stale_source_hash", f"Source '{sid}' sha256 changed (recorded={recorded}, current={actual})")
        for sid in recorded_hashes:
            if sid not in computed_hashes:
                hashes_fresh = False
                fail("orphaned_source_hash", f"x-source-hashes retains unknown source id '{sid}'")

    # Graph node anchor check (x-documents).
    x_docs = meta.get("x-documents") or []
    if not isinstance(x_docs, list):
        fail("invalid_x_documents", "x-documents must be a list of graph node IDs")
        x_docs = []
    elif graph_ids is not None:
        for nid in x_docs:
            if str(nid) not in graph_ids:
                fail("unknown_graph_node", f"x-documents references unknown graph node '{nid}'")

    # Typed x-relations check (concept-to-concept and concept-to-code edges, including SKOS).
    raw_relations = meta.get("x-relations")
    resolved_relations: dict[str, list[str]] = {}
    if raw_relations is not None:
        if not isinstance(raw_relations, dict):
            fail("invalid_x_relations", "x-relations must be a mapping of relation -> [target, ...]")
        else:
            for rel_name, targets in raw_relations.items():
                if rel_name not in ALLOWED_RELATIONS:
                    fail(
                        "unknown_relation_type",
                        f"Unsupported x-relations predicate {rel_name!r}; allowed: {sorted(ALLOWED_RELATIONS)}",
                    )
                    continue
                if not isinstance(targets, list) or not targets:
                    fail("invalid_relation_targets", f"x-relations.{rel_name} must be a non-empty list of targets")
                    continue
                resolved_list: list[str] = []
                for tgt in targets:
                    if not isinstance(tgt, str) or not tgt.strip():
                        fail("invalid_relation_targets", f"x-relations.{rel_name} targets must be non-empty strings")
                        continue
                    resolved_id, tgt_tier = resolve_target_reference(root, card_path, tgt, graph_ids, catalog)
                    if resolved_id is None:
                        fail("unknown_relation_target", f"x-relations.{rel_name} target '{tgt}' does not resolve")
                        continue
                    if is_canon_card and rel_name != "supersedes" and tgt_tier in {"verified_draft", "unverified_draft", "invalid_draft"}:
                        fail(
                            "canon_relates_to_draft",
                            f"Canonical card x-relations.{rel_name} cannot depend on draft target '{tgt}'",
                        )
                    resolved_list.append(resolved_id)
                if resolved_list:
                    resolved_relations[rel_name] = resolved_list

    # Typed Schema card & Typed Concept data validation.
    normalized_data: dict[str, Any] | None = None
    schema_ref: str | None = None
    if card_type == "Schema":
        defines = meta.get("defines_type")
        if not isinstance(defines, str) or not defines.strip() or defines.strip() == "Schema":
            fail("invalid_defines_type", "type: Schema card requires non-empty 'defines_type' (not 'Schema')")
        else:
            dtype = defines.strip()
            for dup_type, p1, p2 in catalog["duplicate_schemas"]:
                if dup_type == dtype and rel_repo in {p1, p2}:
                    fail("duplicate_schema_type", f"Duplicate Schema for defines_type '{dtype}' in {p1} and {p2}")
        fm_fields = meta.get("fields")
        body_fields, body_err = extract_body_schema_fields(body)
        if body_err:
            fail("invalid_schema_spec", body_err)
        if fm_fields is not None and body_fields is not None and fm_fields != body_fields:
            fail("schema_body_mismatch", "Frontmatter 'fields' and '# Schema' YAML block disagree")
        effective_fields = fm_fields if fm_fields is not None else body_fields
        if effective_fields is None:
            fail("missing_schema_fields", "type: Schema card requires 'fields' in frontmatter or '# Schema' YAML block")
        else:
            for msg in validate_fields_mapping(effective_fields):
                fail("invalid_schema_spec", msg)
    else:
        governing = catalog["schemas_by_type"].get(card_type)
        inline_fields = meta.get("schema")
        raw_data = meta.get("data")

        if inline_fields is not None:
            for msg in validate_fields_mapping(inline_fields):
                fail("invalid_schema_spec", msg)

        if governing is not None:
            schema_ref = governing["schema_id"]
            if is_canon_card and governing["tier"] != "canon":
                fail(
                    "unpromoted_schema",
                    f"Canonical card of type '{card_type}' requires canonical schema '{governing['path']}' (found tier={governing['tier']})",
                )
            if not isinstance(governing["fields"], dict) or validate_fields_mapping(governing["fields"]):
                fail("invalid_governing_schema", f"Governing schema '{governing['path']}' has invalid field definitions")
            elif not isinstance(raw_data, dict):
                fail("missing_typed_data", f"Card of governed type '{card_type}' requires a 'data' mapping matching schema '{schema_ref}'")
            else:
                normalized_data, data_errs = validate_data_mapping(
                    raw_data,
                    governing["fields"],
                    root,
                    card_path,
                    is_canon_card,
                    graph_ids,
                    catalog,
                    additional_fields=governing["additional_fields"],
                )
                for code, msg in data_errs:
                    fail(code, msg)
                if inline_fields is not None:
                    _, inline_errs = validate_data_mapping(
                        raw_data,
                        inline_fields,
                        root,
                        card_path,
                        is_canon_card,
                        graph_ids,
                        catalog,
                        additional_fields=False,
                    )
                    for code, msg in inline_errs:
                        fail(code, msg)
        elif inline_fields is not None:
            schema_ref = "inline"
            if not isinstance(raw_data, dict):
                fail("missing_typed_data", "Card declaring inline 'schema' requires a 'data' mapping")
            elif not validate_fields_mapping(inline_fields):
                normalized_data, data_errs = validate_data_mapping(
                    raw_data,
                    inline_fields,
                    root,
                    card_path,
                    is_canon_card,
                    graph_ids,
                    catalog,
                    additional_fields=False,
                )
                for code, msg in data_errs:
                    fail(code, msg)
        elif raw_data is not None:
            fail(
                "untyped_data_block",
                f"Card carries 'data' without a governing 'type: Schema' card for '{card_type}' or inline 'schema' specs",
            )

    awaiting = meta.get("x-awaiting")
    contested = meta.get("x-contested") is True
    hold_reason = None
    if awaiting:
        hold_reason = f"awaiting: {awaiting if isinstance(awaiting, str) else ', '.join(str(x) for x in awaiting)}"
    elif contested:
        hold_reason = "contested: card requires explicit owner --decision D-###"

    tier = card_tier(rel_bundle, meta, hashes_fresh=hashes_fresh)
    return {
        "id": concept_id,
        "type": card_type,
        "path": rel_repo,
        "bundle_path": rel_bundle,
        "title": meta.get("title", ""),
        "description": meta.get("description", ""),
        "status": status,
        "verified": meta.get("verified") is True,
        "tier": tier,
        "ok": not errors,
        "hashes_fresh": hashes_fresh,
        "schema": schema_ref,
        "data": normalized_data,
        "source_hashes": computed_hashes,
        "source_paths": source_repo_paths,
        "x_documents": [str(x) for x in x_docs],
        "x_relations": resolved_relations,
        "hold": hold_reason,
        "promoted_by": meta.get("x-promoted-by"),
        "errors": errors,
    }


def census(root: Path, bundle_arg: str | None = None) -> tuple[dict[str, Any], int]:
    bundle = resolve_bundle(root, bundle_arg)
    if not bundle.is_dir():
        return {
            "present": False,
            "bundle": bundle.relative_to(root).as_posix() if is_within(bundle, root) else str(bundle),
            "ok": True,
            "tiers": {"canon": 0, "verified_draft": 0, "unverified_draft": 0, "deprecated": 0, "stale_canon": 0},
            "typed_cards": 0,
            "schemas": [],
            "cards": [],
            "holds": [],
            "errors": [],
            "warnings": [],
        }, 0

    okf_report = validate_bundle(bundle)
    graph_ids = known_graph_nodes(root)
    catalog = build_bundle_catalog(root, bundle)
    tiers = {"canon": 0, "verified_draft": 0, "unverified_draft": 0, "deprecated": 0, "stale_canon": 0}
    cards_out: list[dict[str, Any]] = []
    holds: list[dict[str, str]] = []
    errors: list[dict[str, str]] = [issue.__dict__ for issue in okf_report.errors]
    typed_count = 0

    for card in iter_cards(bundle):
        info = verify_card(root, bundle, card, graph_ids=graph_ids, check_recorded_hashes=True, catalog=catalog)
        if info.get("data") is not None:
            typed_count += 1
        cards_out.append(
            {
                "id": info.get("id", card.stem),
                "type": info.get("type", ""),
                "path": info["path"],
                "title": info.get("title", ""),
                "tier": info["tier"],
                "status": info.get("status"),
                "verified": info.get("verified", False),
                "typed": info.get("data") is not None,
                "schema": info.get("schema"),
                "ok": info["ok"],
                "hold": info.get("hold"),
                "x_documents": info.get("x_documents", []),
            }
        )
        if info["tier"] in tiers:
            tiers[info["tier"]] += 1
        if info.get("hold"):
            holds.append({"path": info["path"], "reason": info["hold"]})
        errors.extend(info["errors"])

    warnings = [
        issue.__dict__
        for issue in okf_report.warnings
        if issue.code not in {"canon_draft", "draft_marked_stable"}
    ]
    dedup_errors: list[dict[str, str]] = []
    seen_err: set[tuple[str, str, str]] = set()
    for e in errors:
        key = (e.get("path", ""), e.get("code", ""), e.get("message", ""))
        if key not in seen_err:
            seen_err.add(key)
            dedup_errors.append(e)

    schemas_summary = [
        {"id": s["schema_id"], "defines_type": s["defines_type"], "path": s["path"], "tier": s["tier"]}
        for _, s in sorted(catalog["schemas_by_type"].items())
    ]
    ok = not dedup_errors
    return {
        "present": True,
        "bundle": bundle.relative_to(root).as_posix(),
        "ok": ok,
        "tiers": tiers,
        "typed_cards": typed_count,
        "schemas": schemas_summary,
        "cards": cards_out,
        "holds": holds,
        "errors": dedup_errors,
        "warnings": warnings,
    }, int(not ok)


def tier_summary(root: Path) -> dict[str, Any]:
    """Compact tier census embedded inside sef gaps."""
    report, _ = census(root)
    return {
        "present": report["present"],
        "bundle": report["bundle"],
        "ok": report["ok"],
        "tiers": report["tiers"],
        "typed_cards": report["typed_cards"],
        "schemas": [s["defines_type"] for s in report["schemas"]],
        "holds": report["holds"],
        "error_count": len(report["errors"]),
    }


def inspect_okf_for_graph(root: Path, rel_path: str, data: bytes, hashes: dict[str, str]) -> dict[str, Any] | None:
    """Extract OKF metadata, typed payload, relations, source supports and x-documents edges for kernel.graph.index."""
    bundle = resolve_bundle(root)
    full = root / rel_path
    if not bundle.is_dir() or not is_within(full, bundle):
        return None
    rel_bundle = full.resolve().relative_to(bundle.resolve()).as_posix()
    text = data.decode("utf-8", errors="replace")
    meta, _, err = split_frontmatter(text)
    if err or not isinstance(meta, dict):
        return None
    if Path(rel_bundle).parts == ("index.md",) or Path(rel_bundle).parts == ("log.md",):
        return {
            "concept_id": None,
            "concept_type": str(meta.get("type") or ""),
            "okf_tier": "reserved",
            "okf_status": meta.get("status", "draft"),
            "verified": meta.get("verified") is True,
            "node_status": "implemented",
            "hashes_fresh": True,
            "recorded_subjects": {},
            "typed_data": None,
            "x_documents": [str(x) for x in (meta.get("x-documents") or []) if x],
            "relation_edges": [],
            "source_edges": [],
        }

    catalog = build_bundle_catalog(root, bundle)
    recorded = meta.get("x-source-hashes") if isinstance(meta.get("x-source-hashes"), dict) else {}
    hashes_fresh = True
    source_edges: list[tuple[str, str | None]] = []
    recorded_subjects: dict[str, str] = {}
    for item in meta.get("sources") or []:
        if not isinstance(item, dict) or not item.get("url"):
            continue
        sid = str(item.get("id", ""))
        url = str(item["url"]).strip()
        if _is_external_href(url):
            continue
        url_path = url.split("#", 1)[0].split("?", 1)[0]
        resolved = (full.parent / url_path).resolve()
        if is_within(resolved, root) and resolved.is_file() and not resolved.is_symlink():
            target_rel = resolved.relative_to(root.resolve()).as_posix()
            actual_hash = hashes.get(target_rel) or sha256_bytes(resolved.read_bytes())
            if sid in recorded:
                recorded_subjects[target_rel] = str(recorded[sid])
                if recorded[sid] != actual_hash:
                    hashes_fresh = False
            source_edges.append((target_rel, recorded.get(sid)))

    relation_edges: list[tuple[str, str, str | None]] = []
    raw_rels = meta.get("x-relations")
    if isinstance(raw_rels, dict):
        for rel_name, targets in raw_rels.items():
            if rel_name not in ALLOWED_RELATIONS or not isinstance(targets, list):
                continue
            edge_kind, skos_label = SKOS_RELATION_MAP.get(rel_name, (rel_name, None))
            for tgt in targets:
                if not isinstance(tgt, str) or not tgt.strip():
                    continue
                resolved_id, _ = resolve_target_reference(root, full, tgt, None, catalog)
                relation_edges.append((edge_kind, resolved_id or tgt.strip(), skos_label))

    tier = card_tier(rel_bundle, meta, hashes_fresh=hashes_fresh)
    node_status = (
        "accepted"
        if tier == "canon"
        else "superseded"
        if tier == "deprecated"
        else "proposed"
    )
    concept_id = str(meta.get("id") or full.stem)
    typed_data = meta.get("data") if isinstance(meta.get("data"), dict) else None
    return {
        "concept_id": concept_id,
        "concept_type": str(meta.get("type") or ""),
        "okf_tier": tier,
        "okf_status": meta.get("status", "draft"),
        "verified": meta.get("verified") is True,
        "node_status": node_status,
        "hashes_fresh": hashes_fresh,
        "recorded_subjects": recorded_subjects,
        "typed_data": typed_data,
        "hold": meta.get("x-awaiting"),
        "promoted_by": meta.get("x-promoted-by"),
        "x_documents": [str(x) for x in (meta.get("x-documents") or []) if x],
        "relation_edges": relation_edges,
        "source_edges": source_edges,
    }


def load_concepts(
    root: Path,
    concept_type: str | None = None,
    tier: str = "canon",
    bundle_arg: str | None = None,
    include_schemas: bool = False,
    allow_stale: bool = False,
    typed_only: bool = False,
) -> dict[str, dict[str, Any]]:
    """Load verified OKF concepts as deterministic Python records for direct code consumption."""
    root = Path(root).resolve()
    if tier not in {"canon", "verified", "all"}:
        raise KernelError(f"Unsupported concept tier filter: {tier}")
    bundle = resolve_bundle(root, bundle_arg)
    if not bundle.is_dir():
        return {}

    graph_ids = known_graph_nodes(root)
    catalog = build_bundle_catalog(root, bundle)
    if catalog["duplicate_ids"]:
        cid, p1, p2 = catalog["duplicate_ids"][0]
        raise KernelError(f"Duplicate concept id '{cid}' in {p1} and {p2}")
    if catalog["duplicate_schemas"]:
        dtype, p1, p2 = catalog["duplicate_schemas"][0]
        raise KernelError(f"Duplicate Schema for '{dtype}' in {p1} and {p2}")

    allowed_tiers = {
        "canon": {"canon", "stale_canon"} if allow_stale else {"canon"},
        "verified": {"canon", "stale_canon", "verified_draft"} if allow_stale else {"canon", "verified_draft"},
        "all": {"canon", "stale_canon", "verified_draft", "unverified_draft"},
    }[tier]

    records: dict[str, dict[str, Any]] = {}
    for card in iter_cards(bundle):
        info = verify_card(root, bundle, card, graph_ids=graph_ids, check_recorded_hashes=True, catalog=catalog)
        ctype = info.get("type", "")
        if ctype == "Schema" and not include_schemas and concept_type != "Schema":
            continue
        if concept_type is not None and ctype != concept_type:
            continue
        if typed_only and info.get("data") is None:
            continue

        # Fail closed when production code requests canonical concepts and a matching _canon/ card is stale or invalid.
        if "_canon" in Path(info["bundle_path"]).parts and info.get("status") != "deprecated":
            if info["tier"] == "stale_canon" and not allow_stale:
                raise KernelError(f"Canonical concept '{info['id']}' ({info['path']}) has stale supporting source hashes")
            if not info["ok"] and not (allow_stale and {e["code"] for e in info["errors"]} <= {"stale_source_hash"}):
                details = "; ".join(f"{e['code']}: {e['message']}" for e in info["errors"])
                raise KernelError(f"Canonical concept '{info['id']}' ({info['path']}) failed verification: {details}")

        if info["tier"] not in allowed_tiers:
            continue
        if tier in {"canon", "verified"} and not info["ok"]:
            if not (allow_stale and {e["code"] for e in info["errors"]} <= {"stale_source_hash"}):
                details = "; ".join(f"{e['code']}: {e['message']}" for e in info["errors"])
                raise KernelError(f"Concept '{info['id']}' ({info['path']}) failed verification: {details}")

        records[info["id"]] = {
            "id": info["id"],
            "type": ctype,
            "title": info["title"],
            "description": info["description"],
            "path": info["path"],
            "tier": info["tier"],
            "status": info["status"],
            "verified": info["verified"],
            "schema": info["schema"],
            "data": info["data"] if info["data"] is not None else {},
            "x_documents": info["x_documents"],
            "x_relations": info["x_relations"],
            "source_hashes": info["source_hashes"],
        }

    return dict(sorted(records.items()))


def get_concept(root: Path, concept_id: str, **kwargs: Any) -> dict[str, Any]:
    """Return one verified concept record by ID or raise KernelError."""
    records = load_concepts(root, **kwargs)
    if concept_id not in records:
        raise KernelError(f"Concept '{concept_id}' not found in admitted tier")
    return records[concept_id]


def export_command(
    root: Path,
    concept_type: str | None = None,
    tier: str = "canon",
    bundle_arg: str | None = None,
    include_schemas: bool = False,
    allow_stale: bool = False,
    typed_only: bool = False,
    output_arg: str | None = None,
) -> tuple[dict[str, Any], int]:
    bundle = resolve_bundle(root, bundle_arg)
    catalog = build_bundle_catalog(root, bundle)
    concepts = load_concepts(
        root,
        concept_type=concept_type,
        tier=tier,
        bundle_arg=bundle_arg,
        include_schemas=include_schemas,
        allow_stale=allow_stale,
        typed_only=typed_only,
    )
    schemas_out = {
        dtype: {
            "id": s["schema_id"],
            "defines_type": dtype,
            "path": s["path"],
            "tier": s["tier"],
            "additional_fields": s["additional_fields"],
            "fields": s["fields"],
        }
        for dtype, s in sorted(catalog["schemas_by_type"].items())
        if (tier == "all" or (tier == "verified" and s["tier"] in {"canon", "verified_draft"}) or s["tier"] == "canon")
    }
    payload = {
        "bundle": bundle.relative_to(root).as_posix() if is_within(bundle, root) else str(bundle),
        "tier": tier,
        "type_filter": concept_type,
        "count": len(concepts),
        "schemas": schemas_out,
        "concepts": concepts,
    }
    if output_arg:
        out_path = project_path(root, output_arg) if not Path(output_arg).is_absolute() else Path(output_arg).resolve()
        if not is_within(out_path, root):
            raise KernelError(f"Export output escapes repository root: {output_arg}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload, 0


def verify_command(
    root: Path,
    targets: list[str],
    bundle_arg: str | None = None,
    write: bool = False,
) -> tuple[dict[str, Any], int]:
    bundle = resolve_bundle(root, bundle_arg)
    if not bundle.is_dir():
        raise KernelError(f"Knowledge bundle does not exist: {bundle}")
    graph_ids = known_graph_nodes(root)
    catalog = build_bundle_catalog(root, bundle)
    if targets:
        cards = []
        for t in targets:
            candidate = Path(t)
            if not candidate.is_absolute():
                if (root / candidate).is_file():
                    candidate = root / candidate
                elif (bundle / candidate).is_file():
                    candidate = bundle / candidate
                elif (bundle / "_drafts" / candidate).is_file():
                    candidate = bundle / "_drafts" / candidate
                elif (bundle / "_canon" / candidate).is_file():
                    candidate = bundle / "_canon" / candidate
                else:
                    candidate = root / candidate
            cards.append(candidate.resolve())
    else:
        cards = iter_cards(bundle)

    results: list[dict[str, Any]] = []
    updated: list[str] = []
    all_ok = True
    for card in cards:
        parts = card.relative_to(bundle).parts if is_within(card, bundle) else ()
        can_refresh = write and ("_drafts" in parts or "_canon" in parts)
        info = verify_card(
            root,
            bundle,
            card,
            graph_ids=graph_ids,
            check_recorded_hashes=not can_refresh,
            catalog=catalog,
        )
        if can_refresh and info["ok"]:
            meta, body, _ = split_frontmatter(card.read_text(encoding="utf-8"))
            assert isinstance(meta, dict)
            meta["verified"] = True
            meta["verified_at"] = today_iso()
            meta["x-source-hashes"] = info["source_hashes"]
            card.write_text(dump_frontmatter(meta, body), encoding="utf-8")
            catalog = build_bundle_catalog(root, bundle)
            info = verify_card(root, bundle, card, graph_ids=graph_ids, check_recorded_hashes=True, catalog=catalog)
            updated.append(info["path"])
        if not info["ok"]:
            all_ok = False
        results.append(info)

    return {
        "bundle": bundle.relative_to(root).as_posix(),
        "ok": all_ok,
        "verified_count": sum(1 for r in results if r["ok"]),
        "updated": updated,
        "cards": results,
    }, int(not all_ok)


def _rewrite_relative_links_for_move(meta: dict[str, Any], body: str, src: Path, dst: Path, root: Path) -> tuple[dict[str, Any], str]:
    if src.parent.resolve() == dst.parent.resolve():
        return meta, body
    new_meta = dict(meta)
    new_sources = []
    for item in meta.get("sources") or []:
        if isinstance(item, dict) and item.get("url") and not _is_external_href(str(item["url"])):
            raw_url = str(item["url"])
            path_part, sep, frag = raw_url.partition("#")
            resolved = (src.parent / path_part).resolve()
            if is_within(resolved, root) and resolved.exists():
                rel = Path(os.path.relpath(resolved, dst.parent)).as_posix()
                item = dict(item, url=rel + (sep + frag if sep else ""))
        new_sources.append(item)
    if new_sources:
        new_meta["sources"] = new_sources

    def repl(match: re.Match[str]) -> str:
        label, href = match.group(1), match.group(2).strip()
        if not href or href.startswith("#") or _is_external_href(href):
            return match.group(0)
        path_part, sep, frag = href.partition("#")
        resolved = (src.parent / path_part).resolve()
        if is_within(resolved, root) and resolved.exists():
            rel = Path(os.path.relpath(resolved, dst.parent)).as_posix()
            return f"[{label}]({rel}{sep + frag if sep else ''})"
        return match.group(0)

    return new_meta, MD_LINK_RE.sub(repl, body)


def _refresh_bundle_index_and_log(bundle: Path, promoted_entries: list[dict[str, str]]) -> None:
    index_path = bundle / "index.md"
    log_path = bundle / "log.md"
    canon_cards: list[tuple[str, str]] = []
    draft_cards: list[tuple[str, str]] = []
    for card in iter_cards(bundle):
        rel = card.relative_to(bundle).as_posix()
        meta, _, _ = split_frontmatter(card.read_text(encoding="utf-8"))
        title = str((meta or {}).get("title") or card.stem)
        if "_canon" in Path(rel).parts:
            canon_cards.append((title, rel))
        elif "_drafts" in Path(rel).parts:
            draft_cards.append((title, rel))

    if index_path.is_file():
        idx_meta, idx_body, err = split_frontmatter(index_path.read_text(encoding="utf-8"))
        if not err and isinstance(idx_meta, dict):
            if canon_cards:
                idx_meta["status"] = "stable"
                idx_meta["verified"] = True
            trailing_lines = [
                line
                for line in idx_body.splitlines()
                if line.startswith("Retrieval receipts") or line.startswith("The frozen comparison")
            ]
            lines = ["# Knowledge bundle", ""]
            if canon_cards:
                lines.append(
                    f"This bundle holds {len(canon_cards)} promoted canonical card(s) in `_canon/` "
                    f"and {len(draft_cards)} draft card(s) in `_drafts/`."
                )
                lines.extend(["", "## Canonical cards", ""])
                for title, rel in sorted(canon_cards, key=lambda x: x[1]):
                    lines.append(f"- [{title}]({rel})")
            else:
                lines.append("No promoted canonical card exists in this bundle.")
            if draft_cards:
                lines.extend(["", "## Draft cards", ""])
                for title, rel in sorted(draft_cards, key=lambda x: x[1]):
                    lines.append(f"- [{title}]({rel})")
            if trailing_lines:
                lines.extend([""] + trailing_lines)
            index_path.write_text(dump_frontmatter(idx_meta, "\n".join(lines) + "\n"), encoding="utf-8")

    if log_path.is_file() and promoted_entries:
        log_text = log_path.read_text(encoding="utf-8")
        if not log_text.endswith("\n"):
            log_text += "\n"
        for entry in promoted_entries:
            log_text += (
                f"- {today_iso()}: Promoted `{entry['slug']}` to `_canon/` "
                f"({entry['gate']}; {entry['source_count']} source sha256 anchor(s) verified).\n"
            )
        log_path.write_text(log_text, encoding="utf-8")


def _is_schema_card(path: Path) -> bool:
    meta, _, err = split_frontmatter(path.read_text(encoding="utf-8", errors="replace"))
    return not err and isinstance(meta, dict) and meta.get("type") == "Schema"


def promote_command(
    root: Path,
    targets: list[str],
    bundle_arg: str | None = None,
    auto: bool = False,
    decision: str | None = None,
) -> tuple[dict[str, Any], int]:
    bundle = resolve_bundle(root, bundle_arg)
    if not bundle.is_dir():
        raise KernelError(f"Knowledge bundle does not exist: {bundle}")
    if not auto and not targets:
        raise KernelError("Specify one or more draft cards to promote, or pass --auto")

    if decision is not None:
        if not re.fullmatch(r"D-\d{3,}", decision):
            raise KernelError(f"Decision ID must match D-###: {decision}")
        if decision not in accepted_decisions(root):
            raise KernelError(f"Decision {decision} is not an accepted row in DECISIONS.md")

    draft_dir = bundle / "_drafts"
    canon_dir = bundle / "_canon"
    if targets:
        candidates: list[Path] = []
        for t in targets:
            p = Path(t)
            if not p.is_absolute():
                p = (root / p) if (root / p).is_file() else (draft_dir / p.name)
            p = p.resolve()
            if not is_within(p, draft_dir) or not p.is_file():
                raise KernelError(f"Promotion candidate must exist under {draft_dir.relative_to(root)}: {t}")
            candidates.append(p)
    else:
        candidates = sorted(draft_dir.glob("*.md")) if draft_dir.is_dir() else []

    # Promote type: Schema cards ahead of instance cards so instances validate against newly promoted canonical schemas.
    candidates = sorted(candidates, key=lambda p: (0 if _is_schema_card(p) else 1, p.name))

    graph_ids = known_graph_nodes(root)
    promoted: list[dict[str, Any]] = []
    held: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    log_entries: list[dict[str, str]] = []

    for card in candidates:
        catalog = build_bundle_catalog(root, bundle)
        info = verify_card(root, bundle, card, graph_ids=graph_ids, check_recorded_hashes=False, catalog=catalog)
        if not info["ok"]:
            if not auto:
                details = "; ".join(f"{e['code']}: {e['message']}" for e in info["errors"])
                raise KernelError(f"Cannot promote unverified draft {info['path']}: {details}")
            blocked.append({"path": info["path"], "errors": info["errors"]})
            continue

        if info.get("hold") and decision is None:
            meta, body, _ = split_frontmatter(card.read_text(encoding="utf-8"))
            assert isinstance(meta, dict)
            meta["verified"] = True
            meta["verified_at"] = today_iso()
            meta["x-source-hashes"] = info["source_hashes"]
            card.write_text(dump_frontmatter(meta, body), encoding="utf-8")
            if not auto:
                raise KernelError(
                    f"Draft {info['path']} passed mechanical verification but has an active hold ({info['hold']}); "
                    "resolve x-awaiting or pass --decision D-###"
                )
            held.append({"path": info["path"], "reason": info["hold"], "verified": True})
            continue

        canon_dir.mkdir(parents=True, exist_ok=True)
        dest = canon_dir / card.name
        if dest.exists():
            raise KernelError(f"Canonical target already exists: {dest.relative_to(root)}")

        meta, body, _ = split_frontmatter(card.read_text(encoding="utf-8"))
        assert isinstance(meta, dict)
        meta, body = _rewrite_relative_links_for_move(meta, body, card, dest, root)
        gate_label = f"decision:{decision}" if decision else "mechanical-gate"
        meta["status"] = "stable"
        meta["verified"] = True
        meta["verified_at"] = today_iso()
        meta["promoted_at"] = today_iso()
        meta["x-promoted-by"] = gate_label
        if decision:
            meta["x-accepted-by"] = decision
        meta["x-source-hashes"] = info["source_hashes"]

        # Temporarily move draft aside while validating canonical destination so duplicate-id checks stay accurate.
        backup_bytes = card.read_bytes()
        card.unlink()
        try:
            dest.write_text(dump_frontmatter(meta, body), encoding="utf-8")
            post_catalog = build_bundle_catalog(root, bundle)
            post = verify_card(root, bundle, dest, graph_ids=graph_ids, check_recorded_hashes=True, catalog=post_catalog)
            if not post["ok"]:
                dest.unlink(missing_ok=True)
                card.write_bytes(backup_bytes)
                details = "; ".join(f"{e['code']}: {e['message']}" for e in post["errors"])
                if not auto:
                    raise KernelError(f"Post-promotion verification failed for {dest.name}: {details}")
                blocked.append({"path": info["path"], "errors": post["errors"]})
                continue
        except Exception:
            if not dest.exists() and not card.exists():
                card.write_bytes(backup_bytes)
            raise

        promoted.append(
            {
                "id": post["id"],
                "type": post["type"],
                "from": info["path"],
                "to": post["path"],
                "gate": gate_label,
                "typed": post.get("data") is not None,
                "sources_verified": len(info["source_hashes"]),
            }
        )
        log_entries.append(
            {
                "slug": card.stem,
                "gate": gate_label,
                "source_count": str(len(info["source_hashes"])),
            }
        )

    if log_entries:
        _refresh_bundle_index_and_log(bundle, log_entries)
        bundle_check = validate_bundle(bundle)
        if not bundle_check.ok:
            details = "; ".join(f"{e.path}:{e.code}:{e.message}" for e in bundle_check.errors)
            raise KernelError(f"Bundle validation failed after promotion: {details}")

    exit_code = 1 if blocked else 0
    return {
        "bundle": bundle.relative_to(root).as_posix(),
        "promoted": promoted,
        "held": held,
        "blocked": blocked,
        "census": census(root, bundle_arg)[0]["tiers"],
    }, exit_code


def _specificity_key(root: Path, rel_path: str) -> tuple[int, int, str]:
    """Deterministic epistemic + role specificity order (replaces raw alphabetical sorting)."""
    full = root / rel_path
    meta: dict[str, Any] = {}
    if rel_path.endswith(".md") and full.is_file():
        parsed, _, err = split_frontmatter(full.read_text(encoding="utf-8", errors="replace"))
        if not err and isinstance(parsed, dict):
            meta = parsed
    x_docs = meta.get("x-documents") if isinstance(meta.get("x-documents"), list) else []
    breadth = len(x_docs)
    parts = Path(rel_path).parts

    if "_canon" in parts and meta.get("status") == "stable" and meta.get("verified") is True:
        return (0, breadth, rel_path)
    if "_drafts" in parts and meta.get("verified") is True:
        return (1, breadth, rel_path)
    if "_drafts" in parts:
        return (2, breadth, rel_path)
    if parts and parts[0] in {"sources", "skills", "prompts"} or rel_path in {"AGENTS.md", "PLAN.md", "development/DECISIONS.md"}:
        return (3, breadth, rel_path)
    if parts[:2] == ("development", "evidence") or rel_path == "development/PLANS.md":
        return (4, breadth, rel_path)
    if parts and parts[0] == "architecture":
        return (5, breadth if breadth else 99, rel_path)
    return (4, breadth, rel_path)


def retrieve_command(
    root: Path,
    node: str | None = None,
    pattern: str | None = None,
    scope: str = "draft-permitted",
    method: str = "graph",
    corpus: list[str] | None = None,
    bundle_arg: str | None = None,
) -> tuple[dict[str, Any], int]:
    if scope not in {"draft-permitted", "canon"}:
        raise KernelError(f"Unsupported scope: {scope}")
    if method not in {"graph", "plain"}:
        raise KernelError(f"Unsupported retrieval method: {method}")
    if method == "graph" and not node:
        raise KernelError("Graph retrieval requires --node NODE")
    if method == "plain" and not pattern:
        raise KernelError("Plain retrieval requires --pattern REGEX")

    bundle = resolve_bundle(root, bundle_arg)
    if corpus:
        allowed = {Path(p).as_posix() for p in corpus}
    else:
        names = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout.decode().split("\0")
        allowed = {n for n in names if n and (root / n).is_file() and not (root / n).is_symlink()}

    candidates: list[str] = []
    if method == "plain":
        assert pattern is not None
        regex = re.compile(pattern, re.IGNORECASE)
        for rel in sorted(allowed):
            full = root / rel
            if not full.is_file():
                continue
            text = full.read_text(encoding="utf-8", errors="ignore")
            if regex.search(text):
                candidates.append(rel)
    else:
        from kernel.graph import Index

        assert node is not None
        idx = Index(root)
        nid = idx.resolve(node)
        docs = sorted(
            {
                e["s"][2:]
                for e in idx.related(nid)
                if e["type"] == "documents" and e["t"] == nid and e["s"].startswith("F:") and e["s"][2:] in allowed
            }
        )
        candidates.extend(docs)
        for doc in docs:
            refs = sorted(
                {
                    e["t"][2:]
                    for e in idx.related("F:" + doc)
                    if e["type"] == "references"
                    and e["s"] == "F:" + doc
                    and e["t"].startswith("F:")
                    and e["t"][2:] in allowed
                }
            )
            for ref in refs:
                if ref not in candidates:
                    candidates.append(ref)

    admitted: list[str] = []
    rejected: list[dict[str, Any]] = []
    graph_ids = known_graph_nodes(root)
    catalog = build_bundle_catalog(root, bundle)

    for rel in candidates:
        if scope == "canon":
            full = root / rel
            is_canon_path = is_within(full, bundle / "_canon") if bundle.is_dir() else ("_canon" in Path(rel).parts)
            text = full.read_text(encoding="utf-8", errors="replace")
            meta, _, err = split_frontmatter(text)
            meta = meta if (not err and isinstance(meta, dict)) else {}
            if not is_canon_path:
                rejected.append(
                    {
                        "path": rel,
                        "status": meta.get("status"),
                        "verified": meta.get("verified"),
                        "reason": "Outside knowledge/_canon/ admission tier",
                    }
                )
                continue
            info = verify_card(root, bundle, full, graph_ids=graph_ids, check_recorded_hashes=True, catalog=catalog)
            if not (meta.get("status") == "stable" and meta.get("verified") is True and info["hashes_fresh"] and info["ok"]):
                reason = (
                    "Stale supporting source sha256"
                    if not info["hashes_fresh"]
                    else "Not an admitted canonical card (requires status=stable, verified=true and passing schema checks)"
                )
                rejected.append(
                    {
                        "path": rel,
                        "status": meta.get("status"),
                        "verified": meta.get("verified"),
                        "reason": reason,
                    }
                )
                continue
        admitted.append(rel)

    baseline_path_order = sorted(admitted)
    ranked = sorted(admitted, key=lambda p: _specificity_key(root, p))

    policy_sources: list[dict[str, str]] = []
    if scope == "canon" and (rejected or not ranked):
        if (root / POLICY_REL).is_file() and (not corpus or POLICY_REL in allowed):
            policy_sources.append(
                {
                    "path": POLICY_REL,
                    "heading": POLICY_HEADING,
                    "reason": "Governing canon-quarantine admission policy for rejected or empty canonical queries",
                }
            )
        bundle_index = (bundle / "index.md").relative_to(root).as_posix() if bundle.is_dir() and (bundle / "index.md").is_file() else None
        if bundle_index and (not corpus or bundle_index in allowed):
            policy_sources.append(
                {
                    "path": bundle_index,
                    "heading": "# Knowledge bundle",
                    "reason": "Bundle admission index and tier inventory",
                }
            )

    return {
        "method": method,
        "scope": scope,
        "node": node,
        "pattern": pattern,
        "candidates": candidates,
        "returned": ranked,
        "baseline_path_order": baseline_path_order,
        "rejected": rejected,
        "policy_sources": policy_sources,
    }, 0


def dispatch(args: Any, root: Path) -> tuple[dict[str, Any], int]:
    sub = args.knowledge_command
    if sub == "census":
        return census(root, args.bundle)
    if sub == "verify":
        return verify_command(root, args.cards, args.bundle, write=args.write)
    if sub == "promote":
        return promote_command(root, args.cards, args.bundle, auto=args.auto, decision=args.decision)
    if sub == "retrieve":
        return retrieve_command(
            root,
            node=args.node,
            pattern=args.pattern,
            scope=args.scope,
            method=args.method,
            corpus=args.corpus or None,
            bundle_arg=args.bundle,
        )
    if sub == "export":
        return export_command(
            root,
            concept_type=args.type,
            tier=args.tier,
            bundle_arg=args.bundle,
            include_schemas=args.include_schemas,
            allow_stale=args.allow_stale,
            typed_only=args.typed_only,
            output_arg=args.output,
        )
    raise KernelError(f"Unknown knowledge subcommand: {sub}")


def register(subs: Any) -> None:
    know = subs.add_parser(
        "knowledge",
        help="Verify, promote, census, export and retrieve typed OKF knowledge cards",
        description="Mechanical verification, typed concept schemas, two-tier promotion gate, export and specificity-ranked OKF retrieval.",
    )
    ksubs = know.add_subparsers(dest="knowledge_command", required=True)

    c_sub = ksubs.add_parser("census", help="Report counts per OKF tier, typed schemas, holds and strict tier errors")
    c_sub.add_argument("--repo", default=".", help="Project root (default: current folder)")
    c_sub.add_argument("--bundle", default=None, help="Relative path of OKF bundle (default: knowledge)")

    v_sub = ksubs.add_parser(
        "verify",
        help="Mechanically check schema fields, relations, footnotes, source sha256 hashes, links, quotes and graph anchors",
    )
    v_sub.add_argument("cards", nargs="*", help="Optional card paths to verify (default: all bundle cards)")
    v_sub.add_argument("--repo", default=".", help="Project root (default: current folder)")
    v_sub.add_argument("--bundle", default=None, help="Relative path of OKF bundle (default: knowledge)")
    v_sub.add_argument("--write", action="store_true", help="Stamp verified: true and x-source-hashes on passing drafts")

    p_sub = ksubs.add_parser(
        "promote",
        help="Promote mechanically verified drafts into _canon/ (--auto for all eligible drafts, --decision D-### for holds)",
    )
    p_sub.add_argument("cards", nargs="*", help="Draft cards to promote")
    p_sub.add_argument("--repo", default=".", help="Project root (default: current folder)")
    p_sub.add_argument("--bundle", default=None, help="Relative path of OKF bundle (default: knowledge)")
    p_sub.add_argument("--auto", action="store_true", help="Promote all drafts that pass mechanical checks with no active hold")
    p_sub.add_argument("--decision", default=None, help="Accepted owner decision ID (D-###) authorizing promotion or overriding a hold")

    r_sub = ksubs.add_parser(
        "retrieve",
        help="Retrieve knowledge and sources ordered by epistemic specificity, attaching policy on canon rejections",
    )
    r_sub.add_argument("--repo", default=".", help="Project root (default: current folder)")
    r_sub.add_argument("--bundle", default=None, help="Relative path of OKF bundle (default: knowledge)")
    r_sub.add_argument("--method", choices=("graph", "plain"), default="graph", help="Retrieval method")
    r_sub.add_argument("--node", default=None, help="Graph node reference for graph method")
    r_sub.add_argument("--pattern", default=None, help="Regex pattern for plain method")
    r_sub.add_argument("--scope", choices=("draft-permitted", "canon"), default="draft-permitted", help="Epistemic admission scope")
    r_sub.add_argument("--corpus", action="append", default=[], help="Restrict candidate paths (repeatable)")

    e_sub = ksubs.add_parser(
        "export",
        help="Export verified typed concepts as deterministic JSON for direct runtime code consumption",
    )
    e_sub.add_argument("--repo", default=".", help="Project root (default: current folder)")
    e_sub.add_argument("--bundle", default=None, help="Relative path of OKF bundle (default: knowledge)")
    e_sub.add_argument("--type", default=None, help="Filter by concept type (for example EngineeringPolicy)")
    e_sub.add_argument("--tier", choices=("canon", "verified", "all"), default="canon", help="Admitted tier (default: canon)")
    e_sub.add_argument("--include-schemas", action="store_true", help="Include type: Schema cards in concepts output")
    e_sub.add_argument("--allow-stale", action="store_true", help="Permit canonical concepts with stale upstream source hashes")
    e_sub.add_argument("--typed-only", action="store_true", help="Include only cards carrying a validated typed data block")
    e_sub.add_argument("-o", "--output", default=None, help="Optional output JSON path inside repository")
