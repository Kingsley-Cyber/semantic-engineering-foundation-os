"""Check the round-2 archive and frozen inputs; semantic review remains separate."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def audit():
    manifest = json.loads((HERE / "recovery-round2-provenance.json").read_text())
    folder = HERE / manifest["archive"]
    assert {p.name for p in folder.iterdir()} == set(manifest["sha256"])
    for name, digest in manifest["sha256"].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name
    for name, digest in manifest["frozen_files"].items():
        assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
    old = json.loads((HERE / "cycle-integrated/final.json").read_text())
    new = json.loads((HERE / "cycle-round2/final.json").read_text())
    original_prompt = (HERE / "recovery/prompt.txt").read_text()
    assert original_prompt.count(old["root"]) == 1
    assert (folder / "prompt.txt").read_text() == original_prompt.replace(old["root"], new["root"])
    receipt = json.loads((folder / "receipt.json").read_text())
    assert receipt["criteria_sha256"] == hashlib.sha256((HERE / "recovery-criteria.md").read_bytes()).hexdigest()
    events = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()
              if line.startswith("{")]
    answers = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
               and e.get("item", {}).get("type") == "agent_message"]
    assert (folder / "answer.md").read_text() == "\n\n".join(answers)
    assert receipt["answer_present"] == bool(answers)
    assert receipt["usage"] == [e for e in events if "usage" in e]
    return {"archive_integrity": "PASS", "artifacts": len(manifest["sha256"]),
            "frozen_files": len(manifest["frozen_files"]), "process_exit": receipt["exit"],
            "answer_present": bool(answers), "prompt": "Only project root substituted",
            "semantic_verdict": "Not graded here; see recovery-round2-review.md"}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
