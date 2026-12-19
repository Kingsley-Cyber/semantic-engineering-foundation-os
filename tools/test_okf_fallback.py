"""PyYAML-free OKF frontmatter parsing for this repo's wrapped canon cards."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from _okf import parse_yaml_subset, split_frontmatter  # noqa: E402


WRAPPED = """
type: Concept
title: ExecPlans and compaction recovery
description: 'Explicit proposal: recover authority, inspect actual repository state,
  recover active work, check evidence freshness and continue the next authorized action.[^S1]'
tags:
- sef
- knowledge
status: stable
sources:
- id: S1
  title: Harness engineering proposal
  url: ../../sources/example.md
""".strip()


class OkfFallbackParser(unittest.TestCase):
    def test_wrapped_quoted_description_keeps_later_fields(self):
        data = parse_yaml_subset(WRAPPED)
        self.assertEqual(data["status"], "stable")
        self.assertEqual(data["sources"][0]["id"], "S1")
        self.assertIn("recover active work", data["description"])
        self.assertFalse(data["description"].startswith("'"))

    def test_repo_canon_cards_keep_status_and_sources(self):
        cards = sorted((ROOT / "knowledge/_canon").glob("*.md"))
        self.assertEqual(len(cards), 7)
        for card in cards:
            meta, _, err = split_frontmatter(card.read_text(encoding="utf-8"))
            self.assertIsNone(err, card.name)
            parsed = parse_yaml_subset(card.read_text(encoding="utf-8").split("---", 2)[1])
            self.assertEqual(parsed.get("status"), "stable", card.name)
            self.assertTrue(parsed.get("sources"), card.name)
            self.assertEqual(parsed.get("status"), meta.get("status"), card.name)

    def test_unparsed_content_fails_loudly(self):
        with self.assertRaises(Exception):
            parse_yaml_subset("title: ok\n??? leftover\n")


if __name__ == "__main__":
    unittest.main()
