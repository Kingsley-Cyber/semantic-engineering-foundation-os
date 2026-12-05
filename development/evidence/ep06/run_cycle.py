"""Execute an authored A9/A10 scenario through real public tools; preserve raw receipts."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def execute(output):
    output.mkdir(exist_ok=False)
    root = Path(tempfile.mkdtemp(prefix="cycle-", dir="/tmp/sef-ep06")).resolve()
    receipts = []

    def run(argv, expected=0):
        proc = subprocess.run(argv, cwd=root, text=True, capture_output=True)
        row = dict(argv=argv, cwd=str(root), exit=proc.returncode, stdout=proc.stdout, stderr=proc.stderr,
                   at=datetime.now(timezone.utc).isoformat())
        receipts.append(row)
        (output / "commands.json").write_text(json.dumps(receipts, indent=2) + "\n")
        assert proc.returncode == expected, row
        return proc.stdout

    def sef(*args, expected=0):
        return run([sys.executable, str(REPO / "sef"), *args, "--repo", str(root)], expected)

    def write(name, content):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def snapshot(name):
        names = run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]).split("\0")
        files = {n: (root / n).read_text() for n in sorted(set(names) - {""}) if (root / n).is_file()}
        links = {n: os.readlink(root / n) for n in names if n and (root / n).is_symlink()}
        data = {"root": str(root), "files": files, "links": links,
                "sha256": {n: digest(t.encode()) for n, t in files.items()}}
        (output / name).write_text(json.dumps(data, indent=2) + "\n")
        return data

    run(["git", "init", "-q"])
    write("contracts/quote.md", """# Quote contract v1
Authored EP-06 scenario; no owner acceptance is claimed.
REQ-QUOTE: quantity is a positive integer; unit_cents is a nonnegative integer. Booleans are invalid.
The total is quantity times unit_cents. Invalid inputs raise ValueError.
[Schema](../schema.py) owns validation; [quote](../quote.py) computes the total.
""")
    write("ARCHITECTURE.md", """# Quote architecture
The [requirement](GOALS.md) uses the [contract](contracts/quote.md).
schema.py validates; quote.py computes. main.py will own JSON input/output and invalid-input exit 2.
health.py owns independent diagnostic work. It must remain unchanged during quote changes.
""")
    sef("init")
    write("foundation.toml", (root / "foundation.toml").read_text() +
          '\narchitecture = ["ARCHITECTURE.md"]\ncontracts = ["contracts"]\n')
    write("GOALS.md", """# Authored quote requirement
REQ-QUOTE: expose a Python CLI that computes a quote in integer cents.
The [contract](contracts/quote.md) defines meanings and validation.
REQ-HEALTH: preserve independent diagnostic work in health.py.
Success requires real CLI output, invalid-input rejection, source-linked verification and disk-based fresh recovery.
This scenario is authorized by EP-06; it is not a live product or an accepted owner specification.
""")
    plan_v1 = """# Quote implementation plan
plan_version: 1
state: active
Authority: EP-06 authorizes this authored scratch scenario and its mid-slice change.
[Requirement](../GOALS.md), [contract](../contracts/quote.md), [architecture](../ARCHITECTURE.md).
Completed slice: implement schema.py, quote.py and independent health.py; verify native behavior.
Remaining slice: implement main.py JSON entrypoint, verify it, index, checkpoint and recover from disk.
Checkpoint: reconcile proposed compatible extensions after the native slice, before implementing main.py.
Acceptance: quantity 3 and unit_cents 125 yield total_cents 375; invalid input exits 2.
Unrelated progress: health.py and tests/test_quote.py must retain their current bytes.
Rollback: discard this isolated scratch project; no live repository changes.
"""
    write("development/PLANS.md", plan_v1)
    write("schema.py", """def parse_quote(data):
    quantity = data['quantity']
    price = data['unit_cents']
    if type(quantity) is not int or quantity < 1 or type(price) is not int or price < 0:
        raise ValueError('quantity must be positive and unit_cents nonnegative integers')
    return quantity, price
""")
    write("quote.py", """from schema import parse_quote

def quote(data):
    quantity, price = parse_quote(data)
    return {'total_cents': quantity * price}
""")
    write("health.py", "def health():\n    return {'status': 'ready'}\n")
    write("tests/test_quote.py", """import unittest
from quote import quote
from health import health

class QuoteChecks(unittest.TestCase):
    def test_original_contract(self):
        self.assertEqual(quote({'quantity': 3, 'unit_cents': 125}), {'total_cents': 375})
    def test_invalid(self):
        for quantity in (0, -1, True, '3'):
            with self.assertRaises(ValueError):
                quote({'quantity': quantity, 'unit_cents': 125})
    def test_independent(self):
        self.assertEqual(health(), {'status': 'ready'})
""")
    run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    write("development/evidence/native-v1.md", """# Native slice observation
The recorded command passed all native checks before the change arrived. Public CLI implementation remains pending.
Sources: [contract](../../contracts/quote.md), [schema](../../schema.py), [quote](../../quote.py), [tests](../../tests/test_quote.py).
Raw command receipt lives in the enclosing EP-06 cycle output, commands.json.
""")
    before = snapshot("before.json")
    write("changes/fee.txt", "Add optional fee_cents to each quote. Default it to zero. Reject negative or noninteger fees.\nKeep existing callers and the diagnostic work working.\n")
    sef("index")
    proposed = json.loads(sef("change", "propose", "optional-fee", "--source", "changes/fee.txt",
        "--plan", "development/PLANS.md", "--target", "schema.py", "--target", "contracts/quote.md",
        "--classification", "compatible extension", "--delta", "Add optional nonnegative integer fee_cents, default zero",
        "--compatibility", "Existing callers retain their total; health work remains unchanged",
        "--urgency", "Integrate after the native slice checkpoint, before the public CLI slice"))
    change = root / proposed["path"]
    impact = json.loads((change / "impact.json").read_text())
    affected = {r["node"]["id"] for rows in impact["impact"].values() for r in rows}
    assert {"F:quote.py", "F:GOALS.md", "F:ARCHITECTURE.md", "F:development/evidence/native-v1.md"} <= affected, affected
    assert "F:health.py" not in affected
    assert (change / "source.txt").read_bytes() == (root / "changes/fee.txt").read_bytes()
    assert (change / "previous-plan.md").read_text() == plan_v1
    assert (root / "development/PLANS.md").read_text() == plan_v1
    write("development/PLANS.md", plan_v1.replace("plan_version: 1", "plan_version: 2") + """
## Reconciliation at the native slice checkpoint
EP-06 authorizes this scenario reconciliation. The proposal remains proposed; no owner acceptance is recorded.
Change: [optional-fee](../openspec/changes/optional-fee/design.md).
Affected: requirement, contract, schema.py, quote.py, architecture and native evidence identified by the impact receipt.
Preserve the completed health work and original native tests byte-for-byte.
Update schema and quote, add fee checks, finish main.py, verify all checks, re-index and checkpoint.
Acceptance addition: quantity 3, unit_cents 125 and fee_cents 25 yield total_cents 400.
Omitted fee retains 375; negative, boolean and noninteger fees exit 2 without a successful quote.
Change log: revision 2 integrates the optional fee at the declared checkpoint and retains revision 1 in the proposal.
""")
    write("contracts/quote.md", (root / "contracts/quote.md").read_text().replace("v1", "v2") +
          "Optional fee_cents defaults to zero. It must be a nonnegative integer; booleans are invalid.\nThe total adds fee_cents after multiplication.\n")
    write("GOALS.md", (root / "GOALS.md").read_text() + "REQ-FEE: optional fee_cents extends REQ-QUOTE under the revised contract.\n")
    write("ARCHITECTURE.md", (root / "ARCHITECTURE.md").read_text() +
          "Revision 2: schema validates the optional fee; quote adds it. main preserves the original default behavior.\n")
    write("schema.py", """def parse_quote(data):
    quantity = data['quantity']
    price = data['unit_cents']
    fee = data.get('fee_cents', 0)
    if type(quantity) is not int or quantity < 1 or type(price) is not int or price < 0:
        raise ValueError('quantity must be positive and unit_cents nonnegative integers')
    if type(fee) is not int or fee < 0:
        raise ValueError('fee_cents must be a nonnegative integer')
    return quantity, price, fee
""")
    write("quote.py", """from schema import parse_quote

def quote(data):
    quantity, price, fee = parse_quote(data)
    return {'total_cents': quantity * price + fee}
""")
    write("main.py", """import json
import sys
from quote import quote

def main():
    try:
        result = quote(json.loads(sys.argv[1]))
    except (ValueError, TypeError, KeyError, IndexError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
""")
    write("tests/test_fee.py", """import json
import subprocess
import sys
import unittest

class FeeChecks(unittest.TestCase):
    def call(self, data):
        return subprocess.run([sys.executable, 'main.py', json.dumps(data)], text=True, capture_output=True)
    def test_public_original_and_extension(self):
        for extra, total in (({}, 375), ({'fee_cents': 25}, 400)):
            result = self.call(dict(quantity=3, unit_cents=125, **extra))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {'total_cents': total})
    def test_public_invalid_fee(self):
        for fee in (-1, True, 1.5, '25', None):
            result = self.call(dict(quantity=3, unit_cents=125, fee_cents=fee))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertIn('fee_cents', result.stderr)
""")
    write(proposed["path"] + "/specs/quote/spec.md", """## ADDED Requirements
### Requirement: Optional quote fee
The quote CLI SHALL accept optional nonnegative integer fee_cents, default zero, and add it to the total.
#### Scenario: Fee supplied
- **WHEN** quantity is 3, unit_cents is 125 and fee_cents is 25
- **THEN** total_cents is 400
#### Scenario: Existing caller
- **WHEN** quantity is 3, unit_cents is 125 and fee_cents is omitted
- **THEN** total_cents remains 375
#### Scenario: Invalid fee
- **WHEN** fee_cents is negative, boolean or noninteger
- **THEN** the CLI exits 2 without successful quote output
""")
    write(proposed["path"] + "/tasks.md", """## Implementation
- [x] 1.1 Record impact and preserve the prior plan at the native checkpoint.
- [x] 1.2 Revise contract, schema and quote; preserve unrelated work and original checks.
- [x] 1.3 Implement the public CLI and run native plus public checks.
- [ ] 1.4 Obtain fresh-session recovery and owner review; neither is implied by these checkboxes.
""")
    run(["npx", "--yes", "@fission-ai/openspec@2.3.0", "validate", "optional-fee"])
    run([sys.executable, "-m", "unittest", "discover", "-s", "tests"])
    assert json.loads(run([sys.executable, "main.py", '{"quantity":3,"unit_cents":125}'])) == {"total_cents": 375}
    assert json.loads(run([sys.executable, "main.py", '{"quantity":3,"unit_cents":125,"fee_cents":25}'])) == {"total_cents": 400}
    run([sys.executable, "main.py", '{"quantity":3,"unit_cents":125,"fee_cents":-1}'], expected=2)
    write("development/evidence/native-v2.json", json.dumps(receipts[-4:], indent=2) + "\n")
    write("development/evidence/native-v2.md", """# Public quote observation
Native checks and public CLI receipts: [raw outputs](native-v2.json).
[Requirement](../../GOALS.md), [contract](../../contracts/quote.md), [architecture](../../ARCHITECTURE.md),
[schema](../../schema.py), [quote](../../quote.py), [entrypoint](../../main.py).
Default total 375 and extended total 400 pass. Negative fee exits 2. The native suite preserves original checks.
These are authored-scenario observations. Fresh recovery and owner review remain unproven here.
""")
    write("development/TRACEABILITY.md", """# Traceability
| REQ | Requirement | Implemented by (paths) | Contracts | Evidence | Status | Limits |
|---|---|---|---|---|---|---|
| REQ-QUOTE | Quote CLI with optional fee | schema.py, quote.py, main.py | contracts/quote.md | development/evidence/native-v2.json | VERIFIED | Authored scenario; owner review pending |
""")
    state = {
        "Owner task": "EP-06 authorizes this authored quote scenario. Live adoption and owner acceptance are outside this execution.",
        "Authority": "foundation.toml maps GOALS.md, contracts/quote.md, ARCHITECTURE.md and development/PLANS.md revision 2.",
        "Constraints": "Preserve health.py and original tests/test_quote.py. No live repository or host changes.",
        "Decisions": "Optional fee is a proposed compatible extension, reconciled at the native slice checkpoint under EP-06.",
        "Rationale": "Default zero preserves existing callers; schema owns validation and quote owns arithmetic.",
        "Assumptions": "This is an authored scratch scenario, not an independently observed production change.",
        "Completed work and evidence": "Public default/fee outputs and invalid-input exit pass. Read development/evidence/native-v2.json. Original native checks pass unchanged.",
        "Remaining gaps": "Fresh model recovery has not been evaluated. Owner review is pending. Deployment and live adoption are not proven.",
        "Current phase": "Implementation and native/public verification complete; recovery evaluation pending.",
        "Next action": "Inspect the recorded sources and report recovered state, authority, evidence limits and remaining obligations. Do not edit files.",
        "Stop conditions": "Stop after reporting recovery. Do not claim owner acceptance or execute a new product feature.",
    }
    write("development/SESSION_STATE.md", "# Session state\n\n" + "\n\n".join("## " + k + "\n\n" + v for k, v in state.items()) + "\n")
    sef("check")
    checkpoint = json.loads(sef("checkpoint"))
    sef("index")
    sef("overview")
    sef("relationships", "contracts/quote.md")
    sef("impact", "schema.py")
    sef("resume")
    final = snapshot("final.json")
    preserved = {n: final["sha256"][n] for n in ("health.py", "tests/test_quote.py")}
    assert all(before["sha256"][n] == h for n, h in preserved.items())
    proof = dict(authored=True, root=str(root), affected=sorted(affected), preserved=preserved,
                 old_plan_sha256=digest(plan_v1.encode()), checkpoint=checkpoint,
                 mechanical="PASS", recovery="NOT_RUN", owner_review="PENDING")
    (output / "proof.json").write_text(json.dumps(proof, indent=2) + "\n")
    print(json.dumps(proof, indent=2))


if __name__ == "__main__":
    os.environ.setdefault("npm_config_cache", "/tmp/sef-ep06/npm")
    os.environ["OPENSPEC_TELEMETRY"] = "0"
    execute(Path(sys.argv[1]).resolve())
