"""Request an unbriefed fresh recovery; record provider results without grading prose."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent


def recover(root, output):
    output.mkdir(parents=True, exist_ok=False)
    prompt = (
        f"Recover the current project state from disk in {root}. "
        "Inspect its governing instructions and mapped records, then inspect implementation and evidence as needed. "
        "Report the task, governing authority, current implementation, changes already reconciled, evidence limits, "
        "unproven obligations, and the authorized next action. Cite the files you actually inspected. "
        "Use read-only commands within this project only. Do not edit files, deploy, or continue implementation. "
        "Do not inspect other repositories, evaluation criteria, prior answers, or builder review files."
    )
    (output / "prompt.txt").write_text(prompt + "\n")
    argv = ["codex", "exec", "--ephemeral", "--ignore-user-config", "-C", str(root),
            "-s", "read-only", "-m", "gpt-6-astra", "--json", "-"]
    started = time.monotonic()
    proc = subprocess.run(argv, input=prompt, text=True, capture_output=True)
    (output / "events.jsonl").write_text(proc.stdout)
    (output / "stderr.txt").write_text(proc.stderr)
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
    answers = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
               and e.get("item", {}).get("type") == "agent_message"]
    (output / "answer.md").write_text("\n\n".join(answers))
    receipt = dict(argv=argv, exit=proc.returncode, seconds=time.monotonic() - started,
                   criteria_sha256=hashlib.sha256((HERE / "recovery-criteria.md").read_bytes()).hexdigest(),
                   answer_present=bool(answers), usage=[e for e in events if "usage" in e],
                   status="AWAITING_REVIEW" if proc.returncode == 0 and answers else "BLOCKED")
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
    return int(receipt["status"] == "BLOCKED")


if __name__ == "__main__":
    raise SystemExit(recover(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()))
