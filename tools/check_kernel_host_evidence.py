"""Check archived real-host observations; this does not launch or simulate a host."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "development/evidence/ep02"


def read_rows(name):
    return [json.loads(s) for s in (ROOT / name).read_text().splitlines()]


def main():
    events = read_rows("codex-events.jsonl")
    first = next(e for e in events if e["event"] == "SessionStart")
    action = first["output"]["hookSpecificOutput"]["additionalContext"].split("Next action (development/SESSION_STATE.md):\n", 1)[1].splitlines()[0]
    fresh = (ROOT / "codex-fresh-answer.txt").read_text()
    assert action in fresh and "development/SESSION_STATE.md" in fresh
    blocked = [e for e in events if e["output"].get("decision") == "block"]
    assert len(blocked) == 1, blocked
    same = [e for e in events if e["session_id"] == blocked[0]["session_id"] and e["event"] == "Stop"]
    assert same[-1]["stop_hook_active"] is True and same[-1]["output"] == {}
    assert "SEF trivial:" in (ROOT / "codex-stop-answer.txt").read_text()
    compact = next(e for e in events if e["source"] == "compact")
    message = compact["output"]["hookSpecificOutput"]["additionalContext"]
    assert "Re-anchor" in message
    action = message.split("Next action (development/SESSION_STATE.md):\n", 1)[1].splitlines()[0]
    transcript = read_rows("codex-compaction-messages.jsonl")
    compact_index = next(i for i,r in enumerate(transcript) if r["type"] == "compacted")
    answers = [r["payload"] for r in transcript[compact_index+1:] if r.get("payload",{}).get("role") == "assistant"]
    assert any(action in str(a["content"]) and "development/SESSION_STATE.md" in str(a["content"]) for a in answers)
    prompts = [r["payload"] for r in transcript if r.get("payload",{}).get("role") == "user"]
    assert not any(action in str(p["content"]) for p in prompts)
    starts = [e for e in events if e["event"] == "SessionStart" and e["source"] == "startup"]
    last = starts[-1]
    assert last["session_id"] != compact["session_id"]
    assert not any(e["event"] == "PreCompact" and e["session_id"] == last["session_id"] for e in events)
    assert action in (ROOT / "codex-checkpoint-fresh-answer.txt").read_text()
    for filename in ("claude-fresh.json", "claude-fresh-retry.json"):
        result = json.loads((ROOT / filename).read_text())
        assert result["is_error"] is True and "Not logged in" in result["result"]
    claude_events = read_rows("claude-events.jsonl")
    assert any(e["event"] == "SessionStart" for e in claude_events)
    print("PASS: archived Codex fresh, Stop-once, compaction and checkpoint recovery observations.")
    print("OPEN: Claude model acceptance requires isolated login; both observed attempts failed authentication.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
