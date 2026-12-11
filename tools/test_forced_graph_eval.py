"""Deterministic unit test for the forced-consumption A11 graph packet evaluator."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.eval_forced_graph import evaluate_packets


class ForcedGraphEvalTests(unittest.TestCase):
    def test_forced_consumption_recalls_impact_targets_and_excludes_unrelated_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "AGENTS.md").write_text("Follow declared contracts.\n", encoding="utf-8")
            (root / "state.md").write_text("## Next action\nEvaluate graph packets.\n", encoding="utf-8")
            (root / "foundation.toml").write_text(
                'version = 1\n[roles]\nstate = "state.md"\nauthority = ["AGENTS.md"]\n',
                encoding="utf-8",
            )
            (root / "src").mkdir()
            (root / "src/models.py").write_text("class Contract:\n    pass\n", encoding="utf-8")
            (root / "src/registry.py").write_text(
                "from src.models import Contract\ndef load():\n    return Contract()\n",
                encoding="utf-8",
            )
            (root / "src/plugin.py").write_text("class WebPlugin:\n    pass\n", encoding="utf-8")
            (root / "src/plugin_reg.py").write_text(
                "from src.plugin import WebPlugin\ndef reg():\n    return WebPlugin()\n",
                encoding="utf-8",
            )
            for idx in range(12):
                (root / f"src/noise_{idx}.py").write_text(f"def helper_{idx}():\n    return {idx}\n", encoding="utf-8")

            criteria_path = root / "criteria.json"
            criteria_path.write_text(
                json.dumps(
                    {
                        "tasks": [
                            {"id": "schema", "prompt": "Add optional owners to Contract."},
                            {"id": "contrast", "prompt": "Clarify WebPlugin docstring."},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            targets = {
                "schema": {
                    "target": "src/models.py",
                    "gold_files": ["src/models.py", "src/registry.py"],
                    "excluded_files": ["src/plugin.py", "src/plugin_reg.py"],
                },
                "contrast": {
                    "target": "src/plugin.py",
                    "gold_files": ["src/plugin.py", "src/plugin_reg.py"],
                    "excluded_files": ["src/models.py", "src/registry.py"],
                },
            }
            report = evaluate_packets(
                root,
                criteria_path=criteria_path,
                ep05_audit_path=None,
                budget_bytes=20000,
                task_targets=targets,
            )
            self.assertTrue(report["packet_gate_pass"])
            by_task = {r["task"]: r for r in report["tasks"]}
            self.assertEqual(by_task["schema"]["gold_recall"], 1.0)
            self.assertTrue(by_task["schema"]["contrast_clean"])
            self.assertLess(by_task["schema"]["unique_files_read"], 6)
            self.assertEqual(by_task["contrast"]["gold_recall"], 1.0)
            self.assertTrue(by_task["contrast"]["contrast_clean"])


if __name__ == "__main__":
    unittest.main()
