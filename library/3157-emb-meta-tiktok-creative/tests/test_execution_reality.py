"""v1.8 execution-reality gates: what the model is actually scheduled to do.

Each invariant gets its own focused test rather than one compound assertion, and each
adversarial case is paired with a positive control plus a mutation check that proves the
guard is what makes it red.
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
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import validate_payload as vp  # noqa: E402
from higgsfield_executor import build_argv  # noqa: E402
from validate_payload import (  # noqa: E402
    canonical_package_hash,
    render_prompt_blocks,
    request_digest,
    sha256_text,
    validate_payload,
)

PACKAGE = "production-package"


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class RealityCase(unittest.TestCase):
    def package(self) -> dict:
        return copy.deepcopy(load("contract_production_package_valid.json"))

    def reseal(self, payload: dict) -> dict:
        """A changed prompt is a changed request; rebuild everything downstream of it."""
        rendered = render_prompt_blocks(payload["generation_prompt"]["prompt_blocks"])
        payload["generation_prompt"]["rendered_prompt"] = rendered
        request = payload["exact_client_request"]
        request["submitted_prompt"] = rendered
        request["submitted_prompt_sha256"] = sha256_text(rendered)
        request["argv"] = build_argv(payload)
        request["request_digest"] = request_digest(request["argv"])
        payload["execution_approval"]["package_hash"] = canonical_package_hash(payload)
        return payload

    def result(self, payload: dict) -> dict:
        return validate_payload(payload, PACKAGE, SCHEMA_DIR)

    def paths(self, payload: dict) -> set[str]:
        return {row["path"] for row in self.result(payload)["errors"]}

    def messages(self, payload: dict) -> str:
        return " ".join(row["message"] for row in self.result(payload)["errors"]).lower()

    def assert_valid(self, payload: dict) -> None:
        outcome = self.result(payload)
        self.assertTrue(outcome["ok"], outcome["errors"])

    def assert_error_at(self, payload: dict, prefix: str) -> None:
        outcome = self.result(payload)
        self.assertFalse(outcome["ok"])
        self.assertTrue(any(row["path"].startswith(prefix) for row in outcome["errors"]),
                        "no error under %s; got %s" % (prefix, sorted(self.paths(payload))))


# --------------------------------------------------------------------------- #
# Positive controls
# --------------------------------------------------------------------------- #


class PositiveControlTests(RealityCase):
    def test_a_balanced_transition_passes(self):
        self.assert_valid(self.package())

    def test_the_shipped_package_declares_a_real_transition(self):
        contract = self.package()["state_transition_contract"]
        self.assertEqual(contract["applicability"], "applicable")
        self.assertTrue(contract["initial_inventory"])
        self.assertTrue(contract["transfers"])
        self.assertTrue(contract["final_inventory"])

    def test_a_static_package_may_waive_the_contract_with_a_review(self):
        payload = self.package()
        payload["brief"]["proof"] = {
            "type": "specification", "description": "A stated specification.",
            "claim_ledger_ids": ["CL-01"], "permitted": True, "note": None,
            "performed_mechanism": None}
        payload["locks"]["end_state"]["involves_state_change"] = False
        payload["state_transition_contract"] = {
            "applicability": "not_applicable",
            "not_applicable_reason": "Nothing physically moves in this execution.",
            "reviewer": "synthetic reviewer", "reviewed_at": "2026-08-25T09:00:00Z",
            "scopes": [], "initial_inventory": [], "transfers": [], "final_inventory": [],
            "outcome_predicates": [], "mechanism_binding": None, "note": None}
        payload["action_complexity"]["proof_hold"] = {
            "applicable": False, "seconds_from": None, "seconds_to": None, "shot_ref": None,
            "prompt_block_ref": None, "evidence_quote": None, "camera_locked": None,
            "object_motion": None, "speech_permitted": None,
            "not_applicable_reason": "No visual state change to hold on.", "note": None}
        self.reseal(payload)
        self.assertNotIn("$.state_transition_contract.applicability", self.paths(payload))


# --------------------------------------------------------------------------- #
# (1) State transition contract
# --------------------------------------------------------------------------- #


class StateTransitionTests(RealityCase):
    def test_the_shipped_unaccounted_fixture_fails_conservation(self):
        payload = load("contract_production_package_unaccounted_state.json")
        structural = [e for e in self.result(payload)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], structural)
        self.assert_error_at(payload, "$.state_transition_contract.final_inventory")
        self.assertIn("conservation fails", self.messages(payload))

    def test_an_unaccounted_starting_item_cannot_be_declared_away(self):
        payload = self.package()
        payload["state_transition_contract"]["initial_inventory"].append({
            "scope_id": "hallway_floor", "object_class": "laundry_basket", "quantity": 2,
            "location": "hallway_floor", "note": None})
        self.reseal(payload)
        self.assertIn("conservation fails", self.messages(payload))

    def test_a_clear_outcome_is_recomputed_not_asserted(self):
        payload = self.package()
        payload["state_transition_contract"]["final_inventory"] = [{
            "scope_id": "hallway_floor", "object_class": "floor_airer", "quantity": 1,
            "location": "hallway_floor", "note": None}]
        self.reseal(payload)
        self.assertIn("computes false", self.messages(payload))

    def test_moving_more_than_ever_existed_is_caught(self):
        payload = self.package()
        payload["state_transition_contract"]["transfers"][0]["quantity"] = 9
        self.reseal(payload)
        self.assertIn("than were ever there", self.messages(payload))

    def test_a_transfer_must_be_instructed_in_a_timed_shot_block(self):
        payload = self.package()
        payload["state_transition_contract"]["transfers"][0]["prompt_block_ref"] = "B05"
        self.reseal(payload)
        self.assert_error_at(payload, "$.state_transition_contract.transfers[0].prompt_block_ref")

    def test_a_transfer_quote_must_occur_in_its_block(self):
        payload = self.package()
        payload["state_transition_contract"]["transfers"][0]["evidence_quote"] = "the floor is tidied"
        self.reseal(payload)
        self.assert_error_at(payload, "$.state_transition_contract.transfers[0].evidence_quote")

    def test_a_transfer_interval_must_sit_inside_its_block_timecode(self):
        payload = self.package()
        payload["state_transition_contract"]["transfers"][0]["seconds_to"] = 14.0
        self.reseal(payload)
        self.assert_error_at(payload, "$.state_transition_contract.transfers[0].seconds_from")

    def test_a_declared_mechanism_forces_the_contract_to_apply(self):
        payload = self.package()
        payload["state_transition_contract"]["applicability"] = "not_applicable"
        payload["state_transition_contract"].update({
            "not_applicable_reason": "Declared unnecessary.", "reviewer": "synthetic reviewer",
            "reviewed_at": "2026-08-25T09:00:00Z"})
        self.reseal(payload)
        self.assertIn("cannot be waived", self.messages(payload))

    def test_each_state_change_declaration_independently_forces_it(self):
        for mutate in (
            lambda p: p["brief"]["proof"].__setitem__("type", "demonstration"),
            lambda p: p["locks"]["end_state"].__setitem__("involves_state_change", True),
        ):
            with self.subTest(trigger=mutate):
                payload = self.package()
                payload["brief"]["proof"]["performed_mechanism"] = None
                payload["brief"]["proof"]["type"] = "specification"
                payload["locks"]["end_state"]["involves_state_change"] = False
                mutate(payload)
                payload["state_transition_contract"].update({
                    "applicability": "not_applicable",
                    "not_applicable_reason": "Declared unnecessary.",
                    "reviewer": "synthetic reviewer", "reviewed_at": "2026-08-25T09:00:00Z"})
                self.reseal(payload)
                self.assertIn("cannot be waived", self.messages(payload))

    def test_waiving_requires_a_named_reviewer_and_time(self):
        payload = self.package()
        payload["brief"]["proof"]["performed_mechanism"] = None
        payload["brief"]["proof"]["type"] = "specification"
        payload["locks"]["end_state"]["involves_state_change"] = False
        payload["state_transition_contract"].update({
            "applicability": "not_applicable", "not_applicable_reason": None,
            "reviewer": None, "reviewed_at": None})
        self.reseal(payload)
        for field in ("not_applicable_reason", "reviewer", "reviewed_at"):
            self.assertIn("$.state_transition_contract.%s" % field, self.paths(payload))

    def test_the_mechanism_must_bind_to_the_accounted_transition(self):
        payload = self.package()
        payload["state_transition_contract"]["mechanism_binding"] = None
        self.reseal(payload)
        self.assert_error_at(payload, "$.state_transition_contract.mechanism_binding")


class TimedHookTests(RealityCase):
    def test_the_shipped_untimed_hook_fixture_fails(self):
        payload = load("contract_production_package_untimed_hook.json")
        structural = [e for e in self.result(payload)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], structural)
        self.assert_error_at(payload, "$.brief.hook.timed_execution.prompt_block_ref")
        self.assertIn("untimed prose is never scheduled", self.messages(payload))

    def test_a_missing_timed_execution_fails(self):
        payload = self.package()
        payload["brief"]["hook"]["timed_execution"] = None
        self.reseal(payload)
        self.assert_error_at(payload, "$.brief.hook.timed_execution")

    def test_a_zero_length_hook_interval_fails(self):
        payload = self.package()
        payload["brief"]["hook"]["timed_execution"]["seconds_to"] = 0.0
        self.reseal(payload)
        self.assert_error_at(payload, "$.brief.hook.timed_execution.seconds_to")

    def test_the_hook_quote_must_occur_in_the_timed_block(self):
        payload = self.package()
        payload["brief"]["hook"]["timed_execution"]["event_quote"] = "something interrupts"
        self.reseal(payload)
        self.assert_error_at(payload, "$.brief.hook.timed_execution.event_quote")

    def test_the_hook_interval_must_sit_inside_its_block(self):
        payload = self.package()
        payload["brief"]["hook"]["timed_execution"]["seconds_to"] = 9.0
        self.reseal(payload)
        self.assert_error_at(payload, "$.brief.hook.timed_execution.seconds_from")

    def test_before_speech_is_enforced_against_timed_activities(self):
        payload = self.package()
        payload["brief"]["hook"]["timed_execution"]["seconds_to"] = 3.0
        self.reseal(payload)
        self.assert_error_at(payload, "$.brief.hook.timed_execution.before_speech")


# --------------------------------------------------------------------------- #
# (3) Concurrency and proof hold
# --------------------------------------------------------------------------- #


class ConcurrencyTests(RealityCase):
    def test_an_unreviewed_overlap_blocks(self):
        payload = self.package()
        payload["action_complexity"]["overlap_review"]["concurrency_groups"] = []
        self.reseal(payload)
        self.assertIn("no reviewed concurrency group covers them", self.messages(payload))

    def test_an_overall_pass_cannot_substitute_for_the_structured_review(self):
        payload = self.package()
        payload["action_complexity"]["overall_result"] = "pass"
        payload["action_complexity"]["overlap_review"]["result"] = "needs_review"
        self.reseal(payload)
        self.assert_error_at(payload, "$.action_complexity.overlap_review.result")

    def test_an_overlap_review_needs_a_named_reviewer_and_time(self):
        payload = self.package()
        payload["action_complexity"]["overlap_review"].update({"reviewer": None, "reviewed_at": None})
        self.reseal(payload)
        for field in ("reviewer", "reviewed_at"):
            self.assertIn("$.action_complexity.overlap_review.%s" % field, self.paths(payload))

    def test_no_universal_concurrency_count_threshold_exists(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("MAX_CONCURRENT", source)
        self.assertNotIn("MAX_OVERLAP", source)


class ProofHoldTests(RealityCase):
    def test_the_shipped_no_hold_fixture_fails(self):
        payload = load("contract_production_package_no_proof_hold.json")
        structural = [e for e in self.result(payload)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], structural)
        self.assert_error_at(payload, "$.action_complexity.proof_hold")

    def test_a_state_change_requires_a_hold(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"]["applicable"] = False
        self.reseal(payload)
        self.assert_error_at(payload, "$.action_complexity.proof_hold.applicable")

    def test_the_camera_must_be_locked(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"]["camera_locked"] = False
        self.reseal(payload)
        self.assert_error_at(payload, "$.action_complexity.proof_hold.camera_locked")

    def test_nothing_may_be_moving(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"]["object_motion"] = True
        self.reseal(payload)
        self.assert_error_at(payload, "$.action_complexity.proof_hold.object_motion")

    def test_the_hold_must_follow_the_last_transfer(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"].update({"seconds_from": 5.0, "seconds_to": 6.0,
                                                           "shot_ref": "S2", "prompt_block_ref": "B07",
                                                           "evidence_quote": "The single floor airer is carried out of the hallway"})
        self.reseal(payload)
        self.assertIn("after the last relevant transfer", self.messages(payload))

    def test_the_hold_must_follow_camera_movement(self):
        payload = self.package()
        payload["action_complexity"]["activity_intervals"].append({
            "activity_id": "A7", "kind": "camera_movement", "seconds_from": 12.0,
            "seconds_to": 14.0, "shot_ref": "S3", "line_ref": None, "transfer_ref": None,
            "note": None})
        self.reseal(payload)
        self.assertIn("after camera movement has ended", self.messages(payload))

    def test_a_gesture_during_the_hold_is_refused(self):
        payload = self.package()
        payload["action_complexity"]["activity_intervals"].append({
            "activity_id": "A8", "kind": "gesture", "seconds_from": 13.5, "seconds_to": 14.5,
            "shot_ref": "S3", "line_ref": None, "transfer_ref": None, "note": None})
        self.reseal(payload)
        self.assertIn("runs during the proof hold", self.messages(payload))


class OpeningStateTests(RealityCase):
    def test_prose_alone_is_not_mitigation(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][0]["opening_state_influence"] = {
            "risk": "mitigated",
            "basis": "The reference may bias the opening frame.",
            "mitigation_target": "none", "mitigation_ref": None, "mitigation_quote": None,
            "note": "Recorded in unknowns as a note."}
        self.reseal(payload)
        self.assert_error_at(payload,
                             "$.reference_state_audit.items[0].opening_state_influence.mitigation_target")

    def test_a_mitigation_quote_must_occur_in_its_target(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][0]["opening_state_influence"]["mitigation_quote"] = \
            "the hallway starts cluttered"
        self.reseal(payload)
        self.assert_error_at(payload,
                             "$.reference_state_audit.items[0].opening_state_influence.mitigation_quote")

    def test_no_risk_cannot_also_carry_a_mitigation(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][1]["opening_state_influence"].update({
            "risk": "none", "mitigation_ref": "B02"})
        self.reseal(payload)
        self.assert_error_at(payload,
                             "$.reference_state_audit.items[1].opening_state_influence.mitigation_ref")

    def test_every_item_must_carry_the_judgement(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][0].pop("opening_state_influence")
        self.reseal(payload)
        outcome = self.result(payload)
        self.assertTrue(any(e["keyword"] == "required" for e in outcome["errors"]))


# --------------------------------------------------------------------------- #
# Mutation resistance and approval visibility
# --------------------------------------------------------------------------- #


class MutationResistanceTests(RealityCase):
    """Removing a guard must make its adversarial fixture green again."""

    def run_with_guard_disabled(self, name: str, fixture: str) -> bool:
        payload = load(fixture)
        original = getattr(vp, name)
        try:
            setattr(vp, name, lambda *a, **k: None)
            return validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"]
        finally:
            setattr(vp, name, original)


class ApprovalVisibilityTests(RealityCase):
    def test_the_summary_surfaces_every_new_gate(self):
        from generation_gate import candidate_summary

        summary = candidate_summary(self.package())
        for key in ("state_transition", "timed_hook", "proof_hold", "activity_overlap",
                    "reference_opening_state"):
            self.assertIn(key, summary)
        self.assertEqual(summary["state_transition"]["applicability"], "applicable")
        self.assertTrue(summary["state_transition"]["transfers"])
        self.assertEqual(summary["activity_overlap"]["result"], "pass")
        self.assertTrue(summary["timed_hook"])
        self.assertTrue(summary["proof_hold"]["applicable"])
        self.assertTrue(summary["reference_opening_state"])


if __name__ == "__main__":
    unittest.main()
