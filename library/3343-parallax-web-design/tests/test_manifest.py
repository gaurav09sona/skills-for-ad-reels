"""Tests for scripts/manifest.py and media_probe.py — manifest generation,
hashing, frame validation, byte budgets, atomicity, determinism."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import REPO, make_fake_mp4, make_frames, make_png

import manifest as manifest_mod
import media_probe
from manifest import (
    ManifestError,
    build_manifest,
    build_profile_entry,
    collect_profile_frames,
    enforce_byte_budget,
    load_and_validate,
    sha256_file,
    write_manifest_atomic,
)


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)


class TestHashing(TempDirTest):
    def test_sha256_file_matches_hashlib(self):
        p = self.tmp / "x.bin"
        p.write_bytes(b"parallax" * 1000)
        self.assertEqual(sha256_file(p), hashlib.sha256(b"parallax" * 1000).hexdigest())


class TestImageSize(TempDirTest):
    def test_png_dimensions(self):
        p = make_png(self.tmp / "a.png", 64, 36)
        self.assertEqual(media_probe.image_size(p), (64, 36))

    def test_unknown_format_returns_none(self):
        p = self.tmp / "a.bin"
        p.write_bytes(b"\x00" * 64)
        self.assertIsNone(media_probe.image_size(p))


class TestVideoValidation(TempDirTest):
    def test_valid_mp4_header_accepted(self):
        v = make_fake_mp4(self.tmp / "v.mp4")
        media_probe.validate_video_input(v)  # should not raise

    def test_empty_file_rejected(self):
        v = self.tmp / "v.mp4"
        v.write_bytes(b"")
        with self.assertRaises(media_probe.MediaValidationError):
            media_probe.validate_video_input(v)

    def test_wrong_magic_rejected(self):
        v = self.tmp / "v.mp4"
        v.write_bytes(b"MZ" + b"\x00" * 100)  # exe-looking, mp4 extension
        with self.assertRaises(media_probe.MediaValidationError):
            media_probe.validate_video_input(v)

    def test_oversize_rejected(self):
        v = make_fake_mp4(self.tmp / "v.mp4", size=2048)
        with self.assertRaises(media_probe.MediaValidationError):
            media_probe.validate_video_input(v, max_bytes=1024)


class TestFrameCollection(TempDirTest):
    def test_valid_frames(self):
        d = self.tmp / "frames"
        make_frames(d, 5)
        frames = collect_profile_frames(d, 5, "png", expected_width=32, expected_height=18)
        self.assertEqual(len(frames), 5)
        self.assertEqual(frames[0]["file"], "frame_0001.png")
        self.assertEqual(len(frames[0]["sha256"]), 64)

    def test_missing_frame(self):
        d = self.tmp / "frames"
        make_frames(d, 5)
        (d / "frame_0003.png").unlink()
        with self.assertRaisesRegex(ManifestError, "missing"):
            collect_profile_frames(d, 5, "png")

    def test_incorrect_numbering(self):
        d = self.tmp / "frames"
        make_frames(d, 5)
        make_png(d / "frame_0099.png", 32, 18)
        with self.assertRaisesRegex(ManifestError, "numbering"):
            collect_profile_frames(d, 5, "png")

    def test_inconsistent_dimensions(self):
        d = self.tmp / "frames"
        make_frames(d, 4)
        make_png(d / "frame_0005.png", 64, 36)
        with self.assertRaisesRegex(ManifestError, "[Ii]nconsistent|width"):
            collect_profile_frames(d, 5, "png")

    def test_wrong_expected_width(self):
        d = self.tmp / "frames"
        make_frames(d, 3, width=32)
        with self.assertRaisesRegex(ManifestError, "width"):
            collect_profile_frames(d, 3, "png", expected_width=1920)


class TestByteBudget(unittest.TestCase):
    def test_within_budget(self):
        enforce_byte_budget(100, 200)  # no raise
        enforce_byte_budget(100, None)

    def test_over_budget(self):
        with self.assertRaisesRegex(ManifestError, "budget"):
            enforce_byte_budget(300, 200)


def _build_valid_manifest(tmp: Path) -> dict:
    source = make_fake_mp4(tmp / "video.mp4")
    frames_dir = tmp / "public" / "frames" / "desktop"
    make_frames(frames_dir, 6, width=32, height=18)
    poster = make_png(tmp / "public" / "frames" / "poster.png", 32, 18)
    entry = build_profile_entry(
        "desktop", frames_dir, "desktop",
        viewport_class="desktop", width=32, height=18,
        fmt="png", quality=82, frame_count=6, fallback_profile=None,
    )
    return build_manifest(
        source_path=source,
        source_info={"durationSeconds": 4.0, "width": 320, "height": 180},
        polish="quick", frame_count=6,
        poster_rel="poster.png", poster_bytes=poster.stat().st_size,
        poster_source_frame=1,
        extraction={"format": "png", "quality": 82, "ffmpegVersion": "7.1-test"},
        profiles={"desktop": entry},
    )


class TestManifestGeneration(TempDirTest):
    def test_valid_manifest_roundtrip(self):
        m = _build_valid_manifest(self.tmp)
        dest = self.tmp / "public" / "frames" / "sequence-manifest.json"
        write_manifest_atomic(m, dest)
        loaded = load_and_validate(dest)
        self.assertEqual(loaded["schemaVersion"], 1)
        self.assertEqual(loaded["profiles"]["desktop"]["frameCount"], 6)
        self.assertEqual(loaded["profiles"]["desktop"]["aspectRatio"], "16:9")
        self.assertEqual(len(loaded["source"]["sha256"]), 64)
        self.assertGreater(loaded["totalBytes"], 0)
        self.assertEqual(loaded["profiles"]["desktop"]["decodedBytesApprox"], 6 * 32 * 18 * 4)

    def test_invalid_manifest_writes_nothing(self):
        m = _build_valid_manifest(self.tmp)
        del m["source"]  # break schema
        dest = self.tmp / "out" / "sequence-manifest.json"
        with self.assertRaises(ManifestError):
            write_manifest_atomic(m, dest)
        self.assertFalse(dest.exists())
        if dest.parent.exists():
            self.assertEqual([p for p in dest.parent.iterdir()], [], "no temp files left behind")

    def test_deterministic_output(self):
        os.environ["SOURCE_DATE_EPOCH"] = "1700000000"
        try:
            m1 = _build_valid_manifest(self.tmp)
            d2 = self.tmp / "again"
            d2.mkdir()
            m2 = _build_valid_manifest(d2)
        finally:
            del os.environ["SOURCE_DATE_EPOCH"]
        s1 = json.dumps(m1, sort_keys=True)
        s2 = json.dumps(m2, sort_keys=True)
        self.assertEqual(s1, s2, "same source + config must produce identical manifests")

    def test_schema_validator_rejects_bad_types(self):
        m = _build_valid_manifest(self.tmp)
        m["frameCount"] = "six"
        errors = manifest_mod.validate_against_schema(
            m, json.loads(manifest_mod.SCHEMA_PATH.read_text(encoding="utf-8")))
        self.assertTrue(any("frameCount" in e for e in errors))


class TestBackwardCompatibleCLI(unittest.TestCase):
    """Documented invocations keep working."""

    def _help(self, script: str) -> str:
        result = subprocess.run(
            [sys.executable, str(REPO / "scripts" / script), "--help"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_start_help(self):
        out = self._help("start.py")
        for flag in ("--output", "--polish", "--manifest" if False else "--profile",
                     "--poster-frame", "--max-output-bytes", "--contact-sheet",
                     "--force", "--dry-run"):
            self.assertIn(flag, out)
        for tier in ("quick", "standard", "polished", "wow"):
            self.assertIn(tier, out)

    def test_extract_frames_help(self):
        out = self._help("extract_frames.py")
        for flag in ("--count", "--width", "--height", "--format", "--quality"):
            self.assertIn(flag, out)

    def test_optimize_frames_help(self):
        out = self._help("optimize_frames.py")
        for flag in ("--width", "--height", "--format", "--quality"):
            self.assertIn(flag, out)

    def test_start_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            video = make_fake_mp4(tmp_path / "v.mp4")
            out = tmp_path / "out"
            result = subprocess.run(
                [sys.executable, str(REPO / "scripts" / "start.py"), str(video),
                 "--output", str(out), "--dry-run"],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(out.exists(), "dry run must not create output")


if __name__ == "__main__":
    unittest.main()
