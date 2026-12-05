#!/bin/bash
# UserPromptSubmit hook: when the prompt touches movement notation, tell Claude to load the laban-notation-languages skill.
# Reads the hook JSON on stdin, matches keywords case-insensitively, prints additionalContext JSON on a match, nothing otherwise.
PROMPT=$(python3 -c 'import sys,json
try:
    d=json.load(sys.stdin); print(d.get("prompt",""))
except Exception:
    print("")' 2>/dev/null)
if printf '%s' "$PROMPT" | grep -qiE 'laban|labanotation|labanxml|movementxml|kinetography|movement notation|motion notation|notation (language|comparison|check)|effort[ /-]?shape|bartenieff|cpcs:|layered[ -]motion[ -]spec|preservation/loss|quaternion key ?pose|render prompt.*(notation|xml)'; then
  python3 -c 'import json; print(json.dumps({"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":"This prompt touches movement notation (Laban / Labanotation / LabanXML / MovementXML / layered motion spec). Before answering, load the skill laban-notation-languages (Skill tool, skill=laban-notation-languages) and follow its laws: keep the four languages distinct, claim conformance only with a proof on disk, carry unsupported constraints as labelled cpcs: extensions, never inherit an old unsupported judgment, never render."}}))'
fi
exit 0
