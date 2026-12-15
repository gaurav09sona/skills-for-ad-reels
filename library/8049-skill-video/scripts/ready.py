#!/usr/bin/env python3
"""Make the installed skill-video skill ready to build, and prove it.

    <python> scripts/ready.py

1. GSAP (the animation library every video uses) is not shipped in this repo: it is under
   GreenSock's own "no charge" license (https://gsap.com/standard-license), so each install
   downloads the official file from GSAP's own npm package. One exact version is pinned
   and its SHA-256 is checked, so what lands in assets/gsap.min.js is exactly the file
   this skill was tested with. If the right file is already there, nothing is downloaded.
2. The bundled example is built into a throwaway folder to prove the generator works.

The installer runs this, and so does every automatic update (as its "after" step): if it
fails after an update, the previous version is put back. Standard library only.

SKILL_VIDEO_GSAP_URL / SKILL_VIDEO_GSAP_SHA256 point at another archive (offline tests only).
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GSAP_VERSION = "3.14.2"
GSAP_URL = f"https://registry.npmjs.org/gsap/-/gsap-{GSAP_VERSION}.tgz"
GSAP_SHA256 = "c174bfce53a729418d57a8ad8625e7247c793a22fef8e2851e3cfa3de9cd8280"
GSAP_MEMBER = "package/dist/gsap.min.js"
GSAP_FILE = ROOT / "assets" / "gsap.min.js"


def _want_hash() -> str:
    return os.environ.get("SKILL_VIDEO_GSAP_SHA256") or GSAP_SHA256


def gsap_ok(path: Path | None = None) -> bool:
    path = path or GSAP_FILE
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest() == _want_hash()
    except OSError:
        return False


def fetch_gsap(path: Path | None = None, timeout: float = 60) -> None:
    """Download the pinned GSAP file. The old file stays until the new one is verified."""
    path = path or GSAP_FILE
    url = os.environ.get("SKILL_VIDEO_GSAP_URL") or GSAP_URL
    req = urllib.request.Request(url, headers={"User-Agent": "solnest-skill-video"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            blob = r.read()
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
            member = tar.extractfile(GSAP_MEMBER)
            data = member.read() if member else b""
    except (urllib.error.URLError, OSError, tarfile.TarError, KeyError, EOFError) as e:
        raise RuntimeError(f"could not download GSAP {GSAP_VERSION} ({type(e).__name__}). "
                           "Check the internet connection and run this again.") from e
    if hashlib.sha256(data).hexdigest() != _want_hash():
        raise RuntimeError(f"the downloaded GSAP {GSAP_VERSION} is not the expected file; nothing was changed")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".update-tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def smoke() -> None:
    """Build the bundled example into a throwaway folder."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "project"
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py"),
                            str(ROOT / "assets" / "example.json"), str(out)],
                           capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
        if p.returncode != 0:
            raise RuntimeError("the example did not build: " + (p.stderr or p.stdout).strip()[-300:])
        html = (out / "index.html").read_text(encoding="utf-8")
        if "__MANIFEST_JSON__" in html or not (out / "assets" / "gsap.min.js").is_file():
            raise RuntimeError("the example built, but the project is incomplete")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, ValueError):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        if gsap_ok():
            print(f"[ok] GSAP      {GSAP_VERSION} already here")
        else:
            fetch_gsap()
            print(f"[ok] GSAP      {GSAP_VERSION} downloaded from its own npm package and verified")
        smoke()
        print("[ok] generator builds the example")
    except RuntimeError as e:
        print(f"[!!] {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
