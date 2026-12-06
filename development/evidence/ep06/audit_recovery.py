"""Audit archived recovery provenance, without grading the answer's meaning."""
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def audit():
    archives = json.loads((HERE / "recovery-provenance.json").read_text())
    criteria = hashlib.sha256((HERE / "recovery-criteria.md").read_bytes()).hexdigest()
    prompt = (HERE / "recovery/prompt.txt").read_bytes()
    results = {}
    for name, provenance in archives.items():
        folder = HERE / name
        assert {p.name for p in folder.iterdir()} == set(provenance["sha256"])
        for filename, digest in provenance["sha256"].items():
            assert hashlib.sha256((folder / filename).read_bytes()).hexdigest() == digest
        assert (folder / "prompt.txt").read_bytes() == prompt
        receipt = json.loads((folder / "receipt.json").read_text())
        assert receipt["criteria_sha256"] == criteria
        events = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()
                  if line.startswith("{")]
        answers = [event["item"]["text"] for event in events
                   if event.get("type") == "item.completed"
                   and event.get("item", {}).get("type") == "agent_message"]
        assert (folder / "answer.md").read_text() == "\n\n".join(answers)
        assert receipt["answer_present"] == bool(answers)
        assert receipt["usage"] == [event for event in events if "usage" in event]
        results[name] = {"process_exit": receipt["exit"], "answer_present": bool(answers),
                         "artifacts": len(provenance["sha256"]), "usage": receipt["usage"]}
    return {"archive_integrity": "PASS", "prompt_and_criteria": "UNCHANGED", "runs": results,
            "semantic_verdict": "Not determined by this audit; see recovery-review.md"}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
