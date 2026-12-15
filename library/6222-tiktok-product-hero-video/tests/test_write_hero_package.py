from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


SCRIPT_PATH = Path(__file__).parents[1] / "scripts" / "write_hero_package.py"
SPEC = importlib.util.spec_from_file_location("write_hero_package", SCRIPT_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class HeroPackageTests(unittest.TestCase):
    def test_rejects_timestamp_path_traversal(self) -> None:
        with self.assertRaisesRegex(ValueError, "YYYYMMDD-HHMMSS"):
            MODULE.require_timestamp("../../../escaped")

    def test_rejects_non_image_asset(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            text_file = Path(temporary_directory) / "secret.txt"
            text_file.write_text("not an image", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "must be a PNG"):
                MODULE.require_image_path(str(text_file), "hero_image_path")

    def test_manifest_uses_relative_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            product_image = root / "product.png"
            hero_image = root / "hero.png"
            minimal_png = b"\x89PNG\r\n\x1a\n"
            product_image.write_bytes(minimal_png)
            hero_image.write_bytes(minimal_png)

            payload = {
                "product_name": "Test Product",
                "analysis_content": "Analysis",
                "hook_content": "This product makes the everyday routine much easier.",
                "hero_prompt_content": "Hero prompt",
                "motion_prompt_content": "Motion prompt",
                "audio_direction_content": "Audio direction",
                "product_image_paths": [str(product_image)],
                "hero_image_path": str(hero_image),
                "interaction_mode": "held_in_hand",
                "interaction_action": "raise the product slightly",
                "dialogue_language": "English",
                "accent": "neutral international English",
                "voice_profile": "warm and conversational",
                "hero_qc_content": "Attempt 1: ACCEPTED",
                "hero_attempt_count": 1,
            }
            input_json = root / "input.json"
            input_json.write_text(json.dumps(payload), encoding="utf-8")

            arguments = [
                str(SCRIPT_PATH),
                str(input_json),
                "--project-root",
                str(root),
                "--timestamp",
                "20260718-120000",
            ]
            with patch.object(sys, "argv", arguments), redirect_stdout(io.StringIO()):
                self.assertEqual(MODULE.main(), 0)

            manifest_path = (
                root
                / "prompt-outputs"
                / "test-product-hero-20260718-120000"
                / "manifest.json"
            )
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertFalse(Path(manifest["output_dir"]).is_absolute())
            self.assertFalse(Path(manifest["hero_image"]).is_absolute())
            self.assertTrue(
                all(not Path(path).is_absolute() for path in manifest["files"].values())
            )


if __name__ == "__main__":
    unittest.main()
