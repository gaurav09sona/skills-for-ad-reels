"""Regressions reproduced by the independent 2026-09-01 refute-first review.

The mutations are fully resealed. Passing one therefore means the semantic
contract has a real bypass; a stale package hash cannot be the reason it fails.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "evals" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import validate_payload as vp  # noqa: E402


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def reseal(package: dict) -> dict:
    prompt = package["generation_prompt"]
    prompt["rendered_prompt"] = vp.render_prompt_blocks(prompt["prompt_blocks"])
    request = package["exact_client_request"]
    request["submitted_prompt"] = prompt["rendered_prompt"]
    request["submitted_prompt_sha256"] = vp.sha256_text(prompt["rendered_prompt"])
    request["runtime_parameters"] = copy.deepcopy(package["adapter"]["settings"]["provider_parameters"])
    request["argv"] = vp.build_argv(package)
    request["request_digest"] = vp.request_digest(request["argv"])
    hold = package.get("action_complexity", {}).get("proof_hold")
    if isinstance(hold, dict) and hold.get("applicable") is True:
        settings = package["adapter"]["settings"]
        hold["scoped_model"] = package["adapter"]["model_choice"]["model_name"]
        hold["scoped_settings"] = vp.canonical_settings(settings)
        hold["scoped_settings_sha256"] = vp.settings_digest(settings)
    package["execution_approval"]["package_hash"] = vp.canonical_package_hash(package)
    return package


def messages(payload: dict, contract: str) -> str:
    return " ".join(
        row["message"] for row in vp.validate_payload(payload, contract)["errors"]
        if row["keyword"] == "semantic"
    ).lower()


class ExecutedRequestBindingTests(unittest.TestCase):
    def package(self) -> dict:
        return copy.deepcopy(load("contract_production_package_valid.json"))

    def parameter(self, package: dict, name: str) -> dict:
        return next(row for row in package["adapter"]["settings"]["provider_parameters"] if row["name"] == name)

    def test_disabled_prompt_enhancement_cannot_execute_as_enabled(self):
        package = self.package()
        self.parameter(package, "enhance_prompt")["value"] = True
        reseal(package)
        self.assertFalse(vp.validate_payload(package, "production-package")["ok"])
        self.assertIn("prompt enhancement", messages(package, "production-package"))

    def test_disabled_prompt_enhancement_cannot_disappear_into_a_provider_default(self):
        package = self.package()
        package["adapter"]["settings"]["provider_parameters"] = [
            row for row in package["adapter"]["settings"]["provider_parameters"]
            if row["name"] != "enhance_prompt"
        ]
        reseal(package)
        self.assertFalse(vp.validate_payload(package, "production-package")["ok"])
        self.assertIn("prompt enhancement", messages(package, "production-package"))

    def test_generated_spoken_track_cannot_execute_with_audio_disabled(self):
        package = self.package()
        self.parameter(package, "generate_audio")["value"] = False
        reseal(package)
        self.assertFalse(vp.validate_payload(package, "production-package")["ok"])
        self.assertIn("generated audio", messages(package, "production-package"))

    def test_serialized_asset_id_must_equal_the_manifest_binding(self):
        package = self.package()
        rows = package["exact_client_request"]["serialized_media_roles"]
        rows[0]["provider_asset_id"], rows[2]["provider_asset_id"] = (
            rows[2]["provider_asset_id"], rows[0]["provider_asset_id"]
        )
        reseal(package)
        self.assertFalse(vp.validate_payload(package, "production-package")["ok"])
        self.assertIn("manifest binding", messages(package, "production-package"))

    def test_every_quoted_copy_span_in_the_prompt_is_ledgered(self):
        package = self.package()
        audio = next(row for row in package["generation_prompt"]["prompt_blocks"] if row["block"] == "audio")
        audio["text"] += ' Line extra: "Unapproved outcome claim."'
        reseal(package)
        self.assertFalse(vp.validate_payload(package, "production-package")["ok"])
        self.assertIn("unaccounted quoted copy", messages(package, "production-package"))

    def test_every_prompt_block_is_in_the_instruction_audit(self):
        package = self.package()
        extra = copy.deepcopy(package["generation_prompt"]["prompt_blocks"][-1])
        extra.update({
            "block_id": "B99", "order": len(package["generation_prompt"]["prompt_blocks"]) + 1,
            "text": "Injected instruction.", "shot_id": None,
            "seconds_from": None, "seconds_to": None,
        })
        package["generation_prompt"]["prompt_blocks"].append(extra)
        reseal(package)
        self.assertFalse(vp.validate_payload(package, "production-package")["ok"])
        self.assertIn("instruction audit", messages(package, "production-package"))


class DiagnosisGateTests(unittest.TestCase):
    def test_multiple_computed_open_triggers_forbid_directional_verdict(self):
        payload = load("contract_diagnosis_valid.json")
        creative = payload["entities"][0]["creative"]
        creative.update({
            "binding_verification": "verified",
            "creative_ids": ["creative-synthetic-1"],
            "asset_ids": ["asset-synthetic-1"],
            "automated_creative_features": "inactive",
            "binding_notes": "Synthetic immutable binding ledger checked by reviewer.",
        })
        payload["verdicts"][0].update({
            "verdict": "scale_candidate", "confidence": "high", "next_evidence": None,
        })
        result = vp.validate_payload(payload, "diagnosis")
        self.assertFalse(result["ok"])
        self.assertIn("open downgrade triggers", messages(payload, "diagnosis"))

    def test_verified_binding_requires_real_ids_and_artifact_evidence(self):
        payload = load("contract_diagnosis_valid.json")
        payload["entities"][0]["creative"].update({
            "binding_verification": "verified", "creative_ids": [], "asset_ids": [],
            "automated_creative_features": "unknown", "binding_notes": None,
        })
        result = vp.validate_payload(payload, "diagnosis")
        self.assertFalse(result["ok"])
        self.assertIn("verified creative binding", messages(payload, "diagnosis"))


class CommercialAcceptanceTests(unittest.TestCase):
    def test_model_only_unevidenced_commercial_pass_is_rejected(self):
        payload = load("contract_qa_report_generated_video_valid.json")
        for row in payload["commercial_creative"]:
            row.update({"judge": "model", "evidence": None, "judged_by": None, "judged_at": None})
        result = vp.validate_payload(payload, "qa-report")
        self.assertFalse(result["ok"])
        joined = messages(payload, "qa-report")
        self.assertIn("human", joined)
        self.assertIn("evidence", joined)


if __name__ == "__main__":
    unittest.main()
