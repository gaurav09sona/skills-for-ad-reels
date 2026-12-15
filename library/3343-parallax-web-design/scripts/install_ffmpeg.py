"""Cross-platform ffmpeg installer with pinned, checksum-verified artifacts.

Resolution order:
  1. Tool-managed cache at ~/.cache/parallax-web-design/ffmpeg/bin/ffmpeg[.exe]
  2. System PATH (must actually run `ffmpeg -version` successfully)
  3. Download the PINNED BtbN/FFmpeg-Builds artifact for this platform,
     verify its committed SHA-256, extract safely, install atomically.

Security properties:
  - Artifact versions are pinned (no floating "latest").
  - Expected SHA-256 values are committed below and verified BEFORE extraction.
  - HTTPS-only downloads to a temporary path; no unverified binary is ever
    placed in the cache or executed.
  - Archive extraction rejects path traversal, absolute paths, links, and
    enforces file-count and expanded-size limits.
  - All subprocess calls use argument arrays (never shell=True) with timeouts.
  - `--require-system` opts out of downloads entirely.

Platforms without a pinned artifact (macOS) fail with an actionable message
instead of bypassing verification.

Usage:
    python install_ffmpeg.py                  # ensure ffmpeg is available; print path
    python install_ffmpeg.py --which          # print resolved path; no install
    python install_ffmpeg.py --reinstall      # force fresh verified download
    python install_ffmpeg.py --require-system # never download; require system ffmpeg
"""

from __future__ import annotations

import argparse
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

CACHE_ROOT = Path.home() / ".cache" / "parallax-web-design" / "ffmpeg"

# --- Pinned artifacts (BtbN/FFmpeg-Builds, tag autobuild-2026-08-12-13-15) ---
# SHA-256 values come from the release's official checksums.sha256 and are
# committed here so a compromised download is detected before extraction.
PINNED_TAG = "autobuild-2026-08-12-13-15"
_BASE = f"https://github.com/BtbN/FFmpeg-Builds/releases/download/{PINNED_TAG}"
PINNED_ARTIFACTS: dict[tuple[str, str], dict] = {
    ("Windows", "amd64"): {
        "asset": "ffmpeg-N-126086-ge5ecfe8970-win64-gpl.zip",
        "sha256": "40b7fd8eebbc5ec79b7f39e647654927165ab85621ff637e8de8f6985f851f23",
    },
    ("Windows", "arm64"): {
        "asset": "ffmpeg-N-126086-ge5ecfe8970-winarm64-gpl.zip",
        "sha256": "73a95d4b29fa8e330e5c2542983d300a9de0cccc5e54a69c4e56a9bcd8e73b55",
    },
    ("Linux", "amd64"): {
        "asset": "ffmpeg-N-126086-ge5ecfe8970-linux64-gpl.tar.xz",
        "sha256": "cf55934e9faa1969bff4c3fc1e1352707c9c9384e4d7986388830a8c8a726913",
    },
    ("Linux", "arm64"): {
        "asset": "ffmpeg-N-126086-ge5ecfe8970-linuxarm64-gpl.tar.xz",
        "sha256": "6fb99e871709d0c77256d5737d67f440c8cb03a02d71c37a7632f9b66dc55e2d",
    },
}

MAX_ARCHIVE_BYTES = 400 * 1024 * 1024        # download ceiling
MAX_EXTRACT_FILES = 2000                      # archive member ceiling
MAX_EXTRACT_BYTES = 1536 * 1024 * 1024        # expanded-size ceiling
DOWNLOAD_TIMEOUT = 600                        # seconds
RUN_TIMEOUT = 60                              # seconds for -version checks


class InstallError(RuntimeError):
    pass


def _arch() -> str:
    machine = platform.machine().lower()
    if machine in {"arm64", "aarch64"}:
        return "arm64"
    if machine in {"amd64", "x86_64"}:
        return "amd64"
    return machine


def pinned_artifact() -> dict | None:
    entry = PINNED_ARTIFACTS.get((platform.system(), _arch()))
    if entry is None:
        return None
    return {**entry, "url": f"{_BASE}/{entry['asset']}", "tag": PINNED_TAG}


def cache_binary() -> Path:
    name = "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg"
    return CACHE_ROOT / "bin" / name


def _run(cmd: list[str], timeout: int = RUN_TIMEOUT) -> subprocess.CompletedProcess:
    """Run a subprocess safely: argv array, no shell, timeout, captured output."""
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def verify(binary: Path) -> str:
    """Return the version line, or raise InstallError if the binary is unusable."""
    try:
        result = _run([str(binary), "-version"])
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise InstallError(f"could not execute {binary.name}: {type(exc).__name__}")
    if result.returncode != 0 or "ffmpeg version" not in (result.stdout or ""):
        raise InstallError(f"{binary} did not behave like ffmpeg (exit {result.returncode})")
    return result.stdout.splitlines()[0]


def resolve_existing(require_valid: bool = True) -> Path | None:
    """Cached tool-managed install first, then system PATH. Invalid binaries
    are treated as absent."""
    cached = cache_binary()
    if cached.exists():
        if not require_valid:
            return cached
        try:
            verify(cached)
            return cached
        except InstallError:
            print(f"[ffmpeg] cached binary at {cached} is invalid — ignoring", file=sys.stderr)
    system = shutil.which("ffmpeg")
    if system:
        candidate = Path(system)
        if not require_valid:
            return candidate
        try:
            verify(candidate)
            return candidate
        except InstallError:
            print(f"[ffmpeg] system ffmpeg at {candidate} is invalid — ignoring", file=sys.stderr)
    return None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download_verified(url: str, expected_sha256: str, dest_dir: Path) -> Path:
    """HTTPS-only streamed download to a temp file; checksum verified before
    the file is handed onward. Raises InstallError on any mismatch."""
    if not url.lower().startswith("https://"):
        raise InstallError(f"refusing non-HTTPS download: {url}")
    dest_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(dest_dir), suffix=".part")
    tmp = Path(tmp_name)
    print(f"[ffmpeg] downloading {url}", file=sys.stderr)
    try:
        with os.fdopen(fd, "wb") as out, urllib.request.urlopen(url, timeout=DOWNLOAD_TIMEOUT) as resp:
            total = 0
            while True:
                block = resp.read(1024 * 256)
                if not block:
                    break
                total += len(block)
                if total > MAX_ARCHIVE_BYTES:
                    raise InstallError(f"download exceeded {MAX_ARCHIVE_BYTES // 1024 // 1024} MiB limit")
                out.write(block)
        actual = sha256_file(tmp)
        if actual != expected_sha256:
            raise InstallError(
                "checksum mismatch for downloaded ffmpeg archive:\n"
                f"  expected {expected_sha256}\n"
                f"  actual   {actual}\n"
                "The download may be corrupted or tampered with. Nothing was installed."
            )
        return tmp
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def _check_member(name: str, size: int, count: int, total: int) -> None:
    norm = name.replace("\\", "/")
    if norm.startswith("/") or norm.startswith("//") or (len(norm) > 1 and norm[1] == ":"):
        raise InstallError(f"archive member has absolute path: {name}")
    if ".." in norm.split("/"):
        raise InstallError(f"archive member attempts path traversal: {name}")
    if count > MAX_EXTRACT_FILES:
        raise InstallError(f"archive has more than {MAX_EXTRACT_FILES} members")
    if total + size > MAX_EXTRACT_BYTES:
        raise InstallError(f"archive expands past {MAX_EXTRACT_BYTES // 1024 // 1024} MiB")


def safe_extract(archive: Path, dest: Path) -> None:
    """Extract zip/tar.xz with traversal, count, and size protection."""
    dest.mkdir(parents=True, exist_ok=True)
    total = 0
    if archive.name.endswith(".zip") or zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as zf:
            for i, info in enumerate(zf.infolist(), start=1):
                _check_member(info.filename, info.file_size, i, total)
                total += info.file_size
            zf.extractall(dest)
    elif archive.name.endswith(".tar.xz") or tarfile.is_tarfile(archive):
        with tarfile.open(archive, "r:*") as tf:
            members = []
            for i, member in enumerate(tf.getmembers(), start=1):
                _check_member(member.name, member.size, i, total)
                if member.islnk() or member.issym():
                    continue  # links are dropped, never followed
                if not (member.isfile() or member.isdir()):
                    continue  # no devices/fifos
                total += member.size
                members.append(member)
            if hasattr(tarfile, "data_filter"):
                tf.extractall(dest, members=members, filter="data")
            else:
                tf.extractall(dest, members=members)
    else:
        raise InstallError(f"unsupported archive: {archive.name}")


def stage_binary(extracted_root: Path, staging_bin: Path) -> Path:
    bin_name = "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg"
    for path in extracted_root.rglob(bin_name):
        if path.is_file() and path.parent.name == "bin":
            staging_bin.mkdir(parents=True, exist_ok=True)
            target = staging_bin / bin_name
            shutil.copy2(path, target)
            ffprobe = "ffprobe.exe" if platform.system() == "Windows" else "ffprobe"
            ffprobe_src = path.parent / ffprobe
            if ffprobe_src.exists():
                shutil.copy2(ffprobe_src, staging_bin / ffprobe)
            if platform.system() != "Windows":
                target.chmod(0o755)
                probe = staging_bin / ffprobe
                if probe.exists():
                    probe.chmod(0o755)
            return target
    raise InstallError("ffmpeg binary not found in extracted archive")


def install() -> Path:
    """Download the pinned artifact, verify, extract safely, install atomically."""
    artifact = pinned_artifact()
    if artifact is None:
        if platform.system() == "Darwin":
            raise SystemExit(
                "macOS: no pinned verified build is available from BtbN. Install ffmpeg with:\n"
                "  brew install ffmpeg\n"
                "then re-run — the system installation will be used automatically."
            )
        raise SystemExit(
            f"No pinned ffmpeg artifact for {platform.system()}/{_arch()}. Install ffmpeg "
            f"with your system package manager so it is on PATH, then re-run."
        )

    CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    archive = download_verified(artifact["url"], artifact["sha256"], CACHE_ROOT)
    extract_root = Path(tempfile.mkdtemp(dir=str(CACHE_ROOT), prefix="_extract-"))
    staging = Path(tempfile.mkdtemp(dir=str(CACHE_ROOT), prefix="_staging-"))
    try:
        safe_extract(archive, extract_root)
        staged = stage_binary(extract_root, staging / "bin")
        verify(staged)  # never install a binary that does not run
        # Atomic-ish final swap: stage fully, then replace bin/ in one move.
        final_bin = CACHE_ROOT / "bin"
        backup = CACHE_ROOT / "_old-bin"
        if backup.exists():
            shutil.rmtree(backup, ignore_errors=True)
        if final_bin.exists():
            final_bin.rename(backup)
        (staging / "bin").rename(final_bin)
        shutil.rmtree(backup, ignore_errors=True)
        (CACHE_ROOT / "PINNED").write_text(
            f"{artifact['tag']}\n{artifact['asset']}\n{artifact['sha256']}\n", encoding="utf-8")
        return cache_binary()
    finally:
        archive.unlink(missing_ok=True)
        shutil.rmtree(extract_root, ignore_errors=True)
        shutil.rmtree(staging, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Ensure a verified ffmpeg is available for the parallax-web-design skill.")
    parser.add_argument("--reinstall", action="store_true", help="force a fresh verified download even if cached")
    parser.add_argument("--which", action="store_true", help="resolve and print the ffmpeg path; do not install")
    parser.add_argument("--require-system", action="store_true", help="never download; fail unless a valid system ffmpeg exists")
    args = parser.parse_args()

    if args.which:
        existing = resolve_existing()
        if existing is None:
            print("(not installed)")
            return 1
        managed = "tool-managed" if existing == cache_binary() else "system"
        print(existing)
        print(f"  ({managed})", file=sys.stderr)
        return 0

    if args.require_system:
        system = shutil.which("ffmpeg")
        if not system:
            raise SystemExit("--require-system: no ffmpeg found on PATH")
        binary = Path(system)
        version = verify(binary)  # raises with actionable message when invalid
        print(f"ffmpeg ready (system): {binary}")
        print(f"  version: {version}")
        return 0

    try:
        if args.reinstall:
            binary = install()
        else:
            binary = resolve_existing() or install()
        version = verify(binary)
    except InstallError as exc:
        raise SystemExit(f"ffmpeg installation failed: {exc}")

    origin = "tool-managed, pinned + sha256-verified" if binary == cache_binary() else "system"
    print(f"ffmpeg ready: {binary}")
    print(f"  version: {version}")
    print(f"  origin: {origin}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
