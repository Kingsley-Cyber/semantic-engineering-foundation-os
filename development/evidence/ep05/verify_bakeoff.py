"""Check the recorded comparison against captured real source bytes."""
import hashlib
import json
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    capture = json.loads((here / "source.json").read_text())
    root = Path(capture["destination"])
    for name, digest in capture["files"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
    receipt = json.loads((here / "bakeoff.json").read_text())
    assert receipt["source_receipt_sha256"] == hashlib.sha256((here / "source.json").read_bytes()).hexdigest()
    assert all(row["exit"] == 0 for row in receipt.values() if isinstance(row, dict) and "exit" in row)
    actual = {name for name in capture["files"] if name.endswith(".py")
              and "from urcp.contracts.models import" in (root / name).read_text()}
    graft = {row["source"] for row in receipt["graft-schema-raw"]}
    crg = {str(Path(row["file"]).relative_to(root.resolve()))
           for row in json.loads(receipt["crg-schema"]["stdout"])["results"]}
    contrast = {str(Path(row["file"]).relative_to(root.resolve()))
                for row in json.loads(receipt["crg-unrelated"]["stdout"])["results"]}
    assert actual and actual == graft == crg, (actual, graft, crg)
    assert actual.isdisjoint(contrast), (actual, contrast)
    print(f"PASS: {len(capture['files'])} source hashes; {len(actual)} schema importers agree; unrelated contrast excludes them")


if __name__ == "__main__":
    main()
