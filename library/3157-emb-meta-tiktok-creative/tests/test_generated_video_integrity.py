"""Adversarial coverage for the prompt-to-output and output-to-placement gates.

Every rule here exists because a structurally clean payload was able to carry a defect
that reached, or would have reached, live spend. Each test reproduces one such payload in
fully synthetic form and asserts the contract rejects it. Nothing here encodes a claim
about any particular provider's capability: the rules test whether a package proved what
it asserted, not whether a generator is good at text.
"""

from __future__ import annotations

import copy
import json
import re
import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = SKILL_ROOT / "assets" / "schemas"
FIXTURES = SKILL_ROOT / "evals" / "fixtures"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from validate_payload import (  # noqa: E402
    build_argv, canonical_package_hash, render_prompt_blocks, request_digest, sha256_text,
    validate_payload,
)
from tests.package_test_support import sync_prompt_instruction_audit  # noqa: E402

PACKAGE = "production-package"
QA = "qa-report"


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class IntegrityCase(unittest.TestCase):
    def package(self) -> dict:
        return copy.deepcopy(load("contract_production_package_valid.json"))

    def review(self) -> dict:
        return copy.deepcopy(load("contract_qa_report_generated_video_valid.json"))

    def result(self, payload: dict, contract: str) -> dict:
        candidate = copy.deepcopy(payload)
        if contract == PACKAGE and isinstance(candidate.get("execution_approval"), dict):
            sync_prompt_instruction_audit(candidate)
            rendered = candidate.get("generation_prompt", {}).get("rendered_prompt", "")
            request = candidate.get("exact_client_request", {})
            request["submitted_prompt"] = rendered
            request["submitted_prompt_sha256"] = sha256_text(rendered)
            request["runtime_parameters"] = copy.deepcopy(
                candidate.get("adapter", {}).get("settings", {}).get("provider_parameters", []))
            request["argv"] = build_argv(candidate)
            request["request_digest"] = request_digest(request["argv"])
            lines = {
                row.get("line_id"): row for row in candidate.get("audio", {}).get("spoken", {}).get("lines", [])
                if isinstance(row, dict)
            }
            for row in candidate.get("speech_feasibility", {}).get("lines", []):
                source = lines.get(row.get("line_ref"), {})
                row["word_count"] = len(re.findall(r"\S+", str(source.get("text") or ""))) or 1
            candidate["execution_approval"]["package_hash"] = canonical_package_hash(candidate)
        return validate_payload(candidate, contract, SCHEMA_DIR)

    def semantic_paths(self, payload: dict, contract: str) -> set[str]:
        return {e["path"] for e in self.result(payload, contract)["errors"] if e["keyword"] == "semantic"}

    def messages(self, payload: dict, contract: str) -> str:
        return " ".join(
            e["message"] for e in self.result(payload, contract)["errors"] if e["keyword"] == "semantic"
        ).lower()

    def assert_semantic(self, payload: dict, contract: str, *paths: str) -> None:
        result = self.result(payload, contract)
        self.assertFalse(result["ok"], "payload should not validate")
        found = {e["path"] for e in result["errors"] if e["keyword"] == "semantic"}
        for path in paths:
            self.assertIn(path, found, "missing semantic error at %s; got %s" % (path, sorted(found)))

    def assert_structurally_clean(self, payload: dict, contract: str) -> None:
        """A regression fixture must fail on meaning, never on shape."""
        structural = [e for e in self.result(payload, contract)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], "fixture has structural errors: %s" % structural)

    def rerender(self, payload: dict) -> dict:
        payload["generation_prompt"]["rendered_prompt"] = render_prompt_blocks(
            payload["generation_prompt"]["prompt_blocks"])
        return payload

    def block(self, payload: dict, block_id: str) -> dict:
        return next(b for b in payload["generation_prompt"]["prompt_blocks"] if b["block_id"] == block_id)

    def dimension(self, review: dict, name: str) -> dict:
        return next(d for d in review["audio_review"]["dimensions"] if d["dimension"] == name)

    def surface(self, review: dict, name: str) -> dict:
        return next(s for s in review["claim_surfaces"] if s["surface"] == name)


# --------------------------------------------------------------------------- #
# Generated on-screen text
# --------------------------------------------------------------------------- #


class GeneratedTextTests(IntegrityCase):
    """Readable copy defaults to post-production until a capability is verified."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_production_package_generated_text_unverified.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assert_semantic(
            payload, PACKAGE,
            "$.sound_off.on_screen_text.capability_verification.status",
            "$.sound_off.on_screen_text.approved_by",
            "$.sound_off.on_screen_text.approved_at",
        )

    def test_the_no_text_route_may_carry_no_capability_verification(self):
        payload = self.package()
        self.assertIsNone(payload["sound_off"]["on_screen_text"]["capability_verification"])
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])

    def test_a_supplied_verification_is_still_validated_on_the_no_text_route(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"]["capability_verification"] = {
            "status": "verified", "source_url": None, "fetched_at": None, "note": None}
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.capability_verification.source_url")

    def test_generated_text_needs_a_verified_capability(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"].update({
            "generation_permitted": True,
            "lines": [],
            "approved_by": "synthetic approver",
            "approved_at": "2026-08-23T09:00:00Z",
        })
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.capability_verification.status")

    def test_a_verified_capability_still_needs_a_named_approver(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"].update({
            "generation_permitted": True,
            "capability_verification": {
                "status": "verified",
                "source_url": "https://example.invalid/model-capabilities",
                "fetched_at": "2026-08-23T09:00:00Z",
                "note": None,
            },
            "approved_by": None,
            "approved_at": None,
        })
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.approved_by")

    def test_a_no_text_render_must_carry_the_literal_instruction(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"]["no_readable_text_instruction"] = None
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.no_readable_text_instruction")

    def test_the_no_text_instruction_must_be_in_the_prompt_not_the_plan(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"]["no_readable_text_instruction"] = (
            "The editor will make sure nothing readable is generated.")
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.no_readable_text_instruction")
        self.assertIn("does not occur in the referenced target", self.messages(payload, PACKAGE))

    def test_the_no_text_block_must_exist(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"]["no_text_block_ref"] = "B99"
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.no_text_block_ref")

    def test_on_screen_lines_cannot_survive_a_no_text_decision(self):
        payload = self.package()
        payload["sound_off"]["on_screen_text"]["lines"] = [{
            "line_id": "OS9", "text": "Shop now", "claim_free": True,
            "appears_in": "generation_prompt", "claim_ledger_ids": [],
        }]
        self.assert_semantic(payload, PACKAGE, "$.sound_off.on_screen_text.lines")

    def test_a_call_to_action_cannot_be_placed_on_screen_without_text_generation(self):
        payload = self.package()
        payload["brief"]["cta"]["placement"] = "on_screen"
        self.assert_semantic(payload, PACKAGE, "$.brief.cta.placement")

    def test_an_overlay_line_needs_a_task_with_an_owner(self):
        payload = self.package()
        for task in payload["responsibilities"]["post_production"]:
            task["line_refs"] = []
        self.assert_semantic(payload, PACKAGE, "$.sound_off.post_production_overlay_plan.lines[0].line_id")

    def test_the_contract_never_asserts_that_generators_cannot_render_text(self):
        """The rule is a burden of proof, not a claim about any provider."""
        payload = self.package()
        payload["sound_off"]["on_screen_text"].update({
            "generation_permitted": True,
            "capability_verification": {
                "status": "verified",
                "source_url": "https://example.invalid/model-capabilities",
                "fetched_at": "2026-08-23T09:00:00Z",
                "note": "Text rendering documented as supported for this model.",
            },
            "approved_by": "synthetic approver",
            "approved_at": "2026-08-23T09:00:00Z",
            "lines": [{
                "line_id": "OS1", "text": "Folds flat. Floor stays clear.",
                "claim_free": False, "claim_ledger_ids": ["CL-01"],
                "appears_in": "generation_prompt",
            }],
            "no_readable_text_instruction": None,
            "no_text_block_ref": None,
        })
        payload["adapter"]["settings"]["text_rendering_permitted"] = True
        block = self.block(payload, "B12")
        block["text"] = block["text"] + ' On-screen line rendered exactly: "Folds flat. Floor stays clear."'
        self.rerender(payload)
        paths = self.semantic_paths(payload, PACKAGE)
        self.assertNotIn("$.sound_off.on_screen_text.capability_verification.status", paths)
        self.assertNotIn("$.sound_off.on_screen_text.approved_by", paths)


# --------------------------------------------------------------------------- #
# Product locks
# --------------------------------------------------------------------------- #


class VerifiableLockTests(IntegrityCase):
    """Locks must be real, cited and projected. There is deliberately no required number."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_production_package_lock_coverage.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks", "$.locks.end_state")
        self.assertIn("is missing attribute", self.messages(payload, PACKAGE))

    def test_two_true_locks_are_enough_when_the_applicable_set_is_covered(self):
        payload = load("contract_production_package_two_locks_valid.json")
        self.assertEqual(len(payload["locks"]["verifiable_locks"]), 2)
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])

    def test_a_product_with_nothing_countable_validates_on_explicit_locks(self):
        payload = load("contract_production_package_none_countable_valid.json")
        self.assertEqual(payload["locks"]["countable_attributes"]["status"], "none_applicable")
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])

    def test_no_minimum_lock_count_is_imposed(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("MIN_COUNTABLE_LOCKS", source)
        self.assertNotIn("at least three", source.lower())

    def test_a_product_package_may_not_have_zero_locks(self):
        payload = self.package()
        payload["locks"]["verifiable_locks"] = []
        payload["locks"]["countable_attributes"]["applicable"] = []
        payload["locks"]["countable_attributes"]["status"] = "none_applicable"
        payload["locks"]["countable_attributes"].update({
            "reviewer": "synthetic reviewer", "reviewed_at": "2026-08-23T09:00:00Z",
            "rationale": "Nothing about this product can be counted."})
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks")

    def test_every_lock_must_cite_a_locked_product_truth(self):
        payload = self.package()
        payload["locks"]["verifiable_locks"][0]["product_truth_ref"] = "PT-99"
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks[0].product_truth_ref")

    def test_every_lock_must_be_projected_into_the_rendered_prompt(self):
        payload = self.package()
        payload["locks"]["verifiable_locks"][0]["evidence_quote"] = "exactly nine arms"
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks[0].evidence_quote")

    def test_an_applicable_countable_attribute_must_be_represented(self):
        payload = self.package()
        payload["locks"]["countable_attributes"]["applicable"].append("tier_count")
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks")
        self.assertIn("tier_count", self.messages(payload, PACKAGE))

    def test_a_countable_lock_nobody_declared_applicable_is_caught(self):
        payload = self.package()
        payload["locks"]["countable_attributes"]["applicable"].remove("fixing_points")
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks")
        self.assertIn("never planned", self.messages(payload, PACKAGE))

    def test_declaring_nothing_countable_needs_a_named_reviewer_and_a_reason(self):
        payload = self.package()
        payload["locks"]["countable_attributes"].update({
            "status": "none_applicable", "applicable": [],
            "reviewer": None, "reviewed_at": None, "rationale": None})
        self.assert_semantic(
            payload, PACKAGE,
            "$.locks.countable_attributes.reviewer",
            "$.locks.countable_attributes.reviewed_at",
            "$.locks.countable_attributes.rationale",
        )

    def test_declaring_nothing_countable_forbids_a_countable_lock(self):
        payload = load("contract_production_package_countable_contradiction.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assert_semantic(payload, PACKAGE, "$.locks.verifiable_locks[0].kind")
        self.assertIn("yet locks", self.messages(payload, PACKAGE))

    def test_none_applicable_cannot_be_used_to_escape_the_coverage_rule(self):
        """The escape was: declare nothing countable, keep the counts, skip the exact cover."""
        payload = self.package()
        payload["locks"]["countable_attributes"] = {
            "status": "none_applicable", "applicable": [], "reviewer": "synthetic reviewer",
            "reviewed_at": "2026-08-23T09:00:00Z", "rationale": "Declared to avoid the cover check."}
        result = self.result(payload, PACKAGE)
        self.assertFalse(result["ok"])
        kinds = [e for e in result["errors"] if e["path"].endswith(".kind")]
        self.assertEqual(len(kinds), 3)

    def test_finish_and_mount_are_verifiable_without_being_countable(self):
        payload = load("contract_production_package_none_countable_valid.json")
        kinds = {lock["kind"] for lock in payload["locks"]["verifiable_locks"]}
        self.assertEqual(kinds, {"finish", "mount"})
        self.assertNotIn("countable", kinds)
        self.assertTrue(self.result(payload, PACKAGE)["ok"])

    def test_a_package_without_the_product_needs_no_locks(self):
        payload = self.package()
        payload["brief"]["product_reveal"]["role"] = "absent"
        payload["locks"]["verifiable_locks"] = []
        payload["locks"]["countable_attributes"] = {
            "status": "none_applicable", "applicable": [], "reviewer": "synthetic reviewer",
            "reviewed_at": "2026-08-23T09:00:00Z", "rationale": "No product is shown."}
        payload["locks"]["end_state"] = None
        self.assertNotIn("$.locks.verifiable_locks", self.semantic_paths(payload, PACKAGE))


class ReferenceSufficiencyTests(IntegrityCase):
    """Sufficiency is proven by a pilot; it is not a count and not a ritual."""

    def test_no_minimum_reference_count_is_imposed(self):
        payload = self.package()
        payload["reference_manifest"]["items"] = payload["reference_manifest"]["items"][:1]
        keep = payload["reference_manifest"]["items"][0]["prompt_token"]
        for block in payload["generation_prompt"]["prompt_blocks"]:
            for token in ("@product_main", "@product_detail", "@creator_a", "@location_hall"):
                if token != keep:
                    block["text"] = block["text"].replace(token, keep)
        for shot in payload["storyboard"]["shots"]:
            shot["reference_tokens"] = [keep]
        self.rerender(payload)
        messages = self.messages(payload, PACKAGE)
        self.assertNotIn("at least two", messages)
        self.assertNotIn("reference count", messages)

    def test_a_proven_sufficiency_claim_must_name_its_pilot(self):
        payload = self.package()
        payload["locks"]["reference_sufficiency"]["proven"] = True
        self.assert_semantic(payload, PACKAGE, "$.locks.reference_sufficiency.pilot_ref")

    def test_an_unproven_sufficiency_is_allowed_when_its_basis_is_stated(self):
        payload = self.package()
        self.assertNotIn("$.locks.reference_sufficiency.pilot_ref", self.semantic_paths(payload, PACKAGE))

    def test_an_identity_channel_may_not_be_relied_on_unverified(self):
        payload = self.package()
        payload["locks"]["identity_channel"].update({"used": True, "availability": "unknown"})
        self.assert_semantic(payload, PACKAGE, "$.locks.identity_channel.availability")

    def test_an_identity_channel_is_never_mandatory(self):
        payload = self.package()
        self.assertTrue(self.result(payload, PACKAGE)["ok"])
        self.assertIs(payload["locks"]["identity_channel"]["used"], False)

    def test_declining_an_identity_channel_needs_a_reason(self):
        payload = self.package()
        payload["locks"]["identity_channel"]["reason_if_unused"] = None
        self.assert_semantic(payload, PACKAGE, "$.locks.identity_channel.reason_if_unused")


# --------------------------------------------------------------------------- #
# Nouns and proof
# --------------------------------------------------------------------------- #


class ObjectNounTests(IntegrityCase):
    """A noun the script says is a thing the model may try to build."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_production_package_noun_drift.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assert_semantic(
            payload, PACKAGE,
            "$.object_noun_audit[0].product_truth_ref",
            "$.object_noun_audit[1].evidence_quote",
            "$.object_noun_audit[2].exclusion_block_ref",
        )

    def test_an_exclusion_must_be_written_in_the_prompt(self):
        payload = self.package()
        payload["object_noun_audit"][1]["evidence_quote"] = "We will make sure no airer appears."
        self.assert_semantic(payload, PACKAGE, "$.object_noun_audit[1].evidence_quote")

    def test_a_noun_must_name_a_real_spoken_line(self):
        payload = self.package()
        payload["object_noun_audit"][0]["source_ref"] = "SL9"
        self.assert_semantic(payload, PACKAGE, "$.object_noun_audit[0].source_ref")

    def test_a_noun_must_name_a_real_shot(self):
        payload = self.package()
        payload["object_noun_audit"][1]["source_ref"] = "S9"
        self.assert_semantic(payload, PACKAGE, "$.object_noun_audit[1].source_ref")

    def test_the_same_noun_in_a_line_and_a_shot_sharing_an_id_is_not_a_duplicate(self):
        """Line ids and shot ids are not constrained to different prefixes."""
        payload = load("contract_production_package_noun_key_collision.json")
        line_ids = {line["line_id"] for line in payload["audio"]["spoken"]["lines"]}
        shot_ids = {shot["shot_id"] for shot in payload["storyboard"]["shots"]}
        self.assertTrue(line_ids & shot_ids, "fixture must contain a colliding identifier")
        collided = [row for row in payload["object_noun_audit"]
                    if row["source_ref"] in line_ids & shot_ids and row["noun"] == "rack"]
        self.assertEqual(len(collided), 2)
        self.assertEqual({row["source"] for row in collided}, {"spoken_line", "scene_direction"})
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])

    def test_a_true_duplicate_still_needs_the_same_source(self):
        payload = self.package()
        row = copy.deepcopy(payload["object_noun_audit"][0])
        payload["object_noun_audit"].append(row)
        for entry in payload["object_noun_coverage"]["sources_reviewed"]:
            if entry["source_ref"] == row["source_ref"] and entry["source"] == row["source"]:
                entry["nouns_found"] += 1
        self.assert_semantic(payload, PACKAGE, "$.object_noun_audit[3].noun")

    def test_a_duplicate_audit_row_is_caught(self):
        payload = self.package()
        payload["object_noun_audit"].append(copy.deepcopy(payload["object_noun_audit"][0]))
        self.assert_semantic(payload, PACKAGE, "$.object_noun_audit[3].noun")

    def test_emptying_the_audit_now_contradicts_the_declared_counts(self):
        """The old blanket 'must be non-empty' rule was replaced by per-source counts.

        A line may honestly contain no physical noun, so a non-empty array was never the real
        contract. What cannot happen is a coverage record claiming nouns the audit does not carry.
        """
        payload = self.package()
        payload["object_noun_audit"] = []
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.sources_reviewed[0].nouns_found")
        self.assertIn("but the audit carries 0", self.messages(payload, PACKAGE))

    def test_the_shipped_coverage_fixture_fails_on_meaning_alone(self):
        payload = load("contract_production_package_missing_noun_coverage.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assert_semantic(
            payload, PACKAGE,
            "$.object_noun_coverage.reviewer",
            "$.object_noun_coverage.reviewed_at",
            "$.object_noun_coverage.method",
            "$.object_noun_coverage.sources_reviewed",
        )

    def test_a_silent_film_still_needs_its_scene_directions_read(self):
        payload = load("contract_production_package_silent_scene_coverage.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assertIs(payload["audio"]["spoken"]["present"], False)
        self.assert_semantic(
            payload, PACKAGE,
            "$.object_noun_coverage.reviewer",
            "$.object_noun_coverage.sources_reviewed",
        )
        self.assertIn("scene_direction 's1'", self.messages(payload, PACKAGE))

    def test_coverage_is_required_by_the_product_not_by_the_speech(self):
        payload = self.package()
        payload["audio"]["spoken"] = {"present": False, "source": "none", "language": None, "lines": []}
        payload["object_noun_coverage"]["reviewer"] = None
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.reviewer")

    def test_a_declared_count_must_match_the_audit(self):
        payload = load("contract_production_package_noun_count_mismatch.json")
        self.assert_structurally_clean(payload, PACKAGE)
        self.assert_semantic(
            payload, PACKAGE,
            "$.object_noun_coverage.sources_reviewed[1].nouns_found",
            "$.object_noun_coverage.sources_reviewed[3].nouns_found",
        )

    def test_an_undercounted_source_is_caught(self):
        payload = self.package()
        for row in payload["object_noun_coverage"]["sources_reviewed"]:
            if row["source_ref"] == "S1":
                row["nouns_found"] = 1
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.sources_reviewed[3].nouns_found")

    def test_a_source_with_no_physical_noun_is_honest(self):
        """A line may genuinely name nothing physical; zero is a real answer, not a gap."""
        payload = self.package()
        zeroes = [row for row in payload["object_noun_coverage"]["sources_reviewed"]
                  if row["nouns_found"] == 0]
        self.assertTrue(zeroes)
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])

    def test_the_blanket_nonempty_audit_rule_is_gone(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("must resolve the physical nouns those lines introduce", source)

    def test_the_review_must_claim_every_spoken_line(self):
        payload = self.package()
        payload["object_noun_coverage"]["sources_reviewed"] = [
            row for row in payload["object_noun_coverage"]["sources_reviewed"]
            if row["source_ref"] != "SL2"]
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.sources_reviewed")
        self.assertIn("does not claim to have read spoken_line 'sl2'", self.messages(payload, PACKAGE))

    def test_the_review_must_claim_every_scene_direction(self):
        payload = self.package()
        payload["object_noun_coverage"]["sources_reviewed"] = [
            row for row in payload["object_noun_coverage"]["sources_reviewed"]
            if row["source_ref"] != "S3"]
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.sources_reviewed")

    def test_the_review_may_not_claim_a_source_that_does_not_exist(self):
        payload = self.package()
        payload["object_noun_coverage"]["sources_reviewed"].append(
            {"source": "spoken_line", "source_ref": "SL9", "nouns_found": 0})
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.sources_reviewed[6].source_ref")

    def test_a_source_may_not_be_claimed_twice(self):
        payload = self.package()
        payload["object_noun_coverage"]["sources_reviewed"].append(
            {"source": "spoken_line", "source_ref": "SL1", "nouns_found": 1})
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.sources_reviewed")
        self.assertIn("more than once", self.messages(payload, PACKAGE))

    def test_coverage_is_a_human_assertion_not_a_machine_claim(self):
        payload = self.package()
        payload["object_noun_coverage"]["reviewer"] = None
        self.assert_semantic(payload, PACKAGE, "$.object_noun_coverage.reviewer")
        self.assertIn("cannot be machine-checked", self.messages(payload, PACKAGE))

    def test_overlay_copy_is_deliberately_out_of_scope(self):
        """The withdrawn blanket rule banned nouns shared with overlay copy; this one does not."""
        payload = self.package()
        overlay = payload["sound_off"]["post_production_overlay_plan"]["lines"][0]
        overlay["text"] = "Folds flat. The floor stays clear."
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])


class PerformedProofTests(IntegrityCase):
    """A visible product, a camera move, or hands adjusting it is not proof."""

    def test_a_demonstration_needs_a_performed_mechanism(self):
        payload = self.package()
        payload["brief"]["proof"]["performed_mechanism"] = None
        self.assert_semantic(payload, PACKAGE, "$.brief.proof.performed_mechanism")
        self.assertIn("is not proof", self.messages(payload, PACKAGE))

    def test_a_mechanism_that_changes_nothing_is_rejected(self):
        payload = self.package()
        mechanism = payload["brief"]["proof"]["performed_mechanism"]
        mechanism["state_change_to"] = mechanism["state_change_from"]
        self.assert_semantic(payload, PACKAGE, "$.brief.proof.performed_mechanism.state_change_to")

    def test_a_mechanism_must_bind_to_a_real_shot(self):
        payload = self.package()
        payload["brief"]["proof"]["performed_mechanism"]["shot_ref"] = "S9"
        self.assert_semantic(payload, PACKAGE, "$.brief.proof.performed_mechanism.shot_ref")

    def test_a_mechanism_must_be_written_into_the_film(self):
        payload = self.package()
        payload["brief"]["proof"]["performed_mechanism"]["evidence_quote"] = (
            "the product proves itself over the course of the video")
        self.assert_semantic(payload, PACKAGE, "$.brief.proof.performed_mechanism.evidence_quote")


class BatchDistinctnessTests(IntegrityCase):
    """A wardrobe change is not a second idea."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_production_package_cosmetic_batch.json")
        self.assert_structurally_clean(payload, PACKAGE)
        messages = self.messages(payload, PACKAGE)
        self.assertIn("only cosmetic axes differ", messages)
        self.assertIn("is cosmetic", messages)

    def test_a_cosmetic_axis_cannot_be_the_moved_axis(self):
        payload = self.package()
        payload["batch_plan"]["variants"][1]["axis_moved"] = "room"
        for axis in payload["batch_plan"]["variants"][1]["axes"]:
            if axis["key"] == "room":
                axis["value"] = "kitchen"
        self.assert_semantic(payload, PACKAGE, "$.batch_plan.variants[1].axis_moved")
        self.assertIn("is cosmetic", self.messages(payload, PACKAGE))

    def test_two_variants_differing_only_cosmetically_are_one_idea(self):
        payload = self.package()
        first = {a["key"]: a["value"] for a in payload["batch_plan"]["variants"][0]["axes"]}
        for axis in payload["batch_plan"]["variants"][1]["axes"]:
            if axis["axis_class"] == "concept":
                axis["value"] = first[axis["key"]]
        self.assertIn("only cosmetic axes differ", self.messages(payload, PACKAGE))

    def test_a_genuine_concept_difference_is_accepted(self):
        payload = self.package()
        self.assertTrue(self.result(payload, PACKAGE)["ok"], self.result(payload, PACKAGE)["errors"])


# --------------------------------------------------------------------------- #
# The frame sweep
# --------------------------------------------------------------------------- #


class OcrSweepTests(IntegrityCase):
    """A negative instruction is a request; the sweep is the outcome."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_missing_ocr_sweep.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.ocr_sweep.performed")

    def test_a_video_review_must_sweep(self):
        review = self.review()
        review["ocr_sweep"]["applicable"] = False
        review["ocr_sweep"]["note"] = "Skipped."
        self.assert_semantic(review, QA, "$.ocr_sweep.applicable")

    def test_a_sweep_below_two_frames_per_second_is_too_sparse(self):
        review = self.review()
        review["ocr_sweep"]["frames_per_second"] = 1
        self.assert_semantic(review, QA, "$.ocr_sweep.frames_per_second")

    def test_two_frames_per_second_is_enough(self):
        review = self.review()
        review["ocr_sweep"]["frames_per_second"] = 2
        self.assertTrue(self.result(review, QA)["ok"], self.result(review, QA)["errors"])

    def test_a_named_defect_needs_native_resolution_confirmation(self):
        payload = load("contract_qa_report_ocr_unconfirmed.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.ocr_sweep.findings[0].native_resolution_confirmed")

    def test_a_withdrawn_artifact_also_needs_native_resolution_confirmation(self):
        review = self.review()
        review["ocr_sweep"]["findings"] = [{
            "text": "smudge that read as a word", "timestamp_seconds": 3.0, "script": "Latin",
            "disposition": "artifact_withdrawn", "native_resolution_confirmed": False,
            "note": "Assumed to be a recognition artifact without looking.",
        }]
        self.assert_semantic(review, QA, "$.ocr_sweep.findings[0].native_resolution_confirmed")

    def test_confirmed_unapproved_text_withholds_the_pass(self):
        review = self.review()
        review["ocr_sweep"]["findings"] = [{
            "text": "Fnish the wall", "timestamp_seconds": 11.5, "script": "Latin",
            "disposition": "unapproved_generated_text", "native_resolution_confirmed": True,
            "note": None,
        }]
        self.assert_semantic(review, QA, "$.verdict")

    def test_approved_copy_found_on_screen_is_not_a_defect(self):
        review = self.review()
        review["ocr_sweep"]["findings"] = [{
            "text": "Shop the wall rack", "timestamp_seconds": 14.0, "script": "Latin",
            "disposition": "approved_copy", "native_resolution_confirmed": True, "note": None,
        }]
        self.assertTrue(self.result(review, QA)["ok"], self.result(review, QA)["errors"])


# --------------------------------------------------------------------------- #
# Audio
# --------------------------------------------------------------------------- #


class AudioReviewTests(IntegrityCase):
    """Coverage is one of four questions, and text answers none of the other three."""

    def test_the_shipped_offscript_fixture_fails_against_its_declared_tolerance(self):
        """Complete line coverage, most of the speech unapproved, and a tolerance set beforehand."""
        payload = load("contract_qa_report_offscript_speech.json")
        self.assert_structurally_clean(payload, QA)
        self.assertEqual(self.dimension(payload, "approved_line_coverage")["measured_value"], 1.0)
        self.assertGreater(payload["audio_review"]["off_script_share"],
                           payload["audio_review"]["off_script_tolerance"])
        self.assertTrue(payload["audio_review"]["off_script_tolerance_basis"])
        self.assert_semantic(payload, QA, "$.audio_review.dimensions")
        self.assertIn("tolerance this review declared", self.messages(payload, QA))

    def test_the_shipped_pronunciation_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_brand_pronunciation.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.audio_review.dimensions[3].method")

    def test_all_four_dimensions_must_be_covered(self):
        review = self.review()
        review["audio_review"]["dimensions"] = [
            d for d in review["audio_review"]["dimensions"]
            if d["dimension"] != "brand_pronunciation"
        ]
        self.assert_semantic(review, QA, "$.audio_review.dimensions")
        self.assertIn("brand_pronunciation", self.messages(review, QA))

    def test_a_transcript_alone_cannot_pass_a_dimension(self):
        review = self.review()
        self.dimension(review, "intelligibility").update({"method": "transcript", "listener": None})
        self.assert_semantic(review, QA, "$.audio_review.dimensions[2].method")

    def test_a_pass_needs_a_named_listener(self):
        review = self.review()
        self.dimension(review, "intelligibility")["listener"] = None
        self.assert_semantic(review, QA, "$.audio_review.dimensions[2].listener")

    def test_a_share_above_the_declared_tolerance_fails_precision(self):
        review = self.review()
        review["audio_review"]["off_script_share"] = 0.2
        review["audio_review"]["off_script_tolerance"] = 0.05
        self.assert_semantic(review, QA, "$.audio_review.dimensions")
        self.assertIn("tolerance this review declared", self.messages(review, QA))

    def test_a_share_within_the_declared_tolerance_does_not_fail_precision(self):
        review = self.review()
        review["audio_review"]["off_script_share"] = 0.04
        review["audio_review"]["off_script_tolerance"] = 0.05
        self.assertTrue(self.result(review, QA)["ok"], self.result(review, QA)["errors"])

    def test_the_tolerance_needs_a_recorded_basis(self):
        review = self.review()
        review["audio_review"]["off_script_tolerance_basis"] = None
        self.assert_semantic(review, QA, "$.audio_review.off_script_tolerance_basis")

    def test_no_universal_off_script_ceiling_is_encoded(self):
        """Precision is judged against a declared tolerance, never a constant this contract chose."""
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("OFF_SCRIPT_CEILING", source)
        precision_rule = source[source.index("Complete coverage of the approved lines"):
                                source.index("elif audio:")]
        for literal in ("0.5", "0.50", "0.66", "50%", "half"):
            self.assertNotIn(literal, precision_rule)

    def test_the_share_and_the_tolerance_are_bounded_to_a_proportion(self):
        schema = json.loads((SCHEMA_DIR / "qa-report.schema.json").read_text(encoding="utf-8"))
        fields = schema["properties"]["audio_review"]["properties"]
        for name in ("off_script_share", "off_script_tolerance"):
            self.assertEqual(fields[name]["minimum"], 0)
            self.assertEqual(fields[name]["maximum"], 1)
        review = self.review()
        review["audio_review"]["off_script_share"] = 1.4
        structural = [e for e in self.result(review, QA)["errors"] if e["keyword"] == "maximum"]
        self.assertTrue(structural)

    def test_judging_added_speech_requires_the_measurement(self):
        review = self.review()
        review["audio_review"]["off_script_share"] = None
        self.assert_semantic(review, QA, "$.audio_review.off_script_share")

    def test_judging_added_speech_requires_a_declared_tolerance(self):
        review = self.review()
        review["audio_review"]["off_script_tolerance"] = None
        self.assert_semantic(review, QA, "$.audio_review.off_script_tolerance")

    def test_a_failed_dimension_withholds_the_pass(self):
        review = self.review()
        self.dimension(review, "brand_pronunciation").update({
            "result": "fail", "remedy": "Spell the name phonetically in the prompt and re-run the pilot."})
        self.assert_semantic(review, QA, "$.verdict")

    def test_an_unrun_dimension_withholds_the_pass(self):
        review = self.review()
        self.dimension(review, "intelligibility").update({
            "result": "not_run", "method": "not_run", "listener": None})
        self.assert_semantic(review, QA, "$.verdict")

    def test_brand_pronunciation_may_be_not_applicable_when_the_brand_is_not_spoken(self):
        payload = load("contract_qa_report_brand_not_spoken_valid.json")
        self.assert_structurally_clean(payload, QA)
        self.assertTrue(self.result(payload, QA)["ok"], self.result(payload, QA)["errors"])

    def test_a_false_not_applicable_is_rejected(self):
        payload = load("contract_qa_report_false_na_pronunciation.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.audio_review.dimensions[3].applicability")

    def test_an_applicable_audio_review_must_settle_both_brand_states(self):
        payload = load("contract_qa_report_brand_state_unknown.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(
            payload, QA,
            "$.audio_review.brand_in_approved_spoken_lines",
            "$.audio_review.brand_observed_in_output",
        )

    def test_each_brand_state_is_required_independently(self):
        for field in ("brand_in_approved_spoken_lines", "brand_observed_in_output"):
            with self.subTest(field=field):
                review = self.review()
                review["audio_review"][field] = None
                self.assert_semantic(review, QA, "$.audio_review.%s" % field)

    def test_a_silent_review_need_not_settle_the_brand_states(self):
        payload = load("contract_qa_report_silent_no_destination_valid.json")
        self.assertIs(payload["audio_review"]["applicable"], False)
        self.assertIsNone(payload["audio_review"]["brand_in_approved_spoken_lines"])
        self.assertTrue(self.result(payload, QA)["ok"], self.result(payload, QA)["errors"])

    def test_a_brand_said_off_script_fails_precision_whatever_the_tolerance(self):
        payload = load("contract_qa_report_brand_offscript.json")
        self.assert_structurally_clean(payload, QA)
        self.assertLess(payload["audio_review"]["off_script_share"],
                        payload["audio_review"]["off_script_tolerance"])
        self.assert_semantic(payload, QA, "$.audio_review.dimensions")
        self.assertIn("whatever the tolerance is", self.messages(payload, QA))

    def test_an_approved_brand_the_output_never_says_fails_coverage(self):
        payload = load("contract_qa_report_brand_never_said.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.audio_review.dimensions")
        self.assertIn("line coverage cannot pass", self.messages(payload, QA))

    def test_pronunciation_is_only_not_applicable_when_the_brand_is_absent_from_both(self):
        for approved, observed in ((False, True), (True, False), (True, True)):
            with self.subTest(approved=approved, observed=observed):
                review = self.review()
                review["audio_review"]["brand_in_approved_spoken_lines"] = approved
                review["audio_review"]["brand_observed_in_output"] = observed
                row = self.dimension(review, "brand_pronunciation")
                row.update({"applicability": "not_applicable", "result": "not_run",
                            "method": "not_run", "listener": None,
                            "not_applicable_reason": "The brand is not spoken.",
                            "evidence": "Checked the approved lines."})
                self.assert_semantic(review, QA, "$.audio_review.dimensions[3].applicability")

    def test_the_other_three_dimensions_can_never_be_not_applicable(self):
        for name in ("approved_line_coverage", "precision_no_added_speech", "intelligibility"):
            with self.subTest(dimension=name):
                review = self.review()
                row = self.dimension(review, name)
                row.update({"applicability": "not_applicable", "result": "not_run",
                            "method": "not_run", "listener": None,
                            "not_applicable_reason": "Felt unnecessary."})
                self.assertIn("cannot be marked not applicable", self.messages(review, QA))

    def test_a_not_applicable_dimension_needs_a_reason_and_evidence(self):
        review = self.review()
        review["audio_review"]["brand_in_approved_spoken_lines"] = False
        row = self.dimension(review, "brand_pronunciation")
        row.update({"applicability": "not_applicable", "result": "not_run", "method": "not_run",
                    "listener": None, "not_applicable_reason": None, "evidence": None})
        self.assert_semantic(
            review, QA,
            "$.audio_review.dimensions[3].not_applicable_reason",
            "$.audio_review.dimensions[3].evidence",
        )

    def test_a_not_applicable_dimension_cannot_also_carry_a_result(self):
        review = self.review()
        review["audio_review"]["brand_in_approved_spoken_lines"] = False
        row = self.dimension(review, "brand_pronunciation")
        row.update({"applicability": "not_applicable", "result": "pass",
                    "not_applicable_reason": "The brand is never spoken.",
                    "evidence": "No approved line names the brand."})
        self.assert_semantic(review, QA, "$.audio_review.dimensions[3].result")

    def test_not_applicable_does_not_bypass_coverage(self):
        review = self.review()
        review["audio_review"]["dimensions"] = [
            d for d in review["audio_review"]["dimensions"] if d["dimension"] != "intelligibility"]
        self.assert_semantic(review, QA, "$.audio_review.dimensions")
        self.assertIn("intelligibility", self.messages(review, QA))

    def test_a_generated_video_must_review_audio_or_say_why_not(self):
        review = self.review()
        review["audio_review"].update({"applicable": False, "dimensions": [], "note": None})
        self.assert_semantic(review, QA, "$.audio_review.applicable")

    def test_a_silent_render_may_decline_the_audio_review_with_a_reason(self):
        review = self.review()
        review["audio_review"].update({
            "applicable": False, "dimensions": [], "brand_in_approved_spoken_lines": None,
            "brand_observed_in_output": None, "off_script_share": None,
            "off_script_tolerance": None, "off_script_tolerance_basis": None,
            "note": "The render carries no audio track.",
        })
        # Declining the audio review scopes the transcript surface out with it; leaving the
        # surface in scope would be the contradiction the cross-field rule exists to catch.
        self.surface(review, "spoken_transcript").update({
            "applicable": False, "checked": False, "method": None, "unresolved": [],
            "not_applicable_reason": "The render is silent, so no spoken claim can exist."})
        self.assertTrue(self.result(review, QA)["ok"], self.result(review, QA)["errors"])

    def test_declining_the_audio_review_alone_leaves_a_contradiction(self):
        review = self.review()
        review["audio_review"].update({
            "applicable": False, "dimensions": [], "brand_in_approved_spoken_lines": None,
            "brand_observed_in_output": None, "off_script_share": None,
            "off_script_tolerance": None, "off_script_tolerance_basis": None,
            "note": "The render carries no audio track.",
        })
        self.assert_semantic(review, QA, "$.claim_surfaces[1].applicable")


# --------------------------------------------------------------------------- #
# Locale
# --------------------------------------------------------------------------- #


class LocaleTests(IntegrityCase):
    """An unbriefed language is invisible to the briefer and obvious to the market."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_unbriefed_language.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.locale_review.result")

    def test_a_video_review_must_check_locale(self):
        review = self.review()
        review["locale_review"].update({"applicable": False, "note": "Skipped."})
        self.assert_semantic(review, QA, "$.locale_review.applicable")

    def test_an_unbriefed_on_screen_language_is_a_failure(self):
        review = self.review()
        review["locale_review"]["observed_on_screen_languages"] = ["a language nobody briefed"]
        self.assert_semantic(review, QA, "$.locale_review.result")

    def test_an_unbriefed_spoken_language_is_a_failure(self):
        review = self.review()
        review["locale_review"]["observed_spoken_language"] = "a language nobody briefed"
        self.assert_semantic(review, QA, "$.locale_review.result")

    def test_an_unbriefed_alphabet_is_a_failure(self):
        review = self.review()
        review["locale_review"]["observed_scripts"] = ["Latin", "a script nobody briefed"]
        self.assert_semantic(review, QA, "$.locale_review.result")

    def test_a_locale_failure_forces_rework_and_not_a_note(self):
        review = self.review()
        review["locale_review"]["result"] = "fail"
        review["locale_review"]["observed_on_screen_languages"] = ["a language nobody briefed"]
        self.assert_semantic(review, QA, "$.verdict")
        self.assertIn("forces rework", self.messages(review, QA))

    def test_a_locale_failure_may_resolve_to_rework(self):
        review = self.review()
        review["locale_review"].update({
            "result": "fail", "observed_on_screen_languages": ["a language nobody briefed"]})
        review["verdict"] = "rework"
        review["commercial_verdict"] = "rework"
        self.assertNotIn("$.verdict", self.semantic_paths(review, QA))

    def test_a_video_review_must_name_its_briefed_market_and_language(self):
        review = self.review()
        review["locale_review"]["briefed_language"] = None
        self.assert_semantic(review, QA, "$.locale_review.briefed_language")


# --------------------------------------------------------------------------- #
# Fidelity sampling
# --------------------------------------------------------------------------- #


class FidelitySamplingTests(IntegrityCase):
    """Identity drifts within a file and between files; one still settles neither."""

    def test_the_shipped_batch_drift_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_batch_drift.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.verdict")
        self.assertIn("one reference set disagree", self.messages(payload, QA))

    def test_the_shipped_endstate_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_endstate_contradiction.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.verdict")

    def test_fewer_than_six_frames_is_not_a_sample(self):
        review = self.review()
        review["fidelity_sampling"]["frames_sampled"] = 5
        self.assert_semantic(review, QA, "$.fidelity_sampling.frames_sampled")

    def test_six_frames_is_enough(self):
        review = self.review()
        review["fidelity_sampling"]["frames_sampled"] = 6
        self.assertTrue(self.result(review, QA)["ok"], self.result(review, QA)["errors"])

    def test_sampling_frames_without_comparing_axes_is_not_a_review(self):
        payload = load("contract_qa_report_empty_fidelity_axes.json")
        self.assert_structurally_clean(payload, QA)
        self.assertEqual(payload["fidelity_sampling"]["frames_sampled"], 8)
        self.assertEqual(payload["fidelity_sampling"]["attributes_checked"], [])
        self.assert_semantic(payload, QA, "$.fidelity_sampling.attribute_coverage")
        self.assertIn("comparing nothing", self.messages(payload, QA))

    def test_all_five_fidelity_axes_must_be_accounted_for(self):
        review = self.review()
        review["fidelity_sampling"]["attribute_coverage"] = [
            row for row in review["fidelity_sampling"]["attribute_coverage"]
            if row["attribute"] != "mount"]
        self.assert_semantic(review, QA, "$.fidelity_sampling.attribute_coverage")
        self.assertIn("mount", self.messages(review, QA))

    def test_an_inapplicable_axis_needs_its_reason(self):
        review = self.review()
        for row in review["fidelity_sampling"]["attribute_coverage"]:
            if row["attribute"] == "mount":
                row.update({"applicability": "not_applicable", "not_applicable_reason": None})
        review["fidelity_sampling"]["attributes_checked"] = [
            a for a in review["fidelity_sampling"]["attributes_checked"] if a != "mount"]
        self.assert_semantic(review, QA, "$.fidelity_sampling.attribute_coverage[3].not_applicable_reason")

    def test_the_end_state_axis_always_applies_to_a_video(self):
        review = self.review()
        for row in review["fidelity_sampling"]["attribute_coverage"]:
            if row["attribute"] == "end_state":
                row.update({"applicability": "not_applicable",
                            "not_applicable_reason": "Product-only footage makes no promise."})
        review["fidelity_sampling"]["attributes_checked"] = [
            a for a in review["fidelity_sampling"]["attributes_checked"] if a != "end_state"]
        self.assert_semantic(review, QA, "$.fidelity_sampling.attribute_coverage[4].applicability")

    def test_an_applicable_axis_must_actually_be_checked(self):
        review = self.review()
        review["fidelity_sampling"]["attributes_checked"] = [
            a for a in review["fidelity_sampling"]["attributes_checked"] if a != "finish"]
        self.assert_semantic(review, QA, "$.fidelity_sampling.attributes_checked")
        self.assertIn("applies but was never checked", self.messages(review, QA))

    def test_a_checked_axis_must_be_recorded_applicable(self):
        review = self.review()
        for row in review["fidelity_sampling"]["attribute_coverage"]:
            if row["attribute"] == "mount":
                row.update({"applicability": "not_applicable",
                            "not_applicable_reason": "This product does not mount."})
        self.assert_semantic(review, QA, "$.fidelity_sampling.attributes_checked")
        self.assertIn("not recorded as applicable", self.messages(review, QA))

    def test_other_is_additive_and_never_a_substitute(self):
        review = self.review()
        review["fidelity_sampling"]["attributes_checked"].append("other")
        self.assertTrue(self.result(review, QA)["ok"], self.result(review, QA)["errors"])
        review["fidelity_sampling"]["attributes_checked"] = ["other"]
        self.assert_semantic(review, QA, "$.fidelity_sampling.attributes_checked")

    def test_frames_must_actually_be_compared(self):
        review = self.review()
        review["fidelity_sampling"]["within_asset_agreement"] = "not_compared"
        self.assert_semantic(review, QA, "$.fidelity_sampling.within_asset_agreement")

    def test_a_shared_reference_set_forces_a_batch_comparison(self):
        review = self.review()
        review["fidelity_sampling"]["batch_comparison"]["shared_reference_set_id"] = "REFSET-01"
        self.assert_semantic(review, QA, "$.fidelity_sampling.batch_comparison.applicable")

    def test_a_batch_comparison_must_name_its_peers(self):
        review = self.review()
        review["fidelity_sampling"]["batch_comparison"].update({
            "applicable": True, "shared_reference_set_id": "REFSET-01",
            "peer_asset_refs": [], "agreement": "agree"})
        self.assert_semantic(review, QA, "$.fidelity_sampling.batch_comparison.peer_asset_refs")

    def test_a_batch_disagreement_must_state_what_differs(self):
        review = self.review()
        review["fidelity_sampling"]["batch_comparison"].update({
            "applicable": True, "shared_reference_set_id": "REFSET-01",
            "peer_asset_refs": ["synthetic-peer-02"], "agreement": "disagree", "finding": None})
        self.assert_semantic(review, QA, "$.fidelity_sampling.batch_comparison.finding")

    def test_a_video_fidelity_review_must_sample(self):
        review = self.review()
        review["fidelity_sampling"].update({"applicable": False, "note": "Skipped."})
        self.assert_semantic(review, QA, "$.fidelity_sampling.applicable")


# --------------------------------------------------------------------------- #
# Placeability
# --------------------------------------------------------------------------- #


class PlaceabilityTests(IntegrityCase):
    """Technical cleanliness is not clearance to run."""

    def test_the_shipped_preset_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_preset_placeable.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.provenance.placeability")
        self.assertIn("is not an ad master", self.messages(payload, QA))

    def test_the_shipped_unnamed_concept_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_unnamed_concept.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.provenance.placeability", "$.verdict")

    def test_every_non_master_class_is_non_placeable(self):
        for master_class in ("technical_variant", "preset", "short_variant", "low_res_variant", "unknown"):
            with self.subTest(master_class=master_class):
                review = self.review()
                review["provenance"]["master_class"] = master_class
                self.assert_semantic(review, QA, "$.provenance.placeability")

    def test_an_empty_prompt_cannot_be_placeable(self):
        review = self.review()
        review["provenance"]["prompt_present"] = False
        self.assert_semantic(review, QA, "$.provenance.placeability")

    def test_a_missing_concept_id_cannot_be_placeable(self):
        review = self.review()
        review["provenance"]["concept_id"] = None
        self.assert_semantic(review, QA, "$.provenance.placeability")

    def test_a_partial_spec_render_cannot_be_placeable(self):
        review = self.review()
        review["provenance"]["full_spec"] = False
        self.assert_semantic(review, QA, "$.provenance.placeability")

    def test_placeability_needs_a_reviewer_and_a_basis(self):
        review = self.review()
        review["provenance"].update({"reviewed_by": None, "basis": None})
        self.assert_semantic(review, QA, "$.provenance.reviewed_by", "$.provenance.basis")

    def test_an_unreviewed_placeability_withholds_the_pass(self):
        review = self.review()
        review["provenance"]["placeability"] = "not_reviewed"
        self.assert_semantic(review, QA, "$.verdict")
        self.assertIn("never reviewed", self.messages(review, QA))

    def test_a_non_placeable_output_cannot_pass(self):
        review = self.review()
        review["provenance"].update({"master_class": "technical_variant", "placeability": "non_placeable"})
        self.assert_semantic(review, QA, "$.verdict")

    def test_resolution_alone_is_never_the_reason(self):
        """A low-resolution render fails on provenance, not on a pixel assertion."""
        review = self.review()
        review["provenance"].update({"master_class": "low_res_variant", "placeability": "non_placeable"})
        review["verdict"] = "rework"
        review["commercial_verdict"] = "rework"
        messages = self.messages(review, QA)
        self.assertNotIn("resolution", messages)
        self.assertNotIn("pixel", messages)


# --------------------------------------------------------------------------- #
# Claim surfaces
# --------------------------------------------------------------------------- #


class ClaimSurfaceTests(IntegrityCase):
    """A claim reaches an audience through more than the field it was written in."""

    def test_the_shipped_regression_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_unsupported_spoken_claim.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.tier_b", "$.verdict")

    def test_all_five_surfaces_must_be_covered(self):
        review = self.review()
        review["claim_surfaces"] = [s for s in review["claim_surfaces"] if s["surface"] != "destination_offer"]
        self.assert_semantic(review, QA, "$.claim_surfaces")
        self.assertIn("destination_offer", self.messages(review, QA))

    def test_a_surface_may_not_be_covered_twice(self):
        review = self.review()
        review["claim_surfaces"].append(copy.deepcopy(review["claim_surfaces"][0]))
        self.assert_semantic(review, QA, "$.claim_surfaces")

    def test_an_unchecked_surface_withholds_the_pass(self):
        review = self.review()
        self.surface(review, "ocr_text").update({"checked": False, "method": None})
        self.assert_semantic(review, QA, "$.verdict")

    def test_a_checked_surface_must_say_how(self):
        review = self.review()
        self.surface(review, "prompt")["method"] = None
        self.assert_semantic(review, QA, "$.claim_surfaces[0].method")

    def test_an_unresolved_claim_is_a_blocking_traceability_failure(self):
        review = self.review()
        self.surface(review, "post_production_copy")["unresolved"] = [{
            "text": "guaranteed to hold any load", "category": "guarantee",
            "ledger_ref": None, "note": "No test report was supplied."}]
        self.assert_semantic(review, QA, "$.tier_b", "$.verdict")

    def test_a_resolved_claim_is_not_unresolved(self):
        review = self.review()
        self.surface(review, "spoken_transcript")["unresolved"] = [{
            "text": "folds flat against the wall", "category": "other",
            "ledger_ref": "CL-01", "note": None}]
        self.assert_semantic(review, QA, "$.claim_surfaces[1].unresolved[0].ledger_ref")

    def test_a_justified_not_applicable_surface_is_accepted(self):
        payload = load("contract_qa_report_silent_no_destination_valid.json")
        self.assert_structurally_clean(payload, QA)
        self.assertTrue(self.result(payload, QA)["ok"], self.result(payload, QA)["errors"])

    def test_an_unjustified_not_applicable_surface_is_rejected(self):
        payload = load("contract_qa_report_unjustified_na_surface.json")
        self.assert_structurally_clean(payload, QA)
        self.assert_semantic(payload, QA, "$.claim_surfaces[4].not_applicable_reason")

    def test_a_not_applicable_surface_cannot_also_be_checked(self):
        review = self.review()
        self.surface(review, "destination_offer").update({
            "applicable": False, "not_applicable_reason": "There is no destination.", "checked": True})
        self.assert_semantic(review, QA, "$.claim_surfaces[4].checked")

    def test_the_shipped_scope_contradiction_fixture_fails_on_meaning_alone(self):
        payload = load("contract_qa_report_surface_scope_contradiction.json")
        self.assert_structurally_clean(payload, QA)
        result = self.result(payload, QA)
        applicable_errors = [e for e in result["errors"] if e["path"].endswith(".applicable")]
        self.assertEqual(len(applicable_errors), 5)

    def test_each_surface_applicability_is_cross_checked_against_its_source(self):
        for surface in ("prompt", "ocr_text", "spoken_transcript",
                        "destination_offer", "post_production_copy"):
            with self.subTest(surface=surface):
                review = self.review()
                self.surface(review, surface).update({
                    "applicable": False, "checked": False, "method": None,
                    "not_applicable_reason": "Judged not relevant for this asset."})
                self.assertIn("cannot be out of scope", self.messages(review, QA))

    def test_a_prompt_surface_follows_the_recorded_prompt_state(self):
        payload = load("contract_qa_report_preset_placeable.json")
        self.assertIs(payload["provenance"]["prompt_present"], False)
        self.assertIs(self.surface(payload, "prompt")["applicable"], False)
        self.assertNotIn("$.claim_surfaces[0].applicable", self.semantic_paths(payload, QA))

    def test_an_ocr_surface_applies_even_when_the_sweep_finds_nothing(self):
        review = self.review()
        self.assertEqual(review["ocr_sweep"]["findings"], [])
        self.assertIs(self.surface(review, "ocr_text")["applicable"], True)

    def test_a_surface_cannot_be_applicable_when_its_source_is_absent(self):
        review = self.review()
        review["subject"]["destination_url"] = None
        self.assert_semantic(review, QA, "$.claim_surfaces[4].applicable")
        self.assertIn("its source is absent", self.messages(review, QA))

    def test_a_silent_report_may_scope_out_the_transcript_surface(self):
        payload = load("contract_qa_report_silent_no_destination_valid.json")
        self.assertIs(payload["audio_review"]["applicable"], False)
        self.assertIs(self.surface(payload, "spoken_transcript")["applicable"], False)
        self.assertTrue(self.result(payload, QA)["ok"], self.result(payload, QA)["errors"])

    def test_a_not_applicable_surface_cannot_record_a_method(self):
        review = self.review()
        self.surface(review, "destination_offer").update({
            "applicable": False, "not_applicable_reason": "There is no destination.",
            "checked": False, "method": "Compared against the ledger."})
        self.assert_semantic(review, QA, "$.claim_surfaces[4].method")

    def test_a_not_applicable_surface_cannot_carry_findings(self):
        review = self.review()
        self.surface(review, "destination_offer").update({
            "applicable": False, "not_applicable_reason": "There is no destination.",
            "checked": False,
            "unresolved": [{"text": "half price today", "category": "offer_terms",
                            "ledger_ref": None, "note": None}]})
        self.assert_semantic(review, QA, "$.claim_surfaces[4].unresolved")

    def test_not_applicable_does_not_reduce_the_five_surface_cover(self):
        review = self.review()
        review["claim_surfaces"] = [s for s in review["claim_surfaces"]
                                    if s["surface"] != "post_production_copy"]
        self.assert_semantic(review, QA, "$.claim_surfaces")
        self.assertIn("post_production_copy", self.messages(review, QA))

    def test_the_category_list_is_open(self):
        """Naming the recurring categories must not make them the only possible claims."""
        review = self.review()
        self.surface(review, "prompt")["unresolved"] = [{
            "text": "a claim in a category nobody anticipated", "category": "other",
            "ledger_ref": None, "note": None}]
        self.assert_semantic(review, QA, "$.tier_b")

    def test_every_named_category_is_accepted(self):
        for category in ("review_count", "superlative_or_bestseller", "guarantee",
                         "material_or_weather", "offer_terms", "other"):
            with self.subTest(category=category):
                review = self.review()
                self.surface(review, "prompt")["unresolved"] = [{
                    "text": "a claim with nothing behind it", "category": category,
                    "ledger_ref": None, "note": None}]
                structural = [e for e in self.result(review, QA)["errors"] if e["keyword"] != "semantic"]
                self.assertEqual(structural, [])


# --------------------------------------------------------------------------- #
# Multi-format planning
# --------------------------------------------------------------------------- #


class FormatPlanTests(IntegrityCase):
    """A plan that becomes video-only did so on purpose or by accident; say which."""

    BRIEF = "creative-brief"

    def brief(self) -> dict:
        return copy.deepcopy(load("contract_creative_brief_valid.json"))

    def test_a_period_plan_must_state_its_mix(self):
        brief = self.brief()
        brief["format_plan"]["formats"] = []
        self.assert_semantic(brief, self.BRIEF, "$.format_plan.formats")

    def test_a_video_only_period_plan_must_declare_itself(self):
        brief = self.brief()
        brief["format_plan"]["formats"] = [brief["format_plan"]["formats"][0]]
        self.assert_semantic(brief, self.BRIEF, "$.format_plan.video_only")

    def test_a_video_only_plan_must_justify_the_formats_it_dropped(self):
        brief = self.brief()
        brief["format_plan"].update({
            "formats": [brief["format_plan"]["formats"][0]],
            "video_only": True, "video_only_justification": None})
        self.assert_semantic(brief, self.BRIEF, "$.format_plan.video_only_justification")

    def test_a_declared_video_only_plan_is_accepted_when_justified(self):
        brief = self.brief()
        brief["format_plan"].update({
            "formats": [brief["format_plan"]["formats"][0]],
            "video_only": True,
            "video_only_justification": (
                "Static and catalog are paused this period while the destination is rebuilt, "
                "so no format other than video has a funnel job it can do.")})
        self.assertTrue(self.result(brief, self.BRIEF)["ok"], self.result(brief, self.BRIEF)["errors"])

    def test_a_format_may_not_appear_twice(self):
        brief = self.brief()
        brief["format_plan"]["formats"].append(copy.deepcopy(brief["format_plan"]["formats"][0]))
        self.assert_semantic(brief, self.BRIEF, "$.format_plan.formats")

    def test_a_single_concept_brief_need_not_carry_a_mix(self):
        brief = self.brief()
        brief["format_plan"].update({"scope": "single_concept", "formats": []})
        self.assertTrue(self.result(brief, self.BRIEF)["ok"], self.result(brief, self.BRIEF)["errors"])


# --------------------------------------------------------------------------- #
# Learning provenance and reconciliation
# --------------------------------------------------------------------------- #


class LearningProvenanceTests(IntegrityCase):
    """A comparison is only as good as the identity trail behind it."""

    PLAN = "experiment-plan"
    ENTRY = "learning-entry"

    def plan(self) -> dict:
        return copy.deepcopy(load("contract_experiment_plan_valid.json"))

    def entry(self) -> dict:
        return copy.deepcopy(load("contract_learning_entry_valid.json"))

    def test_an_all_click_rate_can_never_be_the_success_metric(self):
        plan = self.plan()
        plan["measurement"]["all_click_rate_used_as_success"] = True
        self.assert_semantic(plan, self.PLAN, "$.measurement.all_click_rate_used_as_success")

    def test_a_diagnostic_test_reports_outbound_intent(self):
        plan = self.plan()
        plan["measurement"]["outbound_metrics_reported"] = False
        self.assert_semantic(plan, self.PLAN, "$.measurement.outbound_metrics_reported")

    def test_a_diagnostic_test_reports_click_to_page_transfer(self):
        plan = self.plan()
        plan["measurement"]["click_transfer_reported"] = False
        self.assert_semantic(plan, self.PLAN, "$.measurement.click_transfer_reported")

    def test_retention_is_compared_only_at_equal_duration(self):
        plan = self.plan()
        plan["measurement"]["retention_compared_at_equal_duration"] = False
        self.assert_semantic(plan, self.PLAN, "$.measurement.retention_compared_at_equal_duration")

    def test_a_diagnostic_test_needs_an_asset_to_ad_ledger(self):
        plan = self.plan()
        plan["measurement"]["provenance_ledger"]["status"] = "absent"
        self.assert_semantic(plan, self.PLAN, "$.measurement.provenance_ledger.status")

    def test_every_arm_binds_its_asset_lineage(self):
        plan = self.plan()
        plan["arms"][1]["asset_binding"] = None
        self.assert_semantic(plan, self.PLAN, "$.arms[1].asset_binding")

    def test_the_shipped_lineage_fixture_fails_on_meaning_alone(self):
        plan = load("contract_experiment_plan_incomplete_lineage.json")
        structural = [e for e in self.result(plan, self.PLAN)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], structural)
        self.assert_semantic(
            plan, self.PLAN,
            "$.arms[1].asset_binding.non_generated_reason",
            "$.arms[1].asset_binding.derivative_asset_ids",
            "$.arms[1].asset_binding.placements[0].campaign_id",
            "$.arms[1].asset_binding.placements[0].ad_set_id",
            "$.arms[1].asset_binding.placements[0].asset_id_used",
            "$.arms[1].asset_binding.completeness.reviewer",
        )

    def test_a_placement_row_needs_its_campaign_and_ad_set(self):
        for field in ("ad_id", "campaign_id", "ad_set_id"):
            with self.subTest(field=field):
                plan = self.plan()
                plan["arms"][0]["asset_binding"]["placements"][0][field] = None
                self.assert_semantic(
                    plan, self.PLAN, "$.arms[0].asset_binding.placements[0].%s" % field)

    def test_a_master_asset_id_is_required(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["master_asset_id"] = ""
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.master_asset_id")

    def test_an_ungenerated_asset_must_say_why_it_has_no_job_id(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["generation_job_id"] = None
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.non_generated_reason")

    def test_a_non_generated_asset_is_allowed_with_a_stated_reason(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"].update({
            "generation_job_id": None,
            "non_generated_reason": "Shot on camera; this arm carries no generated footage."})
        self.assertTrue(self.result(plan, self.PLAN)["ok"], self.result(plan, self.PLAN)["errors"])

    def test_a_placement_must_name_the_asset_it_ran(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["placements"][0]["asset_id_used"] = None
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.placements[0].asset_id_used")

    def test_a_strict_lineage_must_name_its_ledger(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["ledger_ref"] = None
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.ledger_ref")

    def test_a_placement_must_use_the_master_or_a_recorded_derivative(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["placements"][1]["asset_id_used"] = "ASSET-UNKNOWN"
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.placements[1].asset_id_used")

    def test_a_reused_derivative_must_be_declared(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["derivative_asset_ids"] = []
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.placements[1].asset_id_used")

    def test_the_master_is_not_its_own_derivative(self):
        plan = self.plan()
        binding = plan["arms"][0]["asset_binding"]
        binding["derivative_asset_ids"].append(binding["master_asset_id"])
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.derivative_asset_ids[1]")

    def test_an_ad_id_cannot_appear_twice_in_one_lineage(self):
        plan = self.plan()
        placements = plan["arms"][0]["asset_binding"]["placements"]
        placements[1]["ad_id"] = placements[0]["ad_id"]
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.placements[1].ad_id")

    def test_a_diagnostic_arm_must_record_its_placements(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["placements"] = []
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.placements")

    def test_a_diagnostic_read_needs_a_completeness_assertion(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["completeness"]["asserted_complete"] = False
        self.assert_semantic(plan, self.PLAN, "$.arms[0].asset_binding.completeness.asserted_complete")

    def test_asserting_completeness_needs_a_named_reviewer_and_a_time(self):
        plan = self.plan()
        plan["arms"][0]["asset_binding"]["completeness"].update({"reviewer": None, "reviewed_at": None})
        self.assert_semantic(
            plan, self.PLAN,
            "$.arms[0].asset_binding.completeness.reviewer",
            "$.arms[0].asset_binding.completeness.reviewed_at",
        )

    def test_a_high_confidence_learning_needs_a_binding_on_every_arm(self):
        entry = load("contract_learning_entry_unbound_arms.json")
        structural = [e for e in self.result(entry, self.ENTRY)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], structural)
        self.assert_semantic(entry, self.ENTRY,
                             "$.arms[0].asset_binding", "$.arms[1].asset_binding")

    def test_a_lower_confidence_learning_may_leave_a_binding_absent(self):
        entry = self.entry()
        self.assertNotEqual(entry["confidence"], "high")
        self.assertIsNone(entry["arms"][0].get("asset_binding"))
        self.assertTrue(self.result(entry, self.ENTRY)["ok"], self.result(entry, self.ENTRY)["errors"])

    def test_a_scale_supporting_learning_needs_the_same_lineage(self):
        entry = load("contract_learning_entry_unbound_scale.json")
        structural = [e for e in self.result(entry, self.ENTRY)["errors"] if e["keyword"] != "semantic"]
        self.assertEqual(structural, [], structural)
        self.assertEqual(entry["confidence"], "medium")
        self.assertIs(entry["reconciliation"]["supports_scale_decision"], True)
        self.assert_semantic(entry, self.ENTRY,
                             "$.arms[0].asset_binding", "$.arms[1].asset_binding")
        self.assertIn("a scale decision", self.messages(entry, self.ENTRY))

    def test_scale_support_needs_a_maintained_ledger(self):
        entry = self.entry()
        entry["reconciliation"].update({
            "supports_scale_decision": True, "commerce_platform_reconciled": "reconciled",
            "blended_efficiency_reconciled": "reconciled", "margin_reconciled": "reconciled"})
        entry["provenance"]["ledger_status"] = "absent"
        self.assert_semantic(entry, self.ENTRY, "$.provenance.ledger_status")

    def test_scale_support_needs_an_immutable_comparator(self):
        entry = self.entry()
        entry["reconciliation"].update({
            "supports_scale_decision": True, "commerce_platform_reconciled": "reconciled",
            "blended_efficiency_reconciled": "reconciled", "margin_reconciled": "reconciled"})
        entry["provenance"].update({"comparator_exclusion": "name_matching", "directional_only": True})
        self.assert_semantic(entry, self.ENTRY,
                             "$.provenance.comparator_exclusion", "$.provenance.directional_only")

    def test_reconciled_money_alone_does_not_license_a_scale_decision(self):
        """The totals agreeing says nothing about which creative earned them."""
        entry = self.entry()
        entry["reconciliation"].update({
            "supports_scale_decision": True, "commerce_platform_reconciled": "reconciled",
            "blended_efficiency_reconciled": "reconciled", "margin_reconciled": "reconciled"})
        for arm in entry["arms"]:
            arm["asset_binding"] = None
        self.assertFalse(self.result(entry, self.ENTRY)["ok"])

    def test_a_high_confidence_learning_needs_the_same_lineage(self):
        entry = self.entry()
        entry["confidence"] = "high"
        entry["arms"][0]["asset_binding"] = {
            "generation_job_id": "JOB-A1", "non_generated_reason": None,
            "master_asset_id": "ASSET-A", "derivative_asset_ids": [],
            "placements": [], "ledger_ref": None,
            "completeness": {"asserted_complete": False, "reviewer": None,
                             "reviewed_at": None, "note": None}}
        self.assert_semantic(entry, self.ENTRY, "$.arms[0].asset_binding.placements")

    def test_a_name_matched_comparator_is_directional_only(self):
        plan = self.plan()
        plan["measurement"]["comparator"].update({"exclusion_method": "name_matching", "directional_only": False})
        self.assert_semantic(plan, self.PLAN, "$.measurement.comparator.directional_only")

    def test_an_unverified_exclusion_is_not_a_clean_comparator(self):
        plan = self.plan()
        plan["measurement"]["comparator"]["verified"] = False
        self.assert_semantic(plan, self.PLAN, "$.measurement.comparator.verified")

    def test_scale_cannot_be_decided_while_money_is_unreconciled(self):
        plan = self.plan()
        plan["results"]["decision_class"] = "scale"
        self.assert_semantic(plan, self.PLAN, "$.results.decision_class")

    def test_iterating_is_allowed_while_money_is_unreconciled(self):
        plan = self.plan()
        self.assertEqual(plan["results"]["decision_class"], "iterate")
        self.assertTrue(self.result(plan, self.PLAN)["ok"], self.result(plan, self.PLAN)["errors"])

    def test_scale_is_allowed_once_reconciliation_is_complete(self):
        plan = self.plan()
        plan["results"]["decision_class"] = "scale"
        plan["measurement"]["reconciliation"].update({
            "commerce_platform_reconciled": "reconciled",
            "blended_efficiency_reconciled": "reconciled",
            "margin_reconciled": "reconciled"})
        self.assertTrue(self.result(plan, self.PLAN)["ok"], self.result(plan, self.PLAN)["errors"])

    def test_a_directional_entry_cannot_carry_high_confidence(self):
        entry = self.entry()
        entry["provenance"]["directional_only"] = True
        entry["confidence"] = "high"
        self.assert_semantic(entry, self.ENTRY, "$.confidence")

    def test_a_name_matched_cohort_is_directional_only(self):
        entry = self.entry()
        entry["provenance"].update({"comparator_exclusion": "name_matching", "directional_only": False})
        self.assert_semantic(entry, self.ENTRY, "$.provenance.directional_only")

    def test_an_absent_ledger_forbids_high_confidence(self):
        entry = self.entry()
        entry["provenance"]["ledger_status"] = "absent"
        entry["confidence"] = "high"
        self.assert_semantic(entry, self.ENTRY, "$.confidence")

    def test_a_learning_supports_scale_only_once_money_is_reconciled(self):
        entry = self.entry()
        entry["reconciliation"]["supports_scale_decision"] = True
        self.assert_semantic(entry, self.ENTRY, "$.reconciliation.commerce_platform_reconciled")


# --------------------------------------------------------------------------- #
# What the contract deliberately does not do
# --------------------------------------------------------------------------- #


class WithdrawnRuleTests(IntegrityCase):
    """Rules that were asserted, tested against the evidence, and withdrawn."""

    def test_no_fixed_still_count_is_required(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("MIN_REFERENCE_STILLS", source)
        self.assertNotIn("at least two stills", source.lower())

    def test_no_identity_channel_is_mandatory(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("reference_elements", source)

    def test_no_universal_statistical_threshold_is_encoded(self):
        """Craft gates are deterministic; sufficiency numbers stay preregistered per account."""
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        for forbidden in ("8000", "8_000", "MIN_IMPRESSIONS", "MIN_SPEND", "MIN_PURCHASES",
                          "MIN_OUTBOUND_CLICKS", "MIN_LANDING_PAGE_VIEWS"):
            self.assertNotIn(forbidden, source)

    def test_resolution_rounding_is_not_a_spec_failure(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertNotIn("496", source)
        self.assertNotIn("864", source)

    def test_no_provider_capability_is_encoded_in_an_enforcement_rule(self):
        """Capability stays a runtime fact. Only a declared command-surface pin may name one."""
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        allowed = ("PLATFORM_CLI_PINS", "HIGGSFIELD_PLATFORM", "HIGGSFIELD_PINNED_CLI_VERSION")
        for provider in ("higgsfield", "seedance", "sora", "veo", "runway", "kling", "pika"):
            with self.subTest(provider=provider):
                for number, line in enumerate(source.splitlines(), 1):
                    if provider not in line.lower():
                        continue
                    self.assertTrue(
                        any(token in line for token in allowed) or line.lstrip().startswith("#"),
                        "provider %r named outside the declared pin registry at line %d"
                        % (provider, number))

    def test_the_pin_registry_is_a_surface_pin_not_a_capability_claim(self):
        import re as _re

        from validate_payload import PLATFORM_CLI_PINS

        self.assertEqual(set(PLATFORM_CLI_PINS), {"higgsfield"})
        for value in PLATFORM_CLI_PINS.values():
            self.assertIsNotNone(_re.match(r"^[0-9]+[.][0-9]+[.][0-9]+$", value))

    def test_the_validator_does_not_claim_to_judge_advertising_quality(self):
        source = (SKILL_ROOT / "scripts" / "validate_payload.py").read_text(encoding="utf-8")
        self.assertIn("cannot assess whether a hook works", source)


if __name__ == "__main__":
    unittest.main()
