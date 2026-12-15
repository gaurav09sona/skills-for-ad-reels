from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("score_blueprint", ROOT / "scripts" / "score_blueprint.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ScoreBlueprintTests(unittest.TestCase):
    def setUp(self) -> None:
        self.example = json.loads((ROOT / "examples" / "example_blueprint.json").read_text(encoding="utf-8"))

    def test_score_range_and_disclaimer(self) -> None:
        result = MODULE.calculate_score(self.example)
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)
        self.assertEqual(result["disclaimer"], "Il punteggio non garantisce viralità.")

    def test_penalty_reduces_score(self) -> None:
        base = MODULE.calculate_score(self.example)["score"]
        modified = json.loads(json.dumps(self.example))
        modified["penalties"]["promise_mismatch"] = True
        penalized = MODULE.calculate_score(modified)["score"]
        self.assertEqual(round(base - penalized, 1), 20.0)

    def test_block_overrides_publishability(self) -> None:
        modified = json.loads(json.dumps(self.example))
        modified["penalties"]["blocked"] = True
        result = MODULE.calculate_score(modified)
        self.assertFalse(result["publishable_by_score"])
        self.assertEqual(result["band"], "blocked")

    def test_missing_input_raises(self) -> None:
        modified = json.loads(json.dumps(self.example))
        del modified["score_inputs"]["hook_clarity"]
        with self.assertRaises(ValueError):
            MODULE.calculate_score(modified)


if __name__ == "__main__":
    unittest.main()
