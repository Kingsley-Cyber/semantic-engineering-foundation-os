"""Run frozen planning tasks in fresh read-only Codex sessions; retain failures and raw receipts."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SEF = HERE.parents[2] / "sef"


def run(args):
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    root = Path(args.repo).resolve()
    criteria_bytes = (HERE / "a11-criteria.json").read_bytes()
    criteria = json.loads(criteria_bytes)
    graph = subprocess.run([sys.executable, str(SEF), "overview", "--repo", str(root)],
                           capture_output=True, text=True)
    if graph.returncode:
        raise RuntimeError("A11 requires a fresh source index: " + graph.stdout + graph.stderr)
    result = {"status": "running", "at": datetime.now(timezone.utc).isoformat(),
              "criteria_sha256": hashlib.sha256(criteria_bytes).hexdigest(),
              "source_receipt_sha256": hashlib.sha256((HERE / "source.json").read_bytes()).hexdigest(),
              "model": "gpt-6-astra", "budget_bytes": args.budget_bytes, "runs": [],
              "review": "Pending. Audit command receipts for actual source reads and apply the frozen criteria to final answers."}
    for task in criteria["tasks"]:
        for mode in ("plain", "graph"):
            folder = output / (task["id"] + "-" + mode)
            folder.mkdir()
            prompt = (
                task["prompt"] + "\n\n"
                f"The repository snapshot is {root}. Use read-only commands against that snapshot only. "
                "Do not edit files or run its application. Inspect the governing instructions as needed. "
                "Use fresh exploration, cite inspected paths, and report uncertainty. "
                "Do not inspect evaluation files, prior planner results, or other repositories. "
                "Record which source files you read. Return a plan with its source citations.\n"
            )
            if mode == "plain":
                prompt += "Use plain file listing, search and reading. Do not use graph indexes or graph tools.\n"
            else:
                prompt += (
                    f"Use the optional graph with: {sys.executable} {SEF} COMMAND --repo {root}. "
                    "Read-only commands are overview, explain REFERENCE, relationships REFERENCE, consumers REFERENCE, "
                    "impact REFERENCE, gaps, and context REFERENCE --task TASK "
                    f"--budget-bytes {args.budget_bytes}. You may also list, search and read source files. "
                    "Count context source excerpts among the files read. Do not rebuild the index.\n"
                )
            (folder / "prompt.txt").write_text(prompt)
            argv = ["codex", "exec", "--ephemeral", "--ignore-user-config", "-C", str(folder),
                    "--skip-git-repo-check", "-s", "read-only", "-m", "gpt-6-astra", "--json", "-"]
            started = time.monotonic()
            proc = subprocess.run(argv, input=prompt, capture_output=True, text=True)
            (folder / "events.jsonl").write_text(proc.stdout)
            (folder / "stderr.txt").write_text(proc.stderr)
            events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
            usage = [e for e in events if "usage" in e]
            answers = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
                       and e.get("item", {}).get("type") == "agent_message"]
            result["runs"].append({"task": task["id"], "mode": mode, "argv": argv, "exit": proc.returncode,
                                   "seconds": time.monotonic() - started, "usage": usage,
                                   "answer_present": bool(answers), "events_sha256": hashlib.sha256(proc.stdout.encode()).hexdigest(),
                                   "stderr": proc.stderr})
            if proc.returncode or not answers:
                result["status"] = "BLOCKED"
                result["reason"] = "Fresh planner did not produce a task answer. Remaining task/mode executions are unrun."
                (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps(result, indent=2))
                return 1
    result["status"] = "AWAITING_CRITERIA_AND_READ_RECEIPT_REVIEW"
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--budget-bytes", type=int, required=True)
    raise SystemExit(run(parser.parse_args()))
