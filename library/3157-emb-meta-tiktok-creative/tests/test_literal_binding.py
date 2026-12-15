"""v1.9: every scheduled beat must exist in the prompt the provider actually receives.

The executor sends `generation_prompt.rendered_prompt` and nothing else. A count, an interval
or a lock that lives only in the payload is never delivered, so each gate here checks the
literal instruction rather than the JSON that describes it.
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
from tests.package_test_support import sync_prompt_instruction_audit  # noqa: E402

PACKAGE = "production-package"


def load(name: str) -> dict:
    return json.loads((FIXTURES / ("contract_production_package_%s.json" % name)).read_text(encoding="utf-8"))


class BindingCase(unittest.TestCase):
    def package(self) -> dict:
        return copy.deepcopy(load("valid"))

    def reseal(self, payload: dict) -> dict:
        """A changed prompt is a changed request; rebuild everything downstream of it."""
        rendered = render_prompt_blocks(payload["generation_prompt"]["prompt_blocks"])
        payload["generation_prompt"]["rendered_prompt"] = rendered
        sync_prompt_instruction_audit(payload)
        request = payload["exact_client_request"]
        request["submitted_prompt"] = rendered
        request["submitted_prompt_sha256"] = sha256_text(rendered)
        hold = (payload.get("action_complexity") or {}).get("proof_hold")
        if isinstance(hold, dict) and hold.get("scoped_settings_sha256") is not None:
            from validate_payload import canonical_settings, settings_digest
            settings = (payload.get("adapter") or {}).get("settings")
            if hold.get("scoped_settings") == canonical_settings(settings):
                hold["scoped_settings_sha256"] = settings_digest(settings)
        request["argv"] = build_argv(payload)
        request["request_digest"] = request_digest(request["argv"])
        payload["execution_approval"]["package_hash"] = canonical_package_hash(payload)
        return payload

    def result(self, payload: dict) -> dict:
        return validate_payload(payload, PACKAGE, SCHEMA_DIR)

    def messages(self, payload: dict) -> str:
        return " ".join(r["message"] for r in self.result(payload)["errors"]).lower()

    def block(self, payload: dict, block_id: str) -> dict:
        return next(b for b in payload["generation_prompt"]["prompt_blocks"]
                    if b["block_id"] == block_id)

    def activity(self, payload: dict, activity_id: str) -> dict:
        return next(a for a in payload["action_complexity"]["activity_intervals"]
                    if a["activity_id"] == activity_id)

    def assert_rejects(self, name: str) -> dict:
        payload = load(name)
        outcome = self.result(payload)
        structural = [e for e in outcome["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], "fixture must fail on meaning, not shape: %s" % structural)
        self.assertFalse(outcome["ok"], "fixture %r still validates" % name)
        return outcome


class PositiveControlTests(BindingCase):
    def test_the_valid_package_passes(self):
        outcome = self.result(self.package())
        self.assertTrue(outcome["ok"], outcome["errors"])

    def test_every_other_positive_control_still_passes(self):
        for name in ("two_locks_valid", "none_countable_valid", "noun_key_collision"):
            with self.subTest(fixture=name):
                outcome = self.result(load(name))
                self.assertTrue(outcome["ok"], outcome["errors"])

    def test_the_rendered_prompt_carries_every_scheduled_beat(self):
        payload = self.package()
        rendered = payload["generation_prompt"]["rendered_prompt"]
        for marker in ("0.0-1.0s:", "1.0-3.8s:", "4.0-10.0s:", "10.0-13.0s:", "13.0-15.0s:"):
            self.assertIn(marker, rendered)


class LiteralSubTimecodeTests(BindingCase):
    def test_deleting_the_literal_line_fails_while_the_json_stays(self):
        outcome = self.assert_rejects("literal_subtimecode_removed")
        self.assertIn("never sent to the provider",
                      " ".join(e["message"] for e in outcome["errors"]))

    def test_each_timed_element_needs_its_own_marker(self):
        for block_id, marker in (("B06", "0.0-1.0s: "), ("B07", "4.0-10.0s: "),
                                 ("B08", "10.0-13.0s: ")):
            with self.subTest(block=block_id):
                payload = self.package()
                block = self.block(payload, block_id)
                block["text"] = block["text"].replace(marker, "")
                self.reseal(payload)
                self.assertIn("has no literal", self.messages(payload))

    def test_a_quote_under_the_wrong_marker_fails(self):
        payload = self.package()
        payload["brief"]["hook"]["timed_execution"]["event_quote"] = \
            "The camera drifts slowly inward down the hallway"
        self.reseal(payload)
        self.assertIn("is not under its own", self.messages(payload))

    def test_the_marker_format_is_the_one_the_renderer_uses(self):
        from validate_payload import canonical_subtimecode

        self.assertEqual(canonical_subtimecode(0.0, 1.0), "0.0-1.0s:")
        self.assertEqual(canonical_subtimecode(10, 13), "10.0-13.0s:")
        self.assertIsNone(canonical_subtimecode(None, 1.0))

    def test_segments_are_split_by_marker(self):
        from validate_payload import subtimecode_segments

        segments = subtimecode_segments("0.0-1.0s: first\n1.0-2.0s: second")
        self.assertEqual(sorted(segments), ["0.0-1.0s:", "1.0-2.0s:"])
        self.assertIn("first", segments["0.0-1.0s:"])
        self.assertNotIn("second", segments["0.0-1.0s:"])


class GlobalTimecodeCoverageTests(BindingCase):
    def test_an_unaccounted_literal_marker_fails(self):
        payload = self.package()
        self.block(payload, "B06")["text"] += "\n2.0-2.5s: An undeclared extra action happens."
        self.reseal(payload)
        self.assertIn("is not bound to any hook", self.messages(payload))

    def test_an_unaccounted_marker_embedded_in_prose_fails(self):
        payload = self.package()
        self.block(payload, "B06")["text"] += "\nTiming note 2.0-2.5s: An undeclared extra action happens."
        self.reseal(payload)
        self.assertIn("embedded in prose", self.messages(payload))

    def test_an_unreferenced_duplicate_marker_fails_for_the_global_guard(self):
        payload = self.package()
        self.block(payload, "B06")["text"] += (
            "\n2.0-2.5s: First undeclared action."
            "\n2.0-2.5s: Second undeclared action."
        )
        self.reseal(payload)
        self.assertIn("appears 2 times", self.messages(payload))

    def test_disabling_the_global_guard_unblocks_an_unaccounted_marker(self):
        payload = self.package()
        self.block(payload, "B06")["text"] += "\n2.0-2.5s: An undeclared extra action happens."
        self.reseal(payload)
        self.assertFalse(self.result(payload)["ok"])
        original = vp.check_prompt_timecode_coverage
        try:
            vp.check_prompt_timecode_coverage = lambda *a, **k: None
            self.assertTrue(self.result(payload)["ok"])
        finally:
            vp.check_prompt_timecode_coverage = original


class InventoryLiteralTests(BindingCase):
    def test_a_count_that_contradicts_the_prompt_fails(self):
        outcome = self.assert_rejects("quantity_literal_mismatch")
        self.assertIn("does not match the recorded count",
                      " ".join(e["message"] for e in outcome["errors"]))

    def test_the_object_class_must_be_stated_in_the_instruction(self):
        payload = self.package()
        payload["state_transition_contract"]["initial_inventory"][0]["object_class"] = "laundry_basket"
        self.reseal(payload)
        self.assertIn("is not stated as a whole token", self.messages(payload))

    def test_the_location_must_be_stated_in_the_instruction(self):
        payload = self.package()
        payload["state_transition_contract"]["initial_inventory"][0]["location"] = "shelf"
        self.reseal(payload)
        self.assertIn("is not stated as a whole token", self.messages(payload))

    def test_a_transfer_quantity_must_appear_as_a_number_in_the_prompt(self):
        payload = self.package()
        transfer = payload["state_transition_contract"]["transfers"][0]
        transfer["quantity"] = 3
        transfer["quantity_literal"] = "3"
        self.reseal(payload)
        self.assertIn("is not stated as a whole token", self.messages(payload))

    def test_an_absent_final_row_is_not_proof_of_zero(self):
        outcome = self.assert_rejects("absent_zero_row")
        self.assertIn("an absent row is not proof of zero",
                      " ".join(e["message"] for e in outcome["errors"]))

    def test_a_same_location_transfer_fails(self):
        outcome = self.assert_rejects("same_location_transfer")
        self.assertIn("ends where it started", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_transition_with_no_delta_fails(self):
        outcome = self.assert_rejects("no_inventory_delta")
        self.assertIn("inventory does not change", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_transition_claiming_no_outcome_fails(self):
        outcome = self.assert_rejects("no_outcome_predicate")
        self.assertIn("claims nothing", " ".join(e["message"] for e in outcome["errors"]))

    def test_the_mechanism_binds_to_stable_row_and_predicate_ids(self):
        payload = self.package()
        payload["state_transition_contract"]["mechanism_binding"]["start_row_ids"] = ["FV1"]
        self.reseal(payload)
        self.assertIn("is not an initial inventory row", self.messages(payload))

    def test_the_end_state_binds_to_stable_ids(self):
        payload = self.package()
        payload["locks"]["end_state"]["predicate_ids"] = ["P9"]
        self.reseal(payload)
        self.assertIn("is not an outcome predicate", self.messages(payload))

    def test_unicode_identifier_fragment_is_not_a_whole_literal(self):
        payload = self.package()
        block = self.block(payload, "B06")
        block["text"] = block["text"].replace(
            "Exactly 1 floor_airer stands", "Exactly 1 çanta stands", 1)
        row = payload["state_transition_contract"]["initial_inventory"][0]
        row["object_class"] = "anta"
        row["evidence_quote"] = "Exactly 1 çanta stands on the hallway_floor"
        self.reseal(payload)
        self.assertIn(
            "$.state_transition_contract.initial_inventory[0].object_class",
            {error["path"] for error in self.result(payload)["errors"]},
        )

    def test_mechanism_evidence_must_equal_its_state_row_instruction(self):
        payload = self.package()
        binding = payload["state_transition_contract"]["mechanism_binding"]
        binding["from_evidence_quote"] = "Exactly 1"
        binding["to_evidence_quote"] = "Exactly 0"
        self.reseal(payload)
        paths = {error["path"] for error in self.result(payload)["errors"]}
        self.assertIn("$.state_transition_contract.mechanism_binding.from_evidence_quote", paths)
        self.assertIn("$.state_transition_contract.mechanism_binding.to_evidence_quote", paths)


class ShotConsistencyTests(BindingCase):
    def test_a_hook_claiming_the_wrong_shot_fails(self):
        outcome = self.assert_rejects("hook_shot_mismatch")
        self.assertIn("but its prompt block belongs to shot",
                      " ".join(e["message"] for e in outcome["errors"]))

    def test_a_transfer_claiming_the_wrong_shot_fails(self):
        self.assert_rejects("transfer_shot_mismatch")

    def test_an_activity_outside_its_shot_fails(self):
        outcome = self.assert_rejects("activity_shot_mismatch")
        self.assertIn("belongs to shot", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_proof_hold_claiming_the_wrong_shot_fails(self):
        self.assert_rejects("proof_hold_shot_mismatch")


class ScheduledCoverageTests(BindingCase):
    def test_a_transfer_without_its_activity_fails(self):
        outcome = self.assert_rejects("unscheduled_transfer")
        self.assertIn("matching object activities", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_generated_line_without_its_activity_fails(self):
        outcome = self.assert_rejects("unscheduled_speech")
        self.assertIn("timed speech activities", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_spoken_line_must_appear_verbatim_in_its_timed_block(self):
        payload = self.package()
        payload["audio"]["spoken"]["lines"][1]["text"] = "A line nobody wrote into the shot."
        self.reseal(payload)
        self.assertIn("not written verbatim", self.messages(payload))

    def test_every_shot_must_be_covered_by_the_activity_review(self):
        payload = self.package()
        payload["action_complexity"]["activity_coverage"]["shots_reviewed"] = ["S1", "S2"]
        self.reseal(payload)
        self.assertIn("missing shot_ref 's3'", self.messages(payload))

    def test_the_coverage_review_needs_a_reviewer_and_time(self):
        payload = self.package()
        payload["action_complexity"]["activity_coverage"].update({"reviewer": None, "reviewed_at": None})
        self.reseal(payload)
        paths = {e["path"] for e in self.result(payload)["errors"]}
        self.assertIn("$.action_complexity.activity_coverage.reviewer", paths)
        self.assertIn("$.action_complexity.activity_coverage.reviewed_at", paths)


class OverlapJudgementTests(BindingCase):
    def test_a_group_without_a_finding_fails(self):
        outcome = self.assert_rejects("empty_overlap_findings")
        self.assertIn("what was judged", " ".join(e["message"] for e in outcome["errors"]))

    def test_an_overlap_judged_infeasible_blocks_approval(self):
        payload = self.package()
        payload["action_complexity"]["overlap_review"]["concurrency_groups"][0]["feasibility"] = "needs_review"
        self.reseal(payload)
        self.assertIn("not judged feasible", self.messages(payload))


class ProofHoldEvidenceTests(BindingCase):
    def test_one_generic_quote_cannot_prove_three_things(self):
        outcome = self.assert_rejects("generic_hold_evidence")
        self.assertIn("not inside the", " ".join(e["message"] for e in outcome["errors"]))

    def test_the_declared_minimum_needs_a_scoped_basis(self):
        for field in ("basis", "basis_source", "scoped_model", "scoped_settings"):
            with self.subTest(field=field):
                payload = self.package()
                payload["action_complexity"]["proof_hold"][field] = None
                self.reseal(payload)
                self.assertIn("$.action_complexity.proof_hold.%s" % field,
                              {e["path"] for e in self.result(payload)["errors"]})

    def test_a_hold_shorter_than_its_declared_minimum_fails(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"]["required_min_seconds"] = 4.0
        self.reseal(payload)
        self.assertIn("shorter than the minimum this package declared", self.messages(payload))

    def test_no_global_minimum_second_constant_exists(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("MIN_HOLD_SECONDS", source)
        self.assertNotIn("MINIMUM_HOLD", source)

    def test_a_shorter_hold_passes_when_its_declared_minimum_allows_it(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"].update(
            {"seconds_from": 14.5, "seconds_to": 15.0, "required_min_seconds": 0.5})
        block = self.block(payload, "B08")
        block["text"] = block["text"].replace("13.0-15.0s:", "14.5-15.0s:")
        self.reseal(payload)
        outcome = self.result(payload)
        self.assertTrue(outcome["ok"], outcome["errors"])


class ReferenceRelationTests(BindingCase):
    def test_a_hidden_string_is_not_a_mitigation(self):
        outcome = self.assert_rejects("hidden_mitigation")
        self.assertIn("is not a stable inventory row", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_final_state_reference_cannot_be_no_risk(self):
        outcome = self.assert_rejects("final_state_reference")
        self.assertIn("shows the finished state", " ".join(e["message"] for e in outcome["errors"]))

    def test_an_unknown_relation_cannot_be_no_risk(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][1]["observed_state_relation"] = "unknown"
        self.reseal(payload)
        self.assertIn("or an unknown one", self.messages(payload))

    def test_a_mitigation_must_quote_its_bound_row(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][0]["opening_state_influence"]["mitigation_quote"] = \
            "the hallway starts cluttered"
        self.reseal(payload)
        self.assertIn("complete literal instruction", self.messages(payload))

    def test_a_state_row_mitigation_cannot_use_a_partial_quote(self):
        payload = self.package()
        payload["reference_state_audit"]["items"][0]["opening_state_influence"][
            "mitigation_quote"
        ] = "Exactly 1"
        self.reseal(payload)
        self.assertIn("complete literal instruction", self.messages(payload))


class UnicodeTokenHelperTests(unittest.TestCase):
    def test_identifier_boundaries_use_unicode_alphanumerics(self):
        self.assertFalse(vp.literal_token_present("anta", "Exactly 1 çanta stands here"))
        self.assertTrue(vp.literal_token_present("çanta", "Exactly 1 çanta stands here"))


class MutationResistanceTests(BindingCase):
    """Removing a guard must turn its negative fixture green again."""

    CASES = (
        ("check_state_transition", "quantity_literal_mismatch"),
        ("check_state_transition", "same_location_transfer"),
        ("check_state_transition", "no_outcome_predicate"),
        ("check_timed_hook", "hook_shot_mismatch"),
        ("check_activity_and_proof_hold", "unscheduled_transfer"),
        ("check_activity_and_proof_hold", "generic_hold_evidence"),
        ("check_reference_opening_state", "hidden_mitigation"),
        ("check_reference_opening_state", "final_state_reference"),
    )

    def test_each_guard_is_what_makes_its_fixture_red(self):
        for guard, fixture in self.CASES:
            with self.subTest(guard=guard, fixture=fixture):
                payload = load(fixture)
                self.assertFalse(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"])
                original = getattr(vp, guard)
                try:
                    setattr(vp, guard, lambda *a, **k: None)
                    self.assertTrue(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"],
                                    "%s is not the guard that rejects %s" % (guard, fixture))
                finally:
                    setattr(vp, guard, original)

    def test_disabling_the_literal_helper_unblocks_the_removal_fixture(self):
        """Deleting the marker breaks both the beat check and the labelled proof it carried."""
        payload = load("literal_subtimecode_removed")
        self.assertFalse(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"])
        beat, hold = vp.check_literal_beat, vp.check_activity_and_proof_hold
        try:
            vp.check_literal_beat = lambda *a, **k: None
            vp.check_activity_and_proof_hold = lambda *a, **k: None
            self.assertTrue(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"])
        finally:
            vp.check_literal_beat = beat
            vp.check_activity_and_proof_hold = hold


class ApprovalVisibilityTests(BindingCase):
    def test_the_summary_shows_the_literal_beats_and_accounting(self):
        from generation_gate import candidate_summary

        summary = candidate_summary(self.package())
        self.assertIn("13.0-15.0s:", summary["literal_beats"])
        self.assertTrue(summary["state_transition"]["inventory_rows"])
        self.assertTrue(all(row.get("quantity_literal") is not None
                            for row in summary["state_transition"]["inventory_rows"]))
        self.assertEqual(summary["activity_overlap"]["coverage"], ["S1", "S2", "S3"])
        self.assertTrue(summary["activity_overlap"]["feasibility"])
        self.assertEqual(summary["reference_opening_state"][0]["observed_state_relation"],
                         "matches_initial")


class NoCreativeKeywordTests(unittest.TestCase):
    def test_no_english_creative_keyword_regex_decides_an_outcome(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        for banned in ('"clear"', "'clear'", '"empty"', "'empty'", '"organized"', "'organised'",
                       '"tidy"', '"crowded"'):
            self.assertNotIn(banned, source)

# Every negative fixture this module owns, named in full so fixture hygiene can see them.
NEGATIVE_FIXTURES = (
    "contract_production_package_quantity_literal_mismatch.json",
    "contract_production_package_unscheduled_transfer.json",
    "contract_production_package_unscheduled_speech.json",
    "contract_production_package_hook_shot_mismatch.json",
    "contract_production_package_transfer_shot_mismatch.json",
    "contract_production_package_activity_shot_mismatch.json",
    "contract_production_package_proof_hold_shot_mismatch.json",
    "contract_production_package_hidden_mitigation.json",
    "contract_production_package_empty_overlap_findings.json",
    "contract_production_package_generic_hold_evidence.json",
    "contract_production_package_literal_subtimecode_removed.json",
    "contract_production_package_same_location_transfer.json",
    "contract_production_package_no_inventory_delta.json",
    "contract_production_package_no_outcome_predicate.json",
    "contract_production_package_absent_zero_row.json",
    "contract_production_package_final_state_reference.json",
)


class FixtureManifestTests(unittest.TestCase):
    def test_every_named_negative_fixture_exists_and_is_rejected(self):
        for name in NEGATIVE_FIXTURES:
            with self.subTest(fixture=name):
                path = FIXTURES / name
                self.assertTrue(path.exists(), "%s is missing" % name)
                payload = json.loads(path.read_text(encoding="utf-8"))
                outcome = validate_payload(payload, PACKAGE, SCHEMA_DIR)
                self.assertFalse(outcome["ok"], "%s still validates" % name)
                structural = [e for e in outcome["errors"] if e["keyword"] != "semantic"]
                self.assertEqual(structural, [], "%s fails on shape, not meaning" % name)



# --------------------------------------------------------------------------- #
# v1.9: scope binding, marker discipline, labelled proof, ordering
# --------------------------------------------------------------------------- #

RESEALED_NEGATIVES = (
    "contract_production_package_scoped_model_mismatch.json",
    "contract_production_package_scoped_settings_mismatch.json",
    "contract_production_package_mechanism_targets_swapped.json",
    "contract_production_package_mechanism_unrelated_quotes.json",
    "contract_production_package_duplicate_marker.json",
    "contract_production_package_embedded_marker.json",
    "contract_production_package_fragmented_hold_evidence.json",
    "contract_production_package_reversed_state_beats.json",
    "contract_production_package_numeric_substring.json",
)


class ResealedMutationTests(BindingCase):
    """Nine mutations that survived a full reseal of prompt, request, argv and hash."""

    def test_every_resealed_mutation_is_rejected_on_meaning(self):
        for name in RESEALED_NEGATIVES:
            with self.subTest(fixture=name):
                path = FIXTURES / name
                self.assertTrue(path.exists(), "%s is missing" % name)
                outcome = validate_payload(json.loads(path.read_text(encoding="utf-8")),
                                           PACKAGE, SCHEMA_DIR)
                structural = [e for e in outcome["errors"] if e["keyword"] != "semantic"]
                self.assertEqual(structural, [], "%s fails on shape, not meaning" % name)
                self.assertFalse(outcome["ok"], "%s still validates" % name)


class NumericTokenTests(BindingCase):
    def test_a_count_may_not_match_inside_a_longer_number(self):
        outcome = self.assert_rejects("numeric_substring")
        self.assertIn("whole token", " ".join(e["message"] for e in outcome["errors"]))

    def test_the_token_helper_rejects_fragments(self):
        from validate_payload import literal_token_present

        self.assertFalse(literal_token_present("2", "exactly 12 items"))
        self.assertFalse(literal_token_present("2", "exactly 2.0 items"))
        self.assertFalse(literal_token_present("airer", "floor_airer stands"))
        self.assertTrue(literal_token_present("2", "exactly 2 items"))
        self.assertTrue(literal_token_present("floor_airer", "one floor_airer stands"))

    def test_an_identifier_may_not_match_inside_a_longer_identifier(self):
        payload = self.package()
        payload["state_transition_contract"]["initial_inventory"][0]["object_class"] = "airer"
        self.reseal(payload)
        self.assertIn("whole token", self.messages(payload))


class HoldScopeTests(BindingCase):
    def test_a_hold_scoped_to_another_model_fails(self):
        outcome = self.assert_rejects("scoped_model_mismatch")
        self.assertIn("but this package runs", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_hold_whose_settings_digest_does_not_bind_fails(self):
        outcome = self.assert_rejects("scoped_settings_mismatch")
        self.assertIn("settings digest does not match",
                      " ".join(e["message"] for e in outcome["errors"]))

    def test_free_text_scope_cannot_disagree_with_the_settings(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"]["scoped_settings"] = "4s, 480p, audio off"
        self.reseal(payload)
        self.assertIn("free text is not a scope", self.messages(payload))

    def test_changing_any_setting_breaks_the_scope_binding(self):
        payload = self.package()
        payload["adapter"]["settings"]["resolution"] = "480p"
        self.reseal(payload)
        self.assertIn("settings digest does not match", self.messages(payload))

    def test_the_summary_shows_whether_the_scope_binds(self):
        from generation_gate import candidate_summary

        scope = candidate_summary(self.package())["hold_scope"]
        self.assertTrue(scope["model_matches_package"])
        self.assertTrue(scope["settings_digest_matches"])
        self.assertIsNotNone(scope["scoped_settings_sha256"])


class MechanismBindingTests(BindingCase):
    def test_swapped_start_and_end_targets_fail(self):
        outcome = self.assert_rejects("mechanism_targets_swapped")
        self.assertIn("not where its own state rows are instructed",
                      " ".join(e["message"] for e in outcome["errors"]))

    def test_unrelated_camera_prose_is_not_a_state_quote(self):
        outcome = self.assert_rejects("mechanism_unrelated_quotes")
        self.assertIn("not the literal instruction its own state rows rest on",
                      " ".join(e["message"] for e in outcome["errors"]))


class MarkerDisciplineTests(BindingCase):
    def test_a_duplicated_marker_fails(self):
        outcome = self.assert_rejects("duplicate_marker")
        self.assertIn("appears 2 times", " ".join(e["message"] for e in outcome["errors"]))

    def test_a_marker_buried_in_prose_is_not_a_beat(self):
        outcome = self.assert_rejects("embedded_marker")
        self.assertIn("has no literal", " ".join(e["message"] for e in outcome["errors"]))

    def test_an_indented_marker_is_still_a_beat(self):
        payload = self.package()
        block = self.block(payload, "B08")
        block["text"] = block["text"].replace("\n13.0-15.0s: ", "\n  13.0-15.0s: ")
        self.reseal(payload)
        outcome = self.result(payload)
        self.assertTrue(outcome["ok"], outcome["errors"])


class LabelledProofTests(BindingCase):
    def test_fragments_of_one_sentence_cannot_prove_three_claims(self):
        outcome = self.assert_rejects("fragmented_hold_evidence")
        self.assertIn("not inside the", " ".join(e["message"] for e in outcome["errors"]))

    def test_each_label_section_must_exist(self):
        for label in ("CAMERA_LOCK:", "OBJECT_STILLNESS:", "VISIBLE_OUTCOME:"):
            with self.subTest(label=label):
                payload = self.package()
                block = self.block(payload, "B08")
                block["text"] = block["text"].replace(label, "")
                self.reseal(payload)
                self.assertIn("carries no %s section" % label.lower(), self.messages(payload))

    def test_a_quote_from_the_wrong_label_section_fails(self):
        payload = self.package()
        payload["action_complexity"]["proof_hold"]["camera_lock_quote"] = \
            "No object in frame changes position."
        self.reseal(payload)
        self.assertIn("not inside the camera_lock: section", self.messages(payload))

    def test_the_labels_are_language_independent_identifiers(self):
        from validate_payload import PROOF_HOLD_LABELS

        self.assertEqual(set(PROOF_HOLD_LABELS.values()),
                         {"CAMERA_LOCK:", "OBJECT_STILLNESS:", "VISIBLE_OUTCOME:"})


class TemporalOrderTests(BindingCase):
    def test_reversed_state_beats_fail(self):
        outcome = self.assert_rejects("reversed_state_beats")
        joined = " ".join(e["message"] for e in outcome["errors"])
        self.assertIn("before the transfer that changes it", joined)

    def test_a_final_beat_before_its_transfer_fails(self):
        payload = self.package()
        for row in payload["state_transition_contract"]["final_inventory"]:
            row.update({"seconds_from": 0.0, "seconds_to": 1.0, "shot_ref": "S1",
                        "prompt_block_ref": "B06"})
        self.reseal(payload)
        self.assertIn("after the transfer that produces it", self.messages(payload))

    def test_a_transfer_before_its_initial_beat_fails(self):
        payload = self.package()
        payload["state_transition_contract"]["initial_inventory"][0].update(
            {"seconds_from": 4.0, "seconds_to": 5.0, "shot_ref": "S2", "prompt_block_ref": "B07"})
        self.reseal(payload)
        messages = self.messages(payload)
        self.assertTrue(
            "before the initial state it changes has been shown" in messages
            or "before the transfer that changes it" in messages, messages)


class ValidFixtureCoherenceTests(BindingCase):
    def test_the_first_frame_does_not_contradict_the_timed_hook(self):
        payload = self.package()
        first_frame = next(b for b in payload["generation_prompt"]["prompt_blocks"]
                           if b["block"] == "first_frame_blocking")
        self.assertNotIn("speaking straight to camera before anything else", first_frame["text"])
        self.assertIn("before any line is spoken", first_frame["text"])

    def test_the_final_shot_matches_what_its_block_instructs(self):
        payload = self.package()
        shot = next(s for s in payload["storyboard"]["shots"] if s["shot_id"] == "S3")
        self.assertNotIn("macro", shot["camera"].lower())
        self.assertIn("locked", shot["camera"].lower())
        self.assertNotIn("tightens fixing", shot["subject_action"].lower())


class ResealedMutationResistanceTests(BindingCase):
    CASES = (
        ("check_activity_and_proof_hold", "scoped_model_mismatch"),
        ("check_activity_and_proof_hold", "scoped_settings_mismatch"),
        ("check_activity_and_proof_hold", "fragmented_hold_evidence"),
        ("check_state_transition", "mechanism_targets_swapped"),
        ("check_state_transition", "mechanism_unrelated_quotes"),
        ("check_state_transition", "reversed_state_beats"),
        ("check_state_transition", "numeric_substring"),
    )

    def test_each_guard_is_what_makes_its_fixture_red(self):
        for guard, fixture in self.CASES:
            with self.subTest(guard=guard, fixture=fixture):
                payload = load(fixture)
                self.assertFalse(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"])
                original = getattr(vp, guard)
                try:
                    setattr(vp, guard, lambda *a, **k: None)
                    self.assertTrue(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"],
                                    "%s is not the guard that rejects %s" % (guard, fixture))
                finally:
                    setattr(vp, guard, original)

    def test_marker_cases_rest_on_the_literal_helper(self):
        for fixture in ("duplicate_marker",):
            with self.subTest(fixture=fixture):
                payload = load(fixture)
                self.assertFalse(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"])
                original_literal = vp.check_literal_beat
                original_global = vp.check_prompt_timecode_coverage
                try:
                    vp.check_literal_beat = lambda *a, **k: None
                    vp.check_prompt_timecode_coverage = lambda *a, **k: None
                    self.assertTrue(validate_payload(payload, PACKAGE, SCHEMA_DIR)["ok"])
                finally:
                    vp.check_literal_beat = original_literal
                    vp.check_prompt_timecode_coverage = original_global


if __name__ == "__main__":
    unittest.main()
