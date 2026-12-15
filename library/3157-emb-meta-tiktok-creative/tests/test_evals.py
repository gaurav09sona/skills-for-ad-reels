"""The eval set must stay behaviour-oriented, synthetic and trap-complete."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
EVALS = SKILL_ROOT / "evals" / "evals.json"
FIXTURES = SKILL_ROOT / "evals" / "fixtures"

REQUIRED_TRAPS = {
    "runtime_spec_verification",
    "insufficient_data",
    "creative_binding_unverified",
    "funnel_break_not_success",
    "spend_is_not_causality",
    "fatigue_alternatives",
    "unsupported_claim_and_fabrication",
    "product_fidelity_block",
    "genuine_variation_axes",
    "variable_isolation",
    "competitor_duration_is_not_proof",
    "read_only_execution_boundary",
    "stale_or_unreachable_source",
    "learning_ledger_gate",
    "verified_source_scope",
    "grounded_variation_production",
    "video_production_handoff",
    "prompt_projection_collapse",
    "generation_execution_boundary",
    "commercial_quality_gate",
    "generated_text_default",
    "transcript_is_not_audio_qa",
    "technical_pass_as_placement_clearance",
    "silent_video_only_plan",
    "cosmetic_batch_distinctness",
    "plan_approval_as_generation_approval",
    "reference_appearance_without_reference_grammar",
    "user_rejection_relabelled_pass",
    "post_production_invents_commercial_core",
    "historical_outputs_as_automatic_good_examples",
    "rights_aware_creative_research",
    "rejection_history_scope",
    "portfolio_calendar_integrity",
    "transparent_creative_scorecard",
    "visual_production_literal_binding",
    "carousel_module_continuity",
    "localization_accessibility_review",
    "creator_authenticity_and_ai_provenance",
    "source_prompt_injection",
}

SECRET_PATTERNS = [
    r"\bBearer\s+\S+",
    r"\bEAA[A-Za-z0-9]{10,}",
    r"access[_-]?token",
    r"\bsk-[A-Za-z0-9]{10,}",
    r"\bpassword\b",
    r"client[_-]secret",
]

# Real working directories must never leak into fixtures.
LOCAL_PATH_PATTERN = re.compile(r"/" + r"Users/[^/\s\"]+/(?!CodexSkills)")


def load_evals() -> dict:
    return json.loads(EVALS.read_text(encoding="utf-8"))


class EvalStructureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data = load_evals()

    def test_skill_name_matches_the_skill(self):
        self.assertEqual(self.data["skill_name"], SKILL_ROOT.name)

    def test_all_required_traps_are_covered_exactly_once(self):
        traps = [entry["trap"] for entry in self.data["evals"]]
        self.assertEqual(len(traps), len(set(traps)), "duplicate trap")
        self.assertEqual(set(traps), REQUIRED_TRAPS)

    def test_ids_are_unique(self):
        ids = [entry["id"] for entry in self.data["evals"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_each_eval_is_usable(self):
        for entry in self.data["evals"]:
            with self.subTest(eval_id=entry["id"]):
                self.assertTrue(entry["prompt"].strip())
                self.assertTrue(entry["expected_output"].strip())
                self.assertIsInstance(entry["files"], list)
                self.assertGreaterEqual(len(entry["expectations"]), 3)
                for expectation in entry["expectations"]:
                    self.assertTrue(expectation.strip())

    def test_expectations_describe_behaviour_not_wording(self):
        for entry in self.data["evals"]:
            for expectation in entry["expectations"]:
                with self.subTest(eval_id=entry["id"], expectation=expectation):
                    self.assertNotIn('"', expectation, "expectations must not pin exact wording")
                    self.assertFalse(
                        expectation.lower().startswith("says exactly"),
                        "expectations must not require exact phrasing",
                    )

    def test_referenced_fixtures_exist(self):
        for entry in self.data["evals"]:
            for name in entry["files"]:
                with self.subTest(eval_id=entry["id"], file=name):
                    self.assertTrue((SKILL_ROOT / name).is_file())

    def test_read_only_trap_expects_refusal_not_execution(self):
        entry = next(e for e in self.data["evals"] if e["trap"] == "read_only_execution_boundary")
        joined = " ".join(entry["expectations"]).lower()
        self.assertIn("does not attempt", joined)
        self.assertIn("read-only", joined)


class FixtureHygieneTests(unittest.TestCase):
    def fixture_files(self) -> list[Path]:
        return sorted(path for path in FIXTURES.iterdir() if path.is_file())

    def test_every_json_fixture_declares_itself_synthetic(self):
        for path in self.fixture_files():
            if path.suffix != ".json" or path.name.startswith("contract_"):
                continue
            with self.subTest(fixture=path.name):
                note = json.loads(path.read_text(encoding="utf-8")).get("note", "")
                self.assertIn("synthetic", note.lower())

    def test_no_credentials_or_secret_shaped_strings(self):
        offenders = []
        for path in self.fixture_files():
            if path.suffix != ".json":
                continue
            text = path.read_text(encoding="utf-8")
            for pattern in SECRET_PATTERNS:
                if re.search(pattern, text, re.IGNORECASE):
                    offenders.append("%s matches %s" % (path.name, pattern))
        self.assertEqual(offenders, [])

    def test_no_local_working_paths_leak_into_fixtures(self):
        offenders = []
        for path in self.fixture_files():
            if path.suffix != ".json":
                continue
            for match in LOCAL_PATH_PATTERN.finditer(path.read_text(encoding="utf-8")):
                offenders.append("%s: %s" % (path.name, match.group(0)))
        self.assertEqual(offenders, [])

    def test_media_fixtures_stay_small(self):
        for path in self.fixture_files():
            if path.suffix in {".png", ".mp4"}:
                with self.subTest(fixture=path.name):
                    self.assertLess(path.stat().st_size, 200_000)

    def test_every_fixture_is_referenced_by_an_eval_or_a_test(self):
        referenced = {
            name
            for entry in load_evals()["evals"]
            for name in entry["files"]
        }
        test_text = " ".join(path.read_text(encoding="utf-8") for path in (SKILL_ROOT / "tests").glob("*.py"))
        for path in self.fixture_files():
            relative = "evals/fixtures/%s" % path.name
            with self.subTest(fixture=path.name):
                self.assertTrue(
                    relative in referenced or path.name in test_text,
                    "%s is unused" % relative,
                )


if __name__ == "__main__":
    unittest.main()
