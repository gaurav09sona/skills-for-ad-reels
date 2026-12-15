"""asset_probe must measure what it can, refuse to invent the rest, and change nothing."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_ROOT / "scripts" / "asset_probe.py"
FIXTURES = SKILL_ROOT / "evals" / "fixtures"
PNG = FIXTURES / "synthetic_square.png"
VIDEO = FIXTURES / "synthetic_vertical_video.mp4"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import asset_probe  # noqa: E402

FFPROBE_PRESENT = shutil.which("ffprobe") is not None


def run(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        cwd=str(SKILL_ROOT),
        check=False,
    )


class ImageTests(unittest.TestCase):
    def test_png_dimensions_are_parsed_without_external_tools(self):
        asset = asset_probe.probe([str(PNG)])["assets"][0]
        self.assertTrue(asset["exists"])
        self.assertIsNone(asset["error"])
        self.assertEqual(asset["container"], "png")
        self.assertEqual(asset["media_type"], "image")
        self.assertEqual((asset["width"], asset["height"]), (64, 64))
        self.assertEqual(asset["aspect_ratio"], "1:1")
        self.assertEqual(asset["measurement_source"], "header_parse")
        self.assertFalse(asset["has_audio"])
        self.assertEqual(asset["unknown_fields"], [])
        self.assertEqual(len(asset["sha256"]), 64)

    def test_aspect_ratio_is_reduced(self):
        self.assertEqual(asset_probe.reduced_ratio(1080, 1920), "9:16")
        self.assertEqual(asset_probe.reduced_ratio(1200, 1500), "4:5")
        self.assertIsNone(asset_probe.reduced_ratio(None, 100))
        self.assertIsNone(asset_probe.reduced_ratio(0, 0))

    def test_truncated_image_reports_a_reason_instead_of_a_guess(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 4)
            asset = asset_probe.probe([str(path)])["assets"][0]
        self.assertIsNone(asset["width"])
        self.assertIsNone(asset["height"])
        reasons = {entry["field"]: entry["reason"] for entry in asset["unknown_fields"]}
        self.assertEqual(reasons.get("width"), "png_header_unreadable")


@unittest.skipUnless(FFPROBE_PRESENT, "ffprobe is not installed on this machine")
class VideoTests(unittest.TestCase):
    def test_video_facts_come_from_ffprobe(self):
        asset = asset_probe.probe([str(VIDEO)])["assets"][0]
        self.assertIsNone(asset["error"])
        self.assertEqual(asset["media_type"], "video")
        self.assertEqual(asset["measurement_source"], "ffprobe")
        self.assertEqual((asset["width"], asset["height"]), (90, 160))
        self.assertEqual(asset["aspect_ratio"], "9:16")
        self.assertTrue(asset["has_audio"])
        self.assertEqual(asset["video_stream_count"], 1)
        self.assertEqual(asset["audio_stream_count"], 1)
        self.assertIsNotNone(asset["duration_seconds"])
        self.assertGreater(asset["duration_seconds"], 0)
        self.assertIsNotNone(asset["frame_rate"])


class MissingToolTests(unittest.TestCase):
    def test_video_without_ffprobe_reports_unknowns_not_estimates(self):
        original = asset_probe.shutil.which
        asset_probe.shutil.which = lambda name: None
        try:
            result = asset_probe.probe([str(VIDEO)])
        finally:
            asset_probe.shutil.which = original
        self.assertFalse(result["tool"]["ffprobe_available"])
        asset = result["assets"][0]
        self.assertEqual(asset["media_type"], "video")
        self.assertIsNone(asset["width"])
        self.assertIsNone(asset["duration_seconds"])
        self.assertIsNone(asset["has_audio"])
        reasons = {entry["reason"] for entry in asset["unknown_fields"]}
        self.assertEqual(reasons, {"ffprobe_not_available"})
        self.assertEqual(asset["measurement_source"], "unavailable")


class ErrorPathTests(unittest.TestCase):
    def test_missing_file_is_an_error_not_a_zero(self):
        asset = asset_probe.probe([str(FIXTURES / "not-here.png")])["assets"][0]
        self.assertFalse(asset["exists"])
        self.assertEqual(asset["error"]["code"], "not_found")
        self.assertIsNone(asset["size_bytes"])

    def test_directory_is_rejected(self):
        asset = asset_probe.probe([str(FIXTURES)])["assets"][0]
        self.assertEqual(asset["error"]["code"], "is_directory")

    def test_empty_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.png"
            path.write_bytes(b"")
            asset = asset_probe.probe([str(path)])["assets"][0]
        self.assertEqual(asset["error"]["code"], "empty_file")

    def test_unsupported_container_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "notes.txt"
            path.write_text("not a creative asset", encoding="utf-8")
            asset = asset_probe.probe([str(path)])["assets"][0]
        self.assertEqual(asset["error"]["code"], "unsupported_type")
        self.assertEqual(asset["media_type"], "unknown")

    def test_cli_exit_codes(self):
        self.assertEqual(run([str(PNG)]).returncode, 0)
        self.assertEqual(run([str(FIXTURES / "not-here.png")]).returncode, 1)
        self.assertEqual(run([]).returncode, 2)


class JudgmentBoundaryTests(unittest.TestCase):
    def test_every_asset_declares_what_the_tool_cannot_judge(self):
        result = asset_probe.probe([str(PNG), str(FIXTURES / "not-here.png")])
        for asset in result["assets"]:
            self.assertIn("safe_area_compliance", asset["not_determined"])
            self.assertIn("policy_compliance", asset["not_determined"])
            self.assertIn("product_fidelity", asset["not_determined"])
        self.assertIn("text_legibility", result["not_determined_by_this_tool"])

    def test_output_contains_no_verdict_fields(self):
        blob = json.dumps(asset_probe.probe([str(PNG)])).lower()
        for forbidden in ('"compliant"', '"approved"', '"passes"', '"safe_area_ok"', '"policy_ok"'):
            self.assertNotIn(forbidden, blob)

    def test_probing_does_not_modify_the_asset(self):
        before = (PNG.stat().st_size, PNG.stat().st_mtime_ns, PNG.read_bytes())
        asset_probe.probe([str(PNG)])
        after = (PNG.stat().st_size, PNG.stat().st_mtime_ns, PNG.read_bytes())
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
