"""Tests for scripts/install_ffmpeg.py — pinned artifacts, checksum
verification, safe extraction, atomic install, cleanup on failure."""

from __future__ import annotations

import hashlib
import io
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from helpers import REPO  # noqa: F401  (sets sys.path)

import install_ffmpeg
from install_ffmpeg import (
    InstallError,
    PINNED_ARTIFACTS,
    _run,
    download_verified,
    pinned_artifact,
    resolve_existing,
    safe_extract,
    sha256_file,
    verify,
)

BIN_NAME = "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg"


def make_zip(path: Path, entries: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    return path


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)


class TestPins(unittest.TestCase):
    def test_all_pins_have_committed_sha256(self):
        for key, entry in PINNED_ARTIFACTS.items():
            self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$", f"bad sha for {key}")
            self.assertTrue(entry["asset"].startswith("ffmpeg-"), f"bad asset for {key}")

    def test_pinned_urls_are_https(self):
        art = pinned_artifact()
        if art is not None:
            self.assertTrue(art["url"].startswith("https://"))


class TestDownloadVerified(TempDirTest):
    def _serve(self, payload: bytes):
        class FakeResponse(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False
        return mock.patch.object(install_ffmpeg.urllib.request, "urlopen",
                                 return_value=FakeResponse(payload))

    def test_valid_checksum_accepted(self):
        payload = b"archive-bytes" * 100
        digest = hashlib.sha256(payload).hexdigest()
        with self._serve(payload):
            out = download_verified("https://example.com/f.zip", digest, self.tmp)
        self.assertEqual(out.read_bytes(), payload)

    def test_invalid_checksum_rejected_and_cleaned(self):
        with self._serve(b"tampered"):
            with self.assertRaisesRegex(InstallError, "checksum mismatch"):
                download_verified("https://example.com/f.zip", "0" * 64, self.tmp)
        self.assertEqual(list(self.tmp.glob("*.part")), [], "temp download must be removed")

    def test_truncated_download_detected(self):
        full = b"full-archive-contents"
        digest = hashlib.sha256(full).hexdigest()
        with self._serve(full[:5]):  # truncation -> checksum mismatch
            with self.assertRaisesRegex(InstallError, "checksum mismatch"):
                download_verified("https://example.com/f.zip", digest, self.tmp)

    def test_http_refused(self):
        with self.assertRaisesRegex(InstallError, "non-HTTPS"):
            download_verified("http://example.com/f.zip", "0" * 64, self.tmp)


class TestSafeExtract(TempDirTest):
    def test_normal_archive_extracts(self):
        z = make_zip(self.tmp / "ok.zip", {"ffmpeg/bin/" + BIN_NAME: b"stub"})
        safe_extract(z, self.tmp / "out")
        self.assertTrue((self.tmp / "out" / "ffmpeg" / "bin" / BIN_NAME).exists())

    def test_path_traversal_rejected(self):
        z = make_zip(self.tmp / "evil.zip", {"../evil.txt": b"x"})
        with self.assertRaisesRegex(InstallError, "traversal"):
            safe_extract(z, self.tmp / "out")
        self.assertFalse((self.tmp / "evil.txt").exists())

    def test_absolute_path_rejected(self):
        z = self.tmp / "abs.zip"
        with zipfile.ZipFile(z, "w") as zf:
            info = zipfile.ZipInfo("/etc/passwd")
            zf.writestr(info, b"x")
        with self.assertRaisesRegex(InstallError, "absolute"):
            safe_extract(z, self.tmp / "out")

    def test_file_count_limit(self):
        z = make_zip(self.tmp / "many.zip", {f"f{i}.txt": b"x" for i in range(20)})
        with mock.patch.object(install_ffmpeg, "MAX_EXTRACT_FILES", 5):
            with self.assertRaisesRegex(InstallError, "members"):
                safe_extract(z, self.tmp / "out")

    def test_expanded_size_limit(self):
        z = make_zip(self.tmp / "big.zip", {"big.bin": b"\x00" * 4096})
        with mock.patch.object(install_ffmpeg, "MAX_EXTRACT_BYTES", 1024):
            with self.assertRaisesRegex(InstallError, "expands past"):
                safe_extract(z, self.tmp / "out")


class TestVerify(TempDirTest):
    def test_invalid_executable_rejected(self):
        fake = self.tmp / BIN_NAME
        fake.write_bytes(b"MZ not really ffmpeg")
        with self.assertRaises(InstallError):
            verify(fake)

    def test_existing_valid_system_ffmpeg(self):
        system = shutil.which("ffmpeg")
        if not system:
            self.skipTest("no system ffmpeg on PATH")
        line = verify(Path(system))
        self.assertIn("ffmpeg version", line)

    def test_subprocess_timeout_enforced(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            _run([sys.executable, "-c", "import time; time.sleep(10)"], timeout=1)


class TestResolveExisting(TempDirTest):
    def test_invalid_cached_binary_ignored(self):
        bad_cache = self.tmp / "bin" / BIN_NAME
        bad_cache.parent.mkdir(parents=True)
        bad_cache.write_bytes(b"garbage")
        with mock.patch.object(install_ffmpeg, "CACHE_ROOT", self.tmp), \
             mock.patch.object(install_ffmpeg.shutil, "which", return_value=None):
            self.assertIsNone(resolve_existing())


class TestInstallLifecycle(TempDirTest):
    def _artifact(self, archive: Path) -> dict:
        return {"asset": archive.name, "sha256": sha256_file(archive),
                "url": "https://example.com/" + archive.name, "tag": "pin-test"}

    def test_successful_install_is_atomic_and_records_pin(self):
        archive = make_zip(self.tmp / "src.zip", {"ffmpeg-x/bin/" + BIN_NAME: b"stub",
                                                  "ffmpeg-x/bin/ffprobe.exe": b"stub"})
        art = self._artifact(archive)
        staged_copy = self.tmp / "dl.zip"
        shutil.copy2(archive, staged_copy)
        with mock.patch.object(install_ffmpeg, "CACHE_ROOT", self.tmp / "cache"), \
             mock.patch.object(install_ffmpeg, "pinned_artifact", return_value=art), \
             mock.patch.object(install_ffmpeg, "download_verified", return_value=staged_copy), \
             mock.patch.object(install_ffmpeg, "verify", return_value="ffmpeg version test"):
            binary = install_ffmpeg.install()
            self.assertTrue(binary.exists())
            pin = (self.tmp / "cache" / "PINNED").read_text()
            self.assertIn("pin-test", pin)
            self.assertIn(art["sha256"], pin)
            leftovers = [p.name for p in (self.tmp / "cache").iterdir()
                         if p.name.startswith(("_extract-", "_staging-", "_old-bin"))]
            self.assertEqual(leftovers, [], "no staging debris after success")

    def test_failed_extraction_cleans_up_and_installs_nothing(self):
        evil = make_zip(self.tmp / "evil.zip", {"../oops": b"x"})
        art = self._artifact(evil)
        with mock.patch.object(install_ffmpeg, "CACHE_ROOT", self.tmp / "cache"), \
             mock.patch.object(install_ffmpeg, "pinned_artifact", return_value=art), \
             mock.patch.object(install_ffmpeg, "download_verified", return_value=evil):
            with self.assertRaises(InstallError):
                install_ffmpeg.install()
            cache = self.tmp / "cache"
            self.assertFalse((cache / "bin").exists(), "no binary installed after failure")
            leftovers = [p.name for p in cache.iterdir()
                         if p.name.startswith(("_extract-", "_staging-"))]
            self.assertEqual(leftovers, [], "temp dirs removed after failure")

    def test_interrupted_download_leaves_no_binary(self):
        art = {"asset": "a.zip", "sha256": "0" * 64, "url": "https://x/a.zip", "tag": "t"}
        with mock.patch.object(install_ffmpeg, "CACHE_ROOT", self.tmp / "cache"), \
             mock.patch.object(install_ffmpeg, "pinned_artifact", return_value=art), \
             mock.patch.object(install_ffmpeg, "download_verified",
                               side_effect=InstallError("checksum mismatch (simulated)")):
            with self.assertRaises(InstallError):
                install_ffmpeg.install()
            self.assertFalse((self.tmp / "cache" / "bin").exists())


class TestRequireSystem(unittest.TestCase):
    def test_require_system_flag_exists(self):
        result = subprocess.run(
            [sys.executable, str(REPO / "scripts" / "install_ffmpeg.py"), "--help"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0)
        self.assertIn("--require-system", result.stdout)


if __name__ == "__main__":
    unittest.main()
