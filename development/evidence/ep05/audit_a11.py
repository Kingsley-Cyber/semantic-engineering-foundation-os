"""Audit preserved A11 receipts; semantic judgments remain in a11-review.md."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex


HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(snapshot_root=None):
    criteria = json.loads((HERE / "a11-criteria.json").read_text())
    snapshot = json.loads((HERE / "a11-snapshot.json").read_text())
    receipt = json.loads((HERE / "a11-retry/receipt.json").read_text())
    assert receipt["criteria_sha256"] == digest(HERE / "a11-criteria.json")
    assert receipt["source_receipt_sha256"] == digest(HERE / "source.json")
    expected = {(task["id"], mode) for task in criteria["tasks"] for mode in ("plain", "graph")}
    assert len(receipt["runs"]) == len(expected)
    assert {(r["task"], r["mode"]) for r in receipt["runs"]} == expected
    if snapshot_root is not None:
        for path, sha in snapshot.items():
            assert digest(snapshot_root / path) == sha, path
    rows = []
    for run in receipt["runs"]:
        folder = HERE / "a11-retry" / (run["task"] + "-" + run["mode"])
        assert digest(folder / "events.jsonl") == run["events_sha256"]
        assert (folder / "stderr.txt").read_text() == run["stderr"]
        assert run["exit"] == 0 and run["answer_present"]
        task = next(t for t in criteria["tasks"] if t["id"] == run["task"])
        assert (folder / "prompt.txt").read_text().startswith(task["prompt"] + "\n\n")
        events = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()]
        assert [e for e in events if "usage" in e] == run["usage"]
        usage = {key: sum(e["usage"][key] for e in run["usage"]) for key in run["usage"][0]["usage"]}
        commands, reads, answers = [], set(), []
        for event in events:
            if event.get("type") != "item.completed":
                continue
            item = event["item"]
            if item["type"] == "agent_message":
                answers.append(item)
                continue
            assert item["type"] == "command_execution", item["type"]
            shell = shlex.split(item["command"])
            assert shell[:2] == ["/bin/zsh", "-lc"] and len(shell) == 3
            lexer = shlex.shlex(shell[2], posix=True, punctuation_chars=";|\n")
            lexer.whitespace = " \t\r"
            lexer.whitespace_split = True
            segments, segment = [], []
            for token in lexer:
                if token and set(token) <= set(";|\n"):
                    if segment:
                        segments.append(segment)
                        segment = []
                else:
                    segment.append(token)
            if segment:
                segments.append(segment)
            direct = set()
            for segment in segments:
                # These receipts use only these read-only shell forms. Fail on new forms.
                assert segment[0] in {"pwd", "rg", "cat", "nl", "sed", "head", "find", "ls"}, segment
                if segment[0] in {"cat", "nl", "sed", "head"}:
                    direct.update(token for token in segment[1:] if token in snapshot)
            output = item["aggregated_output"]
            assert "tokens truncated" not in output and "Output truncated" not in output
            excerpts = set(re.findall(r"^([^\n:]+):\d+[:-]", output, re.MULTILINE))
            excerpts.update(re.findall(r"^([^\n:]+)-\d+-", output, re.MULTILINE))
            assert excerpts <= snapshot.keys(), excerpts - snapshot.keys()
            observed = direct | excerpts
            reads.update(observed)
            commands.append({"item": item["id"], "exit": item["exit_code"],
                             "direct_reads": sorted(direct), "search_excerpt_reads": sorted(excerpts)})
        assert answers
        rows.append({"task": run["task"], "mode": run["mode"], "final_answer_item": answers[-1]["id"],
                     "unique_files_read": len(reads), "files_read": sorted(reads),
                     "production_python_files_read": sum(p.startswith("src/") and p.endswith(".py") for p in reads),
                     "graph_commands": 0, "context_excerpt_reads": [], "commands": commands,
                     "usage": usage, "total_tokens": usage["input_tokens"] + usage["output_tokens"]})
    return {"receipt_integrity": "PASS", "snapshot_files": len(snapshot),
            "snapshot_matches": snapshot_root is not None,
            "method": "Count explicit content reads and returned search excerpts; exclude filename listings and empty searches.",
            "graph_observation": "No graph commands in either graph-enabled run. Savings cannot be attributed to graph assistance.",
            "review": "a11-review.md contains builder judgments, not an automated or independent correctness verdict.",
            "runs": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.snapshot), indent=2) + "\n", end="")
