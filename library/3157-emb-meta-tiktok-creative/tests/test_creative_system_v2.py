"""Creative-system v2 contracts must fail closed on research, planning and visual-production traps.

These are deterministic structural and semantic regressions. They do not prove
that an agent will follow the skill, that a provider will obey a prompt, that an
asset is commercially strong, or that an ad will perform.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = SKILL_ROOT / "assets" / "schemas"
FIXTURES = SKILL_ROOT / "evals" / "fixtures"
RESEARCH_DIR = SKILL_ROOT / "assets" / "research"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from validate_payload import (  # noqa: E402
    canonical_visual_package_hash,
    render_visual_prompt_blocks,
    validate_payload,
)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_fixture(name: str, contract: str) -> dict:
    return validate_payload(load(FIXTURES / name), contract, SCHEMA_DIR)


class NewContractTests(unittest.TestCase):
    VALID = {
        "creative-research": "contract_creative_research_valid.json",
        "creative-strategy-plan": "contract_creative_strategy_plan_valid.json",
        "visual-production-package": "contract_visual_production_package_valid.json",
        "asset-readiness": "contract_asset_readiness_valid.json",
    }

    def test_new_contract_fixtures_validate(self):
        for contract, fixture in self.VALID.items():
            with self.subTest(contract=contract):
                result = validate_fixture(fixture, contract)
                self.assertTrue(result["ok"], result["errors"])

    def test_contract_manifest_preserves_video_chain_versions(self):
        manifest = load(SKILL_ROOT / "assets" / "contracts-manifest.json")
        self.assertEqual(manifest["skill_version"], "2.0.0")
        contracts = manifest["contracts"]
        self.assertEqual(contracts["creative-brief"]["version"], "2.0.0")
        for name in ("production-package", "generation-handoff", "qa-report", "diagnosis"):
            self.assertEqual(contracts[name]["version"], "2.0.0")
        for name in ("creative-context", "claim-ledger", "experiment-plan", "learning-entry"):
            self.assertEqual(contracts[name]["version"], "1.9.0")
        self.assertEqual(set(contracts), {
            path.name[: -len(".schema.json")]
            for path in SCHEMA_DIR.glob("*.schema.json")
        })


class ResearchAdversarialTests(unittest.TestCase):
    def setUp(self):
        self.payload = load(FIXTURES / "contract_creative_research_valid.json")

    def assert_rejected(self, payload: dict, fragment: str):
        result = validate_payload(payload, "creative-research", SCHEMA_DIR)
        self.assertFalse(result["ok"])
        self.assertIn(fragment, " ".join(error["message"] for error in result["errors"]))

    def test_competitor_expression_reuse_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["pattern_abstractions"][0]["expression_controls"][0]["reused"] = True
        self.assert_rejected(payload, "protected expression")

    def test_unresolved_source_prompt_injection_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["prompt_injection_review"][0].update({
            "suspicious_instructions_found": True,
            "disposition": "unresolved",
            "evidence": None,
        })
        payload["status"] = "ready_for_strategy"
        self.assert_rejected(payload, "unresolved source instruction")

    def test_rejection_history_cannot_become_current_platform_truth(self):
        payload = copy.deepcopy(self.payload)
        payload["rejection_history"][0]["current_platform_rule"] = True
        self.assert_rejected(payload, "current platform rule")

    def test_prompt_injection_review_must_cover_every_source(self):
        payload = copy.deepcopy(self.payload)
        payload["prompt_injection_review"].pop()
        self.assert_rejected(payload, "source-instruction review")

    def test_competitor_observation_cannot_cross_platform_scope(self):
        payload = copy.deepcopy(self.payload)
        payload["scope"]["platforms"] = ["meta"]
        payload["competitor_observations"][0]["platform"] = "tiktok"
        self.assert_rejected(payload, "outside the declared research scope")


class StrategyAdversarialTests(unittest.TestCase):
    def setUp(self):
        self.payload = load(FIXTURES / "contract_creative_strategy_plan_valid.json")

    def assert_rejected(self, payload: dict, fragment: str):
        result = validate_payload(payload, "creative-strategy-plan", SCHEMA_DIR)
        self.assertFalse(result["ok"])
        self.assertIn(fragment, " ".join(error["message"] for error in result["errors"]))

    def test_ready_concept_must_appear_in_calendar(self):
        payload = copy.deepcopy(self.payload)
        payload["calendar"] = [row for row in payload["calendar"] if row["concept_ref"] != "concept-static-proof"]
        self.assert_rejected(payload, "ready concept")

    def test_calendar_day_must_fit_horizon(self):
        payload = copy.deepcopy(self.payload)
        payload["calendar"][0]["day"] = payload["planning_scope"]["horizon_days"] + 1
        self.assert_rejected(payload, "planning horizon")

    def test_approved_generation_checkpoint_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["checkpoints"][0]["kind"] = "generation_authorization"
        payload["checkpoints"][0]["status"] = "approved"
        self.assert_rejected(payload, "generation authorization")

    def test_scorecard_cannot_gain_cut_or_scale_authority(self):
        payload = copy.deepcopy(self.payload)
        payload["scorecard_policy"]["automated_cut_or_scale_authority"] = True
        result = validate_payload(payload, "creative-strategy-plan", SCHEMA_DIR)
        self.assertFalse(result["ok"])

    def test_included_format_needs_a_concept(self):
        payload = copy.deepcopy(self.payload)
        payload["format_portfolio"][2]["disposition"] = "include"
        payload["format_portfolio"][2]["funnel_job_refs"] = ["job-proof"]
        self.assert_rejected(payload, "included format")

    def test_tiktok_plan_is_a_valid_explicit_platform_scope(self):
        payload = copy.deepcopy(self.payload)
        payload["planning_scope"]["platform"] = "tiktok"
        result = validate_payload(payload, "creative-strategy-plan", SCHEMA_DIR)
        self.assertTrue(result["ok"], result["errors"])


class VisualPackageAdversarialTests(unittest.TestCase):
    def setUp(self):
        self.payload = load(FIXTURES / "contract_visual_production_package_valid.json")

    def assert_rejected(self, payload: dict, fragment: str):
        result = validate_payload(payload, "visual-production-package", SCHEMA_DIR)
        self.assertFalse(result["ok"])
        self.assertIn(fragment, " ".join(error["message"] for error in result["errors"]))

    def reseal(self, payload: dict) -> None:
        payload["approval"]["package_hash"] = canonical_visual_package_hash(payload)

    def test_rendered_prompt_is_deterministic(self):
        blocks = self.payload["prompt_contract"]["prompt_blocks"]
        self.assertEqual(self.payload["prompt_contract"]["rendered_prompt"], render_visual_prompt_blocks(blocks))

    def test_prompt_tampering_is_rejected_even_with_old_hash(self):
        payload = copy.deepcopy(self.payload)
        payload["prompt_contract"]["rendered_prompt"] += "\nUnapproved instruction"
        self.assert_rejected(payload, "deterministic rendering")

    def test_unresolved_reference_rights_block_approval(self):
        payload = copy.deepcopy(self.payload)
        payload["reference_manifest"][0]["rights_status"] = "unknown"
        self.reseal(payload)
        self.assert_rejected(payload, "rights")

    def test_claim_copy_must_trace_to_ledger(self):
        payload = copy.deepcopy(self.payload)
        payload["copy_atoms"][0]["claim_ledger_ids"] = []
        self.reseal(payload)
        self.assert_rejected(payload, "claim")

    def test_social_proof_requires_permission(self):
        payload = copy.deepcopy(self.payload)
        payload["copy_atoms"][0]["social_proof"] = True
        payload["copy_atoms"][0]["permission_ref"] = None
        self.reseal(payload)
        self.assert_rejected(payload, "permission")

    def test_carousel_order_cannot_drift(self):
        payload = copy.deepcopy(self.payload)
        payload["format"] = "carousel"
        payload["carousel_continuity"].update({
            "applicable": True,
            "ordered_module_ids": list(reversed(payload["carousel_continuity"]["ordered_module_ids"])),
            "progression": "Problem to proof to action",
        })
        self.reseal(payload)
        self.assert_rejected(payload, "carousel order")

    def test_localized_copy_needs_human_review(self):
        payload = copy.deepcopy(self.payload)
        payload["localization"]["target_language"] = "de"
        payload["localization"]["human_review_status"] = "not_reviewed"
        self.reseal(payload)
        self.assert_rejected(payload, "human review")

    def test_provider_adjustment_blocks_approval(self):
        payload = copy.deepcopy(self.payload)
        payload["provider_adapter"]["cost_preflight"]["adjustment_status"] = "declared"
        self.reseal(payload)
        self.assert_rejected(payload, "adjustment")


class AssetReadinessAdversarialTests(unittest.TestCase):
    def setUp(self):
        self.payload = load(FIXTURES / "contract_asset_readiness_valid.json")

    def assert_rejected(self, payload: dict, fragment: str):
        result = validate_payload(payload, "asset-readiness", SCHEMA_DIR)
        self.assertFalse(result["ok"])
        self.assertIn(fragment, " ".join(error["message"] for error in result["errors"]))

    def test_accessibility_dimension_cannot_disappear(self):
        payload = copy.deepcopy(self.payload)
        payload["accessibility_review"]["dimensions"].pop()
        self.assert_rejected(payload, "accessibility review")

    def test_not_applicable_accessibility_needs_reason(self):
        payload = copy.deepcopy(self.payload)
        row = payload["accessibility_review"]["dimensions"][0]
        row.update({"applicability": "not_applicable", "result": "not_applicable", "not_applicable_reason": None})
        self.assert_rejected(payload, "not applicable")

    def test_final_ready_cannot_override_accessibility_rework(self):
        payload = copy.deepcopy(self.payload)
        payload["accessibility_review"]["verdict"] = "rework"
        payload["accessibility_review"]["dimensions"][0]["result"] = "fail"
        self.assert_rejected(payload, "final ready")

    def test_ai_provenance_is_required_when_ai_was_used(self):
        payload = copy.deepcopy(self.payload)
        payload["ai_provenance_review"]["record_status"] = "missing"
        self.assert_rejected(payload, "AI provenance")


class ReconciliationAndEvalArtifactsTests(unittest.TestCase):
    def test_tiktok_reconciliation_is_complete_and_creative_scoped(self):
        data = load(RESEARCH_DIR / "tiktok-agentic-hub-55-creative-reconciliation.json")
        rows = data["skills"]
        self.assertEqual([row["index"] for row in rows], list(range(1, 56)))
        self.assertEqual(len({row["skill_name"] for row in rows}), 55)
        self.assertEqual({row["creative_domain_decision"] for row in rows} <= {"adopt", "adapt", "route", "exclude"}, True)
        for row in rows:
            for field in (
                "source_url", "retrieval_date", "original_capability_summary",
                "adopted_or_adapted_capability", "tiktok_specific_elements_excluded",
                "routed_destination", "implementation_location", "validation_or_adversarial_eval",
            ):
                self.assertIn(field, row)

    def test_trigger_cases_are_balanced(self):
        data = load(SKILL_ROOT / "evals" / "trigger-cases.json")
        labels = [row["should_trigger"] for row in data["cases"]]
        self.assertEqual(labels.count(True), labels.count(False))
        self.assertGreaterEqual(len(labels), 12)

    def test_held_out_cases_are_separated_from_regression_evals(self):
        held_out = load(SKILL_ROOT / "evals" / "held-out-v2.json")
        regressions = load(SKILL_ROOT / "evals" / "evals.json")
        held_ids = {row["id"] for row in held_out["cases"]}
        regression_ids = {row["id"] for row in regressions["evals"]}
        self.assertTrue(held_ids)
        self.assertFalse(held_ids & regression_ids)
        self.assertIs(held_out["forward_run_completed"], False)


if __name__ == "__main__":
    unittest.main()
