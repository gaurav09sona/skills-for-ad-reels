"""Detect drift between canonical polish profiles and documentation tables.

The canonical definition lives in scripts/profiles.py. Every markdown table
or docstring that repeats tier values must agree with it.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from profiles import DEFAULT_POLISH, POLISH_PROFILES  # noqa: E402

TIER_DOCS = [
    REPO / "README.md",
    REPO / "scripts" / "README.md",
]


def tier_rows(text: str) -> dict[str, int]:
    """Extract `tier` -> frames from markdown table rows like `| `quick` | ... | 90 |`."""
    rows: dict[str, int] = {}
    for line in text.splitlines():
        m = re.match(r"\|\s*`(quick|standard|polished|wow)`[^|]*\|", line)
        if not m:
            continue
        numbers = re.findall(r"\b(\d+)\b", line)
        if numbers:
            rows[m.group(1)] = int(numbers[0])
    return rows


class TestCanonicalProfiles(unittest.TestCase):
    def test_canonical_values(self):
        self.assertEqual(POLISH_PROFILES["quick"]["frames"], 90)
        self.assertEqual(POLISH_PROFILES["standard"]["frames"], 180)
        self.assertEqual(POLISH_PROFILES["polished"]["frames"], 240)
        self.assertEqual(POLISH_PROFILES["wow"]["frames"], 360)
        self.assertEqual(DEFAULT_POLISH, "polished")

    def test_markdown_tables_match(self):
        for doc in TIER_DOCS:
            text = doc.read_text(encoding="utf-8")
            rows = tier_rows(text)
            for tier, prof in POLISH_PROFILES.items():
                self.assertIn(tier, rows, f"{doc.name}: missing table row for `{tier}`")
                self.assertEqual(
                    rows[tier], prof["frames"],
                    f"{doc.name}: `{tier}` row says {rows[tier]} frames, canonical is {prof['frames']}",
                )

    def test_start_py_docstring_matches(self):
        text = (REPO / "scripts" / "start.py").read_text(encoding="utf-8")
        for tier, prof in POLISH_PROFILES.items():
            pattern = rf"{tier}\s+->\s+{prof['frames']}\s+frames"
            self.assertRegex(text, pattern, f"start.py docstring drifted for '{tier}'")
        self.assertIn("default", re.search(r"polished\s+->.*", text).group(0),
                      "start.py docstring must mark 'polished' as the default")

    def test_no_stale_tier_names(self):
        """The retired simple/premium/high-end frame-range framing must not reappear
        as tier options in the primary docs."""
        for doc in TIER_DOCS + [REPO / "SKILL.md"]:
            text = doc.read_text(encoding="utf-8")
            self.assertNotRegex(
                text, r"simple\s*\(90-180|premium\s*\(200-300|high-end\s*\(300-450",
                f"{doc.name}: stale tier framing found",
            )

    def test_start_py_uses_canonical_module(self):
        text = (REPO / "scripts" / "start.py").read_text(encoding="utf-8")
        self.assertIn("from profiles import", text)
        self.assertNotRegex(
            text, r"POLISH_TIERS\s*=\s*\{\s*[\"']quick[\"']\s*:\s*\d+",
            "start.py must not hardcode tier values",
        )


if __name__ == "__main__":
    unittest.main()
