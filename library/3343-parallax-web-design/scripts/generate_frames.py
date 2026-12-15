"""Generated-sequence pipeline: render scroll-scrub frames FROM CODE via a
Remotion project instead of extracting them from a video. Stdlib-only — the
Node/Remotion toolchain runs as a subprocess, exactly like ffmpeg does.

A "Remotion project" is any directory whose package.json depends on
`remotion` and which registers `SplashDesktop` and `SplashMobile`
compositions (see templates/remotion-sequence/). Output layout is identical
to the video pipeline: numbered frames per profile + poster + manifest.

Remotion licensing note: source-available, free for individuals/teams of <=3,
paid company license above that (remotion.dev/license). This path is optional;
the video pipeline has no such dependency.

Usage (normally driven by start.py, which auto-detects the directory):
    python generate_frames.py ./my-remotion-project ./raw-out --count 240
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

FPS = 30
COMPOSITIONS = {"desktop": "SplashDesktop", "mobile": "SplashMobile"}
POSTER_COMPOSITION = "SplashDesktop"
DEFAULT_POSTER_PROGRESS = 0.35

INSTALL_TIMEOUT = 900   # seconds for npm install
RENDER_TIMEOUT = 3600   # seconds for a full sequence render

# Directories excluded from the deterministic source hash.
_HASH_EXCLUDE = {"node_modules", "out", ".git", "dist"}


class GenerateError(RuntimeError):
    pass


def is_remotion_project(path: Path) -> bool:
    """True when `path` is a directory with a package.json depending on remotion."""
    pkg = path / "package.json"
    if not path.is_dir() or not pkg.is_file():
        return False
    try:
        data = json.loads(pkg.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    return "remotion" in deps or "@remotion/cli" in deps


def hash_project_sources(path: Path) -> str:
    """Deterministic SHA-256 over the project's source files (path + content),
    excluding node_modules/out. Used as the manifest's source hash so
    unchanged compositions reuse existing builds."""
    digest = hashlib.sha256()
    files = sorted(
        p for p in path.rglob("*")
        if p.is_file() and not any(part in _HASH_EXCLUDE for part in p.relative_to(path).parts)
    )
    for p in files:
        digest.update(str(p.relative_to(path)).replace("\\", "/").encode())
        digest.update(b"\0")
        digest.update(p.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _tool(name: str) -> str:
    """Resolve npm/npx cross-platform (npx.cmd on Windows)."""
    found = shutil.which(name)
    if found is None:
        raise GenerateError(
            f"'{name}' not found on PATH. Node.js is required for generated sequences "
            f"(the video pipeline does not need it)."
        )
    return found


def _run(cmd: list[str], cwd: Path, timeout: int) -> None:
    # encoding pinned to utf-8: Remotion's CLI emits progress glyphs that
    # crash cp1252 decoding on Windows consoles.
    result = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout)
    if result.returncode != 0:
        tail = (result.stderr or result.stdout or "").strip().splitlines()[-15:]
        raise GenerateError(
            f"command failed (exit {result.returncode}): {' '.join(cmd[:3])} …\n  " + "\n  ".join(tail)
        )


def ensure_dependencies(project: Path) -> None:
    # Windows MAX_PATH preflight: Remotion's bundled browser lives ~110 chars
    # below the project root; past 260 total, Node's spawn fails with ENOENT.
    if sys.platform == "win32" and len(str(project.resolve())) > 140:
        print(
            "[generate] warning: this project path is very long — Windows path-length "
            "limits can break rendering. If the render fails to launch a browser, move "
            "the project to a shorter path (e.g. C:\\tmp\\).",
            file=sys.stderr,
        )
    if not (project / "node_modules" / "remotion").exists():
        print("[generate] installing Remotion dependencies (one time, ~1-2 min)", file=sys.stderr)
        _run([_tool("npm"), "install", "--no-fund", "--no-audit"], project, INSTALL_TIMEOUT)
    # Remotion renders with its own pinned headless browser; provision it
    # explicitly so the first render doesn't fail with a launch ENOENT.
    print("[generate] ensuring the render browser is available", file=sys.stderr)
    _run([_tool("npx"), "remotion", "browser", "ensure"], project, INSTALL_TIMEOUT)


def _entry(project: Path) -> str:
    for candidate in ("src/index.ts", "src/index.tsx", "remotion/index.ts"):
        if (project / candidate).exists():
            return candidate
    raise GenerateError("could not find the Remotion entry point (expected src/index.ts)")


def render_sequence(project: Path, comp_id: str, out_dir: Path, count: int) -> None:
    """Render `count` PNG frames and normalize names to frame_0001.png…"""
    # Absolute path required: the subprocess runs with cwd=project, so a
    # relative out_dir would land inside the project instead.
    out_dir = out_dir.resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    props = json.dumps({"durationInFrames": count})
    print(f"[generate] rendering {comp_id} ({count} frames)", file=sys.stderr)
    _run([
        _tool("npx"), "remotion", "render", _entry(project), comp_id, str(out_dir),
        "--sequence", "--image-format=png", f"--props={props}",
    ], project, RENDER_TIMEOUT)

    pngs = list(out_dir.glob("*.png"))
    if len(pngs) != count:
        raise GenerateError(f"{comp_id}: expected {count} frames, Remotion produced {len(pngs)}")

    def frame_no(p: Path) -> int:
        m = re.search(r"(\d+)", p.stem)
        if not m:
            raise GenerateError(f"unexpected frame filename: {p.name}")
        return int(m.group(1))

    for i, p in enumerate(sorted(pngs, key=frame_no), start=1):
        target = out_dir / f"frame_{i:04d}.png"
        if p != target:
            p.rename(target)


def render_poster(project: Path, dest_png: Path, frame_no_zero_based: int, count: int) -> None:
    """Render one designed poster frame via `remotion still`."""
    dest_png = dest_png.resolve()  # subprocess cwd is the project dir
    props = json.dumps({"durationInFrames": count})
    dest_png.parent.mkdir(parents=True, exist_ok=True)
    _run([
        _tool("npx"), "remotion", "still", _entry(project), POSTER_COMPOSITION, str(dest_png),
        f"--frame={frame_no_zero_based}", f"--props={props}",
    ], project, RENDER_TIMEOUT)
    if not dest_png.exists():
        raise GenerateError("poster render produced no file")


def default_poster_frame(count: int) -> int:
    """1-based poster frame at the scene's most striking moment (~35%)."""
    return max(1, min(count, round(DEFAULT_POSTER_PROGRESS * (count - 1)) + 1))


def main() -> int:
    parser = argparse.ArgumentParser(description="Render scroll-scrub PNG frames from a Remotion project.")
    parser.add_argument("project", type=Path, help="Remotion project directory")
    parser.add_argument("out_dir", type=Path, help="output root (gets desktop/ and mobile/ subdirs)")
    parser.add_argument("--count", type=int, default=240, help="frames per profile (default 240)")
    parser.add_argument("--profile", action="append", choices=list(COMPOSITIONS), default=None,
                        help="render only this profile (repeatable; default: all)")
    args = parser.parse_args()

    if not is_remotion_project(args.project):
        raise SystemExit(f"{args.project} is not a Remotion project (no package.json with a remotion dependency)")
    ensure_dependencies(args.project)
    for name in (args.profile or list(COMPOSITIONS)):
        render_sequence(args.project, COMPOSITIONS[name], args.out_dir / name, args.count)
    print(f"[generate] done -> {args.out_dir}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
