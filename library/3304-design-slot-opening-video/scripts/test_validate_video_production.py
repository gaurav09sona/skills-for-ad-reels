import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from validate_video_production import validate


STYLE = "Clean glossy fictional jungle-expedition 3D with carved emerald stone and warm gold."
# Fixture values below (duration, ratio, model name) are arbitrary test data;
# the validator does not enforce production defaults (8s dual-ratio seedance2.0mini).
PROMPT_TEXT = (
    f"Bright premium slot-game opening, exactly 6 seconds, 16:9 landscape. {STYLE} "
    "Palette anchored to deep emerald, jade green, warm gold, ruby red, pale leaf.\n\n"
    "One rolling golden idol keeps its carved emerald inlays consistent in every shot.\n\n"
    "[0:00-0:03] The idol rolls through the temple gate and cracks it open.\n\n"
    "[0:03-0:06] The falling gate beams reassemble into the reel frame; the idol lands as the top symbol.\n\n"
    "AUDIO: Bright orchestral game music, stone impacts, mechanical clicks, slot-reel spin-up.\n\n"
    "No dark horror grading, no unrelated white flash, no extra characters, no logos or watermarks. "
    "The falling gate beams must physically become the reel frame of the final slot interface."
)


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def write_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class ValidateVideoProductionTests(unittest.TestCase):
    def build_root(self) -> Path:
        if hasattr(self, "tmp"):
            self.tmp.cleanup()
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)

        self.ref_specs = {
            "logo": "assets/branding/logo.png",
            "frame_reels": "assets/frame/frame-reels.png",
            "bg_base": "assets/backgrounds/base.png",
            "sym_h1": "assets/symbols/sym_h1-base.png",
        }
        all_specs = {**self.ref_specs, "bg_free": "assets/backgrounds/free.png"}
        for checklist_id, rel in all_specs.items():
            write_bytes(root / rel, checklist_id.encode())

        write_json(root / "visual-production/visual-bible.json", {
            "schemaVersion": "2.0",
            "themeId": "jungle-adventure",
            "style": STYLE,
            "palette": ["#064B3B", "#0B7A54", "#E8B832", "#7E1738", "#D6E8C5"],
            "rules": ["The reel frame contains no baked grid."],
            "conceptPaths": {"cover": "concept/theme-concept.json"},
        })
        bible_hash = digest(root / "visual-production/visual-bible.json")

        write_bytes(root / "plan/plan-lock.json", b'{"schemaVersion":"1.0"}')
        lock_hash = digest(root / "plan/plan-lock.json")

        manifest_assets = [
            {"checklistId": cid, "variant": "base", "path": rel,
             "promptId": f"{cid}-base", "sha256": digest(root / rel)}
            for cid, rel in all_specs.items()
        ]
        write_bytes(root / "assets/symbols/sym_h1-pop.png", b"sym_h1_pop")
        manifest_assets.append({
            "checklistId": "sym_h1", "variant": "pop", "path": "assets/symbols/sym_h1-pop.png",
            "promptId": "sym_h1-pop", "sha256": digest(root / "assets/symbols/sym_h1-pop.png"),
        })
        write_json(root / "manifest.json", {
            "schemaVersion": "1.0",
            "planLockHash": lock_hash,
            "visualBibleHash": bible_hash,
            "assets": manifest_assets,
        })
        manifest_hash = digest(root / "manifest.json")
        hashes = {"planLockHash": lock_hash, "visualBibleHash": bible_hash, "manifestHash": manifest_hash}

        write_json(root / "video-production/opening-direction.json", {
            "schemaVersion": "1.0", "themeId": "jungle-adventure", **hashes,
            "event": "A rolling gold idol cracks the temple door and spills onto the reels.",
            "attentionRoute": "idol -> door crack -> falling frame -> playable board",
            "referenceImages": [{"checklistId": cid, "path": rel} for cid, rel in self.ref_specs.items()],
        })
        write_json(root / "video-production/opening-prompts.json", {
            "schemaVersion": "1.0", **hashes,
            "prompts": [{
                "id": "opening-v1", "title": "神像撞門",
                "durationSeconds": 6, "aspectRatio": "16:9",
                "referenceChecklistIds": list(self.ref_specs),
                "compiledPrompt": PROMPT_TEXT,
            }],
        })
        write_bytes(root / "video-production/raw/opening-v1.mp4", b"mp4")
        write_bytes(root / "video-production/videos/jungle-adventure-opening-v1.mp4", b"mp4")
        write_json(root / "video-production/generation-log.json", {
            "schemaVersion": "1.0", **hashes,
            "records": [{
                "promptId": "opening-v1",
                "actualPrompt": PROMPT_TEXT,
                "referenceImages": list(self.ref_specs.values()),
                "tool": "dreamina multimodal2video seedance2.0_vip",
                "submitId": "550e8400-e29b-41d4-a716-446655440000",
                "rawOutput": "video-production/raw/opening-v1.mp4",
                "finalPath": "video-production/videos/jungle-adventure-opening-v1.mp4",
                "regenerated": False,
            }],
        })
        return root

    def tearDown(self) -> None:
        if hasattr(self, "tmp"):
            self.tmp.cleanup()

    def test_accepts_complete_video_production(self):
        self.assertEqual(validate(self.build_root()), [])

    def test_reports_missing_visual_bible(self):
        root = self.build_root()
        (root / "visual-production/visual-bible.json").unlink()
        self.assertIn("missing file: visual-production/visual-bible.json", validate(root))

    def test_reports_bible_field_gap(self):
        root = self.build_root()
        bible = read_json(root / "visual-production/visual-bible.json")
        del bible["style"]
        write_json(root / "visual-production/visual-bible.json", bible)
        self.assertIn("planning-gap: visual bible missing field: style", validate(root))

    def test_reports_bible_hash_mismatch_after_tamper(self):
        root = self.build_root()
        with open(root / "visual-production/visual-bible.json", "ab") as handle:
            handle.write(b" ")
        errors = validate(root)
        self.assertIn("manifest visualBibleHash mismatch", errors)
        self.assertIn("opening-prompts.json visualBibleHash mismatch", errors)

    def test_reports_manifest_plan_lock_mismatch(self):
        root = self.build_root()
        manifest = read_json(root / "manifest.json")
        manifest["planLockHash"] = "0" * 64
        write_json(root / "manifest.json", manifest)
        self.assertIn("manifest planLockHash mismatch", validate(root))

    def test_reports_missing_manifest_asset_file(self):
        root = self.build_root()
        (root / "assets/backgrounds/free.png").unlink()
        self.assertIn("manifest missing asset file: assets/backgrounds/free.png", validate(root))

    def test_reports_wrong_video_schema_version(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-prompts.json")
        doc["schemaVersion"] = "2.0"
        write_json(root / "video-production/opening-prompts.json", doc)
        self.assertIn("opening-prompts.json schemaVersion must be 1.0", validate(root))

    def test_reports_missing_final_video(self):
        root = self.build_root()
        (root / "video-production/videos/jungle-adventure-opening-v1.mp4").unlink()
        self.assertIn(
            "generation-log missing final video: video-production/videos/jungle-adventure-opening-v1.mp4",
            validate(root),
        )

    def test_reports_unknown_reference_checklist_id(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-prompts.json")
        doc["prompts"][0]["referenceChecklistIds"].append("sym_ghost")
        write_json(root / "video-production/opening-prompts.json", doc)
        errors = validate(root)
        self.assertTrue(any("unknown checklistId: sym_ghost" in error for error in errors))

    def test_reports_reference_bytes_mismatch(self):
        root = self.build_root()
        write_bytes(root / "assets/branding/logo.png", b"replaced")
        errors = validate(root)
        self.assertTrue(any("reference bytes mismatch" in error and "logo.png" in error for error in errors))

    def test_reports_prompt_missing_style_sentence(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-prompts.json")
        doc["prompts"][0]["compiledPrompt"] = "Bright opening without the bible sentence.\n\nAUDIO: music."
        write_json(root / "video-production/opening-prompts.json", doc)
        self.assertIn(
            "opening-prompts first paragraph must contain the visual bible style sentence verbatim: opening-v1",
            validate(root),
        )

    def test_reports_missing_audio_paragraph(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-prompts.json")
        doc["prompts"][0]["compiledPrompt"] = f"Opening. {STYLE}\n\n[0:00-0:06] event."
        write_json(root / "video-production/opening-prompts.json", doc)
        self.assertIn("opening-prompts compiledPrompt missing AUDIO paragraph: opening-v1", validate(root))

    def test_reports_actual_prompt_divergence(self):
        root = self.build_root()
        doc = read_json(root / "video-production/generation-log.json")
        doc["records"][0]["actualPrompt"] = PROMPT_TEXT + " improvised extra."
        write_json(root / "video-production/generation-log.json", doc)
        self.assertIn("generation-log actualPrompt differs from compiledPrompt: opening-v1", validate(root))

    def test_reports_unknown_prompt_id_in_log(self):
        root = self.build_root()
        doc = read_json(root / "video-production/generation-log.json")
        doc["records"][0]["promptId"] = "opening-v9"
        write_json(root / "video-production/generation-log.json", doc)
        self.assertIn("generation-log references unknown promptId: opening-v9", validate(root))

    def test_reports_reference_not_recorded_in_direction(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-direction.json")
        doc["referenceImages"] = [ref for ref in doc["referenceImages"] if ref["checklistId"] != "sym_h1"]
        write_json(root / "video-production/opening-direction.json", doc)
        errors = validate(root)
        self.assertIn("opening-prompts reference not recorded in opening-direction: sym_h1 (opening-v1)", errors)
        self.assertIn(
            "generation-log reference not recorded in opening-direction: assets/symbols/sym_h1-base.png",
            errors,
        )

    def test_reports_null_reference_images_without_crash(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-direction.json")
        doc["referenceImages"] = None
        write_json(root / "video-production/opening-direction.json", doc)
        self.assertIn("opening-direction referenceImages must be a non-empty list", validate(root))

    def test_reports_empty_prompts_and_records(self):
        root = self.build_root()
        prompts = read_json(root / "video-production/opening-prompts.json")
        prompts["prompts"] = []
        write_json(root / "video-production/opening-prompts.json", prompts)
        log = read_json(root / "video-production/generation-log.json")
        log["records"] = []
        write_json(root / "video-production/generation-log.json", log)
        errors = validate(root)
        self.assertIn("opening-prompts prompts must be a non-empty list", errors)
        self.assertIn("generation-log records must be a non-empty list", errors)

    def test_reports_empty_title_and_aspect_ratio(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-prompts.json")
        doc["prompts"][0]["title"] = ""
        doc["prompts"][0]["aspectRatio"] = ""
        write_json(root / "video-production/opening-prompts.json", doc)
        errors = validate(root)
        self.assertIn("opening-prompts title is empty: opening-v1", errors)
        self.assertIn("opening-prompts aspectRatio is empty: opening-v1", errors)

    def test_reports_missing_provenance_fields(self):
        root = self.build_root()
        doc = read_json(root / "video-production/generation-log.json")
        del doc["records"][0]["tool"]
        del doc["records"][0]["submitId"]
        doc["records"][0]["regenerated"] = "no"
        write_json(root / "video-production/generation-log.json", doc)
        errors = validate(root)
        self.assertIn("generation-log tool is empty: opening-v1", errors)
        self.assertIn("generation-log submitId is empty: opening-v1", errors)
        self.assertIn("generation-log regenerated must be a boolean: opening-v1", errors)

    def test_reports_log_reference_set_mismatch_with_prompt(self):
        root = self.build_root()
        doc = read_json(root / "video-production/generation-log.json")
        doc["records"][0]["referenceImages"] = [
            path for path in doc["records"][0]["referenceImages"] if "backgrounds" not in path
        ]
        write_json(root / "video-production/generation-log.json", doc)
        self.assertIn(
            "generation-log reference images do not match prompt referenceChecklistIds: opening-v1",
            validate(root),
        )

    def test_reports_malformed_prompt_id_and_reference_entry_without_crash(self):
        root = self.build_root()
        doc = read_json(root / "video-production/generation-log.json")
        doc["records"][0]["promptId"] = ["opening-v1"]
        doc["records"][0]["referenceImages"].append({"path": 1})
        write_json(root / "video-production/generation-log.json", doc)
        errors = validate(root)
        self.assertIn("generation-log promptId malformed", errors)
        self.assertIn("generation-log referenceImages entry malformed", errors)

    def test_reports_direction_reference_unused_by_prompts(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-direction.json")
        doc["referenceImages"].append({"checklistId": "bg_free", "path": "assets/backgrounds/free.png"})
        write_json(root / "video-production/opening-direction.json", doc)
        self.assertIn(
            "opening-direction referenceImages do not match the union of prompt referenceChecklistIds",
            validate(root),
        )

    def test_reports_direction_extra_variant_path_of_same_id(self):
        root = self.build_root()
        doc = read_json(root / "video-production/opening-direction.json")
        doc["referenceImages"].append({"checklistId": "sym_h1", "path": "assets/symbols/sym_h1-pop.png"})
        write_json(root / "video-production/opening-direction.json", doc)
        self.assertIn(
            "opening-direction referenceImages do not match the union of generation-log reference images",
            validate(root),
        )

    def test_reports_prompt_without_generation_log_record(self):
        root = self.build_root()
        prompts = read_json(root / "video-production/opening-prompts.json")
        prompts["prompts"].append({
            "id": "opening-v2",
            "title": "神像撞門 v2",
            "durationSeconds": 6,
            "aspectRatio": "16:9",
            "referenceChecklistIds": list(self.ref_specs),
            "compiledPrompt": PROMPT_TEXT,
        })
        write_json(root / "video-production/opening-prompts.json", prompts)
        self.assertIn("generation-log missing record for promptId: opening-v2", validate(root))


if __name__ == "__main__":
    unittest.main()
