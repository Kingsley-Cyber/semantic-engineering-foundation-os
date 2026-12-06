#!/usr/bin/env python3
# /// script
# requires-python = ">=3.8"
# dependencies = ["pyyaml"]
# ///
"""Check and draw an ideation-session board (references/board-format.md).

A board records one session as a small graph. Each node names the nodes it came from, so every idea carries its
lineage. This script checks the skeleton of the method by code and draws the graph. It never judges meaning:
the person and the model do that.

Usage:
  board.py check BOARD [--partial] [--json]   exit 0 when complete, 1 on any failure, 2 when BOARD cannot be read
  board.py mermaid BOARD                      print a Mermaid flowchart of the session
  board.py selftest                           show that the checker passes a good board and fails broken ones

BOARD is YAML (needs PyYAML; `uv run board.py ...` installs it) or JSON (standard library only).
--partial turns the method checks into warnings, for a board in the middle of a live session.
"""
import argparse
import copy
import json
import sys
from pathlib import Path

KINDS = ("target", "before", "default", "near", "far", "spark", "road", "salvage", "idea", "taste")
PROVS = ("explicit", "inferred", "assumed")
MODES = ("live", "solo", "kit")
VERDICTS = ("keep", "kill")


class BoardError(Exception):
    """The board file cannot be read."""


def load(path):
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise BoardError("cannot read {}: {}".format(path, exc))
    if path.suffix.lower() == ".json":
        try:
            return json.loads(text)
        except ValueError as exc:
            raise BoardError("{} is not valid JSON: {}".format(path, exc))
    try:
        import yaml
    except ImportError:
        raise BoardError("reading YAML needs PyYAML: run `uv run board.py ...`, install pyyaml, or pass a .json board")
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise BoardError("{} is not valid YAML: {}".format(path, exc))


def as_list(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def unique(items):
    seen, kept = set(), []
    for item in items:
        if item not in seen:
            seen.add(item)
            kept.append(item)
    return kept


def check(board, partial=False):
    """Return (failures, warnings, report). Failures and warnings are (code, message) pairs."""
    failures, warnings = [], []

    def fail(code, message):
        failures.append((code, message))

    def method(code, message):
        (warnings if partial else failures).append((code, message))

    def warn(code, message):
        warnings.append((code, message))

    if not isinstance(board, dict) or not isinstance(board.get("session"), dict) \
            or not isinstance(board.get("nodes"), list):
        fail("S1", "the board needs a `session` mapping and a `nodes` list")
        return failures, warnings, {}
    session = board["session"]
    mode = session.get("mode")
    if mode not in MODES:
        fail("S2", "session.mode must be live, solo or kit")
    if not str(session.get("seed") or "").strip():
        fail("S2", "session.seed is empty: quote the person's starting words")

    nodes, order = {}, []
    for number, node in enumerate(board["nodes"], 1):
        if not isinstance(node, dict):
            fail("S3", "node {} is not a mapping".format(number))
            continue
        nid = node.get("id")
        if not isinstance(nid, str) or not nid.strip():
            fail("S3", "node {} has no id".format(number))
            continue
        if nid in nodes:
            fail("S3", "duplicate id " + nid)
            continue
        if node.get("kind") not in KINDS:
            fail("S3", "{}: kind must be one of {}".format(nid, ", ".join(KINDS)))
        if not str(node.get("text") or "").strip():
            fail("S3", nid + ": text is empty")
        if node.get("prov") not in PROVS:
            fail("S3", nid + ": prov must be explicit, inferred or assumed")
        nodes[nid] = node
        order.append(nid)

    def kind(nid):
        return nodes[nid].get("kind") if nid in nodes else None

    parents = {nid: [str(p) for p in as_list(nodes[nid].get("from"))] for nid in order}
    for nid in order:
        node = nodes[nid]
        for parent in parents[nid]:
            if parent == nid:
                fail("S4", nid + " lists itself in from")
            elif parent not in nodes:
                fail("S4", "{} comes from {}, which is not on the board".format(nid, parent))
            elif kind(parent) == "default":
                fail("S5", "{} is built on the default {}: leave defaults behind, and record a broken one with flips"
                     .format(nid, parent))
        for flipped in as_list(node.get("flips")):
            if kind(str(flipped)) != "default":
                fail("S6", "{} flips {}, which is not a default on the board".format(nid, flipped))
        if node.get("kind") == "road":
            verdict = node.get("verdict")
            if verdict is None:
                method("M6", nid + ": the road has no verdict yet (keep or kill)")
            elif verdict not in VERDICTS:
                fail("S8", nid + ": verdict must be keep or kill")
            elif not str(node.get("why") or "").strip():
                method("M6", nid + ": the road has a verdict but no reason (why)")
        elif "verdict" in node or "salvage_none" in node:
            fail("S8", nid + ": only a road takes a verdict or salvage_none")

    # S7: a loop in the from links. Depth-first search: 0 unseen, 1 on the current path, 2 done.
    colour = dict.fromkeys(order, 0)
    for start in order:
        if colour[start]:
            continue
        colour[start] = 1
        stack = [(start, iter(parents[start]))]
        while stack:
            nid, pending = stack[-1]
            step = next((p for p in pending if p in nodes and p != nid), None)
            if step is None:
                colour[nid] = 2
                stack.pop()
            elif colour[step] == 1:
                fail("S7", "the from links loop through {} and {}".format(nid, step))
            elif colour[step] == 0:
                colour[step] = 1
                stack.append((step, iter(parents[step])))

    def lineage(nid):
        seen, todo = set(), [p for p in parents.get(nid, []) if p in nodes]
        while todo:
            parent = todo.pop()
            if parent in seen or parent == nid:
                continue
            seen.add(parent)
            todo.extend(p for p in parents[parent] if p in nodes)
        return seen

    by_kind = {k: [nid for nid in order if kind(nid) == k] for k in KINDS}
    if not by_kind["target"]:
        method("M1", "no target: pin the end (move 1)")
    if not any(any(kind(p) == "target" for p in lineage(b)) for b in by_kind["before"]):
        method("M2", "no step back reaches the target: walk it back (move 2); each `before` comes from the target "
                     "or from the next step")
    if len(by_kind["default"]) < 3:
        method("M3", "{} defaults: name at least three (move 3)".format(len(by_kind["default"])))
    for pool in ("near", "far"):
        count = len(by_kind[pool])
        if count < 2:
            method("M4", "{} {} items: fill the pool with at least two (move 4)".format(count, pool))
        elif count < 3:
            warn("W1", "{} {} items: three make a better pool".format(count, pool))
    if not any({"near", "far"} <= {kind(p) for p in parents[s]} for s in by_kind["spark"]):
        method("M5", "no spark comes from both a near item and a far item (move 5)")
    roads = by_kind["road"]
    verdicts = [nodes[r].get("verdict") for r in roads]
    if len(roads) < 2:
        method("M6", "{} roads: explore at least two, ideally three (move 6)".format(len(roads)))
    elif len(roads) < 3:
        warn("W2", "two roads: three give a real choice")
    if roads and "kill" not in verdicts:
        method("M6", "no road was killed: kill one out loud, with a reason")
    if roads and "keep" not in verdicts:
        method("M6", "no road was kept")
    for road in roads:
        if nodes[road].get("verdict") != "kill":
            continue
        if not any(road in parents[s] for s in by_kind["salvage"]) \
                and not str(nodes[road].get("salvage_none") or "").strip():
            method("M7", "{}: the killed road has no salvage; keep its best part, or say why nothing survives "
                         "(salvage_none)".format(road))
        if mode == "live" and not any(road in parents[t] for t in by_kind["taste"]):
            warn("W3", "{}: record the kill reason as taste (a `taste` node from {})".format(road, road))
    if not by_kind["idea"]:
        method("M8", "no idea yet: land it (move 7)")

    report = {}
    for idea in by_kind["idea"]:
        for parent in parents[idea]:
            if kind(parent) == "road" and nodes[parent].get("verdict") == "kill":
                method("M9", "{} is built straight on the killed road {}: take its best part through a salvage node"
                       .format(idea, parent))
        reach = lineage(idea)
        kinds = {}
        for nid in reach:
            kinds[kind(nid)] = kinds.get(kind(nid), 0) + 1
        explicit = sorted(nid for nid in reach | {idea} if nodes[nid].get("prov") == "explicit")
        missing = []
        if not (kinds.get("target") or kinds.get("before")):
            missing.append("the end or a step back")
        if not kinds.get("near"):
            missing.append("a near item")
        if not kinds.get("far"):
            missing.append("a far item")
        if not kinds.get("spark"):
            missing.append("a spark")
        if not any(kind(n) == "road" and nodes[n].get("verdict") == "keep" for n in reach):
            missing.append("a kept road")
        if not explicit:
            missing.append("anything the person said (an explicit node)")
        if missing:
            method("M9", "{}: its lineage lacks {}".format(idea, ", ".join(missing)))
        report[idea] = {"volume": len(reach), "kinds": dict(sorted(kinds.items())), "explicit": explicit}
    return unique(failures), unique(warnings), report


def print_check(path, failures, warnings, report, as_json):
    if as_json:
        print(json.dumps({"board": str(path), "pass": not failures,
                          "failures": [{"code": c, "message": m} for c, m in failures],
                          "warnings": [{"code": c, "message": m} for c, m in warnings],
                          "ideas": report}, indent=2))
        return
    for code, message in failures:
        print("FAIL {} {}".format(code, message))
    for code, message in warnings:
        print("warn {} {}".format(code, message))
    for idea, info in report.items():
        parts = ", ".join("{} {}".format(k, v) for k, v in info["kinds"].items())
        print("{}: volume {} ({}); from the person: {}".format(
            idea, info["volume"], parts or "nothing", ", ".join(info["explicit"]) or "nothing"))
    print("{}: {} failure{}, {} warning{}".format("PASS" if not failures else "FAIL", len(failures),
                                                  "" if len(failures) == 1 else "s", len(warnings),
                                                  "" if len(warnings) == 1 else "s"))


SHAPES = {"target": ('(("', '"))'), "near": ('(["', '"])'), "far": ('(["', '"])'), "spark": ('{{"', '"}}'),
          "idea": ('[["', '"]]'), "taste": ('>"', '"]')}
STYLES = {"target": "fill:#fde68a,stroke:#b45309", "before": "fill:#fef3c7,stroke:#b45309",
          "near": "fill:#dbeafe,stroke:#1d4ed8", "far": "fill:#ede9fe,stroke:#6d28d9",
          "spark": "fill:#fce7f3,stroke:#be185d", "road": "fill:#f1f5f9,stroke:#334155",
          "killed": "fill:#f1f5f9,stroke:#64748b,stroke-dasharray:5 5,color:#64748b",
          "salvage": "fill:#ecfccb,stroke:#4d7c0f", "taste": "fill:#ffedd5,stroke:#c2410c",
          "idea": "fill:#dcfce7,stroke:#15803d,stroke-width:3px", "dflt": "fill:#f3f4f6,stroke:#9ca3af,color:#6b7280"}


def label(text, limit=70):
    text = " ".join(str(text).split())
    if len(text) > limit:
        text = text[:limit - 3].rstrip() + "..."
    return text.replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")


def mermaid(board):
    nodes = [n for n in (board.get("nodes") or []) if isinstance(n, dict) and isinstance(n.get("id"), str)]
    safe = {}
    for node in nodes:
        safe.setdefault(node["id"], "n{}".format(len(safe)))

    def define(node):
        start, end = SHAPES.get(node.get("kind"), ('["', '"]'))
        return safe[node["id"]] + start + label("{}: {}".format(node["id"], node.get("text", ""))) + end

    lines = ["flowchart LR"]
    defaults = [n for n in nodes if n.get("kind") == "default"]
    if defaults:
        lines.append('  subgraph notthis["Not this"]')
        lines += ["    " + define(n) for n in defaults]
        lines.append("  end")
    lines += ["  " + define(n) for n in nodes if n.get("kind") != "default"]
    for node in nodes:
        for parent in as_list(node.get("from")):
            if str(parent) in safe:
                lines.append("  {} --> {}".format(safe[str(parent)], safe[node["id"]]))
        for flipped in as_list(node.get("flips")):
            if str(flipped) in safe:
                lines.append("  {} -. flips .-> {}".format(safe[str(flipped)], safe[node["id"]]))
    lines += ["  classDef {} {}".format(name, style) for name, style in STYLES.items()]
    for node in nodes:
        name = {"default": "dflt"}.get(node.get("kind"), node.get("kind"))
        if node.get("kind") == "road" and node.get("verdict") == "kill":
            name = "killed"
        if name in STYLES:
            lines.append("  class {} {}".format(safe[node["id"]], name))
    return "\n".join(lines)


def good_board():
    """The finished board of the live session in references/example-session.md, as plain data."""
    def n(nid, kind, text, prov="inferred", parents=(), **extra):
        node = {"id": nid, "kind": kind, "text": text, "prov": prov}
        if parents:
            node["from"] = list(parents)
        node.update(extra)
        return node
    atc = "air-traffic control"
    return {"session": {"mode": "live", "lens": "product",
                        "seed": "I need a feature that brings people back to my budgeting app."},
            "nodes": [
                n("N1", "near", "4,000 users connect their bank, then never open the app", "explicit"),
                n("N2", "near", "About to buy something and nervous", "explicit"),
                n("N3", "near", "A user wrote: your app KNEW about the insurance", "explicit"),
                n("T0", "target", "In a shop, the app answers 'can I afford this?' before they finish asking",
                  parents=["N2"]),
                n("B1", "before", "It knows the next 14 days of bills", "explicit", ["T0"]),
                n("B2", "before", "They trust its number more than their own sums", parents=["B1"]),
                n("D1", "default", "A weekly spending email", "explicit"),
                n("D2", "default", "Budget categories and a pie chart"),
                n("D3", "default", "Streaks and badges"),
                n("D4", "default", "Round-up savings", "explicit"),
                n("F1", "far", "A clearance: one plane, one runway, one window", domain=atc),
                n("F2", "far", "The separation rule: a minimum gap that is never broken", domain=atc),
                n("F3", "far", "Warn before the conflict, not after", domain=atc),
                n("S1", "spark", "A purchase is a landing that needs clearance", parents=["N2", "F1"]),
                n("S2", "spark", "'Your app knew' means warn before the bill", parents=["N3", "F3"]),
                n("R1", "road", "The tower: scan a price, get cleared, hold or not today", parents=["S1", "B1"],
                  verdict="keep", why="Answers the shop moment directly"),
                n("R2", "road", "The separation rule: a floor you never cross, guarded days ahead",
                  parents=["F2", "S2"], verdict="keep", why="Guards the floor the user chose"),
                n("R3", "road", "The flight plan: file planned purchases before payday", parents=["S1"],
                  verdict="kill", why="Nobody plans like that"),
                n("V1", "salvage", "The order: say which purchase comes first", parents=["R3"]),
                n("K1", "taste", "Nothing that needs the user to plan ahead", "explicit", ["R3"]),
                n("I1", "idea", "Cleared: one word for any price, checked against the next 14 days and your floor",
                  parents=["R1", "R2", "V1", "T0", "N3", "B2", "K1"], flips=["D1"]),
            ]}


def selftest():
    base = good_board()

    def node(board, nid):
        return next(x for x in board["nodes"] if x["id"] == nid)

    def drop(board, *nids):
        for nid in nids:
            board["nodes"].remove(node(board, nid))

    def set_field(board, nid, field, value):
        node(board, nid)[field] = value

    def all_inferred(board):
        for x in board["nodes"]:
            x["prov"] = "inferred"

    def one_pool_sparks(board):
        set_field(board, "S1", "from", ["N2", "N3"])
        set_field(board, "S2", "from", ["N1", "N3"])

    cases = [
        ("a complete board passes", lambda b: None, None),
        ("no target", lambda b: drop(b, "T0"), "M1"),
        ("a node built on a default", lambda b: node(b, "S1")["from"].append("D1"), "S5"),
        ("a parent that is not on the board", lambda b: node(b, "S2")["from"].append("X9"), "S4"),
        ("a loop in the lineage", lambda b: node(b, "N2").setdefault("from", []).append("I1"), "S7"),
        ("a flip of something that is not a default", lambda b: set_field(b, "I1", "flips", ["F1"]), "S6"),
        ("too few defaults", lambda b: drop(b, "D3", "D4"), "M3"),
        ("no spark joins the two pools", one_pool_sparks, "M5"),
        ("a road with a verdict but no reason", lambda b: set_field(b, "R1", "why", ""), "M6"),
        ("a killed road with no salvage", lambda b: set_field(b, "V1", "from", ["R1"]), "M7"),
        ("an idea built straight on a killed road", lambda b: node(b, "I1")["from"].append("R3"), "M9"),
        ("nothing the person said reaches the idea", all_inferred, "M9"),
    ]
    behaved = 0
    for name, mutate, code in cases:
        board = copy.deepcopy(base)
        mutate(board)
        failures, _, report = check(board)
        codes = [c for c, _ in failures]
        ok = (not failures) if code is None else (code in codes)
        behaved += ok
        detail = "volume {}".format(report["I1"]["volume"]) if code is None and "I1" in report else ", ".join(codes)
        print("{} {} (expected {}; got {})".format("ok   " if ok else "WRONG", name, code or "no failure",
                                                  detail or "no failure"))
    board = copy.deepcopy(base)
    drop(board, "I1")
    failures, warnings, _ = check(board, partial=True)
    ok = not failures and "M8" in [c for c, _ in warnings]
    behaved += ok
    print("{} a board in mid-session passes --partial with M8 as a warning".format("ok   " if ok else "WRONG"))
    total = len(cases) + 1
    print("selftest: {} of {} cases behaved".format(behaved, total))
    return 0 if behaved == total else 1


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command")
    check_parser = sub.add_parser("check", help="check a board; exit 1 on any failure")
    check_parser.add_argument("board")
    check_parser.add_argument("--partial", action="store_true", help="method checks become warnings")
    check_parser.add_argument("--json", action="store_true", help="print the result as JSON")
    sub.add_parser("mermaid", help="print a Mermaid flowchart of a board").add_argument("board")
    sub.add_parser("selftest", help="prove the checker passes a good board and fails broken ones")
    args = parser.parse_args(argv)
    if args.command == "selftest":
        return selftest()
    if args.command not in ("check", "mermaid"):
        parser.print_help()
        return 2
    try:
        board = load(args.board)
    except BoardError as exc:
        print("board.py: " + str(exc), file=sys.stderr)
        return 2
    if args.command == "mermaid":
        if not isinstance(board, dict):
            print("board.py: the board is not a mapping", file=sys.stderr)
            return 2
        print(mermaid(board))
        return 0
    failures, warnings, report = check(board, partial=args.partial)
    print_check(args.board, failures, warnings, report, args.json)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
