"""One-command entry point for the parallax-web-design skill.

Auto-detects input type and runs the appropriate pipeline with sensible defaults.
Designed for non-technical users: no flags required for the common cases.

Usage:
    python start.py https://example.com                  # clone mode -> recon
    python start.py ./brand-video.mp4                     # parallax mode -> frame extraction + template
    python start.py ./video.mp4 --polish wow              # 360-frame high-end showcase
    python start.py ./video.mp4 --output ./my-splash --polish quick   # 90-frame quick demo

Polish tiers (translates to frame count internally):
    quick     ->  90  frames (quick demo / prototype)
    standard  -> 180  frames (standard splash)
    polished  -> 240  frames (premium marketing page; default)
    wow       -> 360  frames (high-end showcase)

Advanced flags (never required): --profile, --poster-frame, --max-output-bytes,
--contact-sheet, --force, --dry-run, --config. See --help.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from profiles import (  # noqa: E402
    DEFAULT_FORMAT,
    DEFAULT_POLISH,
    DEFAULT_QUALITY,
    FRAME_PAD,
    FRAME_START_INDEX,
    OUTPUT_PROFILES,
    POLISH_PROFILES,
)
import manifest as manifest_mod  # noqa: E402
import media_probe  # noqa: E402

POLISH_TIERS = {name: prof["frames"] for name, prof in POLISH_PROFILES.items()}

# Windows consoles may use legacy code pages that cannot encode arrows etc.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

URL_RE = re.compile(r"^https?://", re.IGNORECASE)
VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}


def log(msg: str) -> None:
    print(f"  {msg}", flush=True)


def heading(msg: str) -> None:
    print(f"\n→ {msg}", flush=True)


def detect_input_type(value: str) -> str:
    if URL_RE.match(value):
        return "url"
    path = Path(value)
    if path.exists() and path.suffix.lower() in VIDEO_EXTS:
        return "video"
    if path.is_dir():
        import generate_frames
        if generate_frames.is_remotion_project(path):
            return "remotion"
    raise SystemExit(
        f"Couldn't tell what '{value}' is.\n"
        "Give me a URL (https://...), a video file path (.mp4, .mov, .webm, .mkv, .avi),\n"
        "or a Remotion project folder (to design the animation from code — start from templates/remotion-sequence/)."
    )


def clone_flow(url: str, output: Path) -> None:
    heading(f"Cloning {url}")
    log("Capturing screenshots and design tokens at desktop / tablet / mobile.")
    log("This usually takes 30-60 seconds.")
    output.mkdir(parents=True, exist_ok=True)

    inspect = SCRIPT_DIR / "inspect_site.py"
    cmd = [sys.executable, str(inspect), url, str(output)]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"Recon failed (exit {e.returncode}). Make sure Playwright is installed:\n  pip install playwright && python -m playwright install chromium")

    heading("Recon complete")
    log(f"Screenshots: {output / 'design-references'}")
    log(f"Design tokens: {output / 'research' / 'DESIGN_TOKENS.md'}")
    log(f"Full snapshots: {output / 'research'}/snapshot-*.json")
    log("")
    log("Next: ask the user which sections to rebuild, then walk through them one at a time.")


def ensure_ffmpeg() -> Path:
    installer = SCRIPT_DIR / "install_ffmpeg.py"
    subprocess.run([sys.executable, str(installer)], check=True, capture_output=True)
    sys.path.insert(0, str(SCRIPT_DIR))
    from install_ffmpeg import resolve_existing
    binary = resolve_existing()
    if binary is None:
        raise SystemExit("ffmpeg could not be resolved after install")
    return binary


def extract_profile(video: Path, out_dir: Path, count: int, prof: dict, fmt: str, quality: int) -> None:
    extract = SCRIPT_DIR / "extract_frames.py"
    cmd = [sys.executable, str(extract), str(video), str(out_dir),
           "--count", str(count), "--width", str(prof["width"]),
           "--format", fmt, "--quality", str(quality)]
    if prof.get("height"):
        cmd += ["--height", str(prof["height"])]
    subprocess.run(cmd, check=True)


def make_contact_sheet(ffmpeg: Path, frames_dir: Path, count: int, fmt: str, dest: Path) -> int | None:
    """Tile up to 25 evenly-sampled frames into one JPEG. Returns bytes or None."""
    step = max(1, count // 25)
    pattern = str(frames_dir / f"frame_%0{FRAME_PAD}d.{fmt}")
    vf = f"select=not(mod(n\\,{step})),scale=320:-2,tile=5x5"
    cmd = [str(ffmpeg), "-y", "-start_number", str(FRAME_START_INDEX),
           "-i", pattern, "-vf", vf, "-frames:v", "1", str(dest)]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None
    return dest.stat().st_size if dest.exists() else None


def video_flow(video: Path, output: Path, polish: str, args: argparse.Namespace) -> None:
    count = POLISH_TIERS[polish]
    fmt = args.format or DEFAULT_FORMAT
    quality = args.quality if args.quality is not None else DEFAULT_QUALITY
    selected = {name: dict(OUTPUT_PROFILES[name]) for name in (args.profile or list(OUTPUT_PROFILES))}

    heading(f"Building parallax splash from {video.name} (polish: {polish}, {count} frames)")

    log("Checking the source video.")
    media_probe.validate_video_input(video, max_bytes=args.max_source_bytes)

    frames_root = output / "public" / "frames"
    manifest_path = frames_root / manifest_mod.MANIFEST_FILENAME

    if args.dry_run:
        heading("Dry run — nothing will be written")
        log(f"Would extract {count} frames x {len(selected)} profile(s): {', '.join(selected)}")
        for name, prof in selected.items():
            log(f"  {name}: {prof['width']}x{prof.get('height') or 'auto'} {fmt} q{quality} -> {frames_root / name}")
        log(f"Would write manifest: {manifest_path}")
        return

    log("Checking ffmpeg.")
    ffmpeg = ensure_ffmpeg()
    source_info = media_probe.probe_video(ffmpeg, video)
    source_hash = manifest_mod.sha256_file(video)

    # Reuse an existing build for the same source + config unless --force.
    if manifest_path.exists() and not args.force:
        try:
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (existing.get("source", {}).get("sha256") == source_hash
                    and existing.get("polish") == polish
                    and set(existing.get("profiles", {})) == set(selected)):
                heading("Existing build found for this exact video and settings — reusing it")
                log(f"(pass --force to rebuild from scratch)")
                summarize(output, existing)
                return
        except (json.JSONDecodeError, OSError):
            pass  # unreadable manifest: rebuild

    warnings: list[str] = []
    for name, prof in selected.items():
        label = f"{prof['width']}x{prof.get('height') or 'auto'}"
        heading(f"Extracting {name} frames ({label})")
        extract_profile(video, frames_root / name, count, prof, fmt, quality)

    heading("Picking a poster frame")
    poster_frame = args.poster_frame if args.poster_frame is not None else FRAME_START_INDEX
    poster_frame = max(FRAME_START_INDEX, min(FRAME_START_INDEX + count - 1, poster_frame))
    first_profile = next(iter(selected))
    poster_src = frames_root / first_profile / f"frame_{poster_frame:0{FRAME_PAD}d}.{fmt}"
    if not poster_src.exists():
        raise SystemExit(f"extraction did not produce the poster frame {poster_src.name} — aborting (no manifest written)")
    poster_dest = frames_root / f"poster.{fmt}"
    shutil.copy2(poster_src, poster_dest)
    # Backward-compatible location used by older docs/templates.
    shutil.copy2(poster_src, output / "public" / f"poster.{fmt}")
    log(f"Poster: {poster_dest}")

    package_and_finish(
        output, frames_root,
        polish=polish, count=count, fmt=fmt, quality=quality, selected=selected,
        poster_dest=poster_dest, poster_frame=poster_frame,
        first_profile=first_profile,
        source_path=video, source_hash=source_hash, source_info=source_info,
        ffmpeg=ffmpeg, args=args, warnings=warnings,
        generator_note=None,
    )


def package_and_finish(output: Path, frames_root: Path, *, polish: str, count: int,
                       fmt: str, quality: int, selected: dict,
                       poster_dest: Path, poster_frame: int, first_profile: str,
                       source_path: Path, source_hash: str, source_info: dict,
                       ffmpeg: Path, args: argparse.Namespace, warnings: list[str],
                       generator_note: str | None) -> None:
    """Shared tail of every build flow: contact sheet, manifest validation +
    atomic write, starter staging, and the plain-language summary."""
    manifest_path = frames_root / manifest_mod.MANIFEST_FILENAME

    contact_sheet = None
    if args.contact_sheet:
        heading("Building contact sheet")
        cs_path = frames_root / "contact-sheet.jpg"
        cs_bytes = make_contact_sheet(ffmpeg, frames_root / first_profile, count, fmt, cs_path)
        if cs_bytes:
            contact_sheet = {"path": "contact-sheet.jpg", "bytes": cs_bytes}
            log(f"Contact sheet: {cs_path}")
        else:
            warnings.append("contact sheet generation failed (non-fatal)")

    heading("Validating frames and writing the sequence manifest")
    profile_entries: dict[str, dict] = {}
    for name, prof in selected.items():
        fallback = prof.get("fallbackProfile")
        if fallback not in selected:
            fallback = None
        profile_entries[name] = manifest_mod.build_profile_entry(
            name, frames_root / name, name,
            viewport_class=prof["viewportClass"],
            width=prof["width"], height=prof.get("height"),
            fmt=fmt, quality=quality, frame_count=count,
            fallback_profile=fallback,
            start_index=FRAME_START_INDEX, pad=FRAME_PAD,
        )

    total_bytes = sum(p["totalBytes"] for p in profile_entries.values())
    try:
        manifest_mod.enforce_byte_budget(total_bytes, args.max_output_bytes)
    except manifest_mod.ManifestError as exc:
        raise SystemExit(f"{exc}\nLower --quality, drop a polish tier, or raise --max-output-bytes.")

    effective_args = {"count": count, "profiles": {n: {"width": p["width"], "height": p.get("height")} for n, p in selected.items()}}
    if generator_note:
        effective_args["generatedBy"] = generator_note
    seq_manifest = manifest_mod.build_manifest(
        source_path=source_path,
        source_info=source_info,
        source_sha256=source_hash,
        polish=polish,
        frame_count=count,
        poster_rel=f"poster.{fmt}",
        poster_bytes=poster_dest.stat().st_size,
        poster_source_frame=poster_frame,
        extraction={
            "format": fmt,
            "quality": quality,
            "ffmpegVersion": media_probe.ffmpeg_version(ffmpeg),
            "effectiveArgs": effective_args,
        },
        profiles=profile_entries,
        contact_sheet=contact_sheet,
        warnings=warnings or None,
        start_index=FRAME_START_INDEX,
        pad=FRAME_PAD,
    )
    manifest_mod.write_manifest_atomic(seq_manifest, manifest_path)
    log(f"Manifest: {manifest_path}")

    heading("Staging starter components")
    react_src = SKILL_DIR / "templates" / "parallax-react"
    vanilla_src = SKILL_DIR / "templates" / "parallax-vanilla"
    css_layers_src = SKILL_DIR / "templates" / "parallax-css-layers"
    splash_dir = output / "splash"
    splash_dir.mkdir(parents=True, exist_ok=True)
    for src in [react_src, vanilla_src, css_layers_src]:
        if not src.exists():
            continue
        dst = splash_dir / src.name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    log(f"React component: {splash_dir / 'parallax-react'}")
    log(f"Vanilla template: {splash_dir / 'parallax-vanilla'}")

    summarize(output, seq_manifest)


def remotion_flow(project: Path, output: Path, polish: str, args: argparse.Namespace) -> None:
    """Generated-sequence mode: render frames from a Remotion project instead
    of a video (templates/remotion-sequence/ is the starter). Output layout is
    identical to the video flow."""
    import generate_frames as gen

    count = POLISH_TIERS[polish]
    fmt = args.format or DEFAULT_FORMAT
    quality = args.quality if args.quality is not None else DEFAULT_QUALITY
    selected = {name: dict(OUTPUT_PROFILES[name]) for name in (args.profile or list(OUTPUT_PROFILES))}

    heading(f"Designing your splash from code: {project.name} (polish: {polish}, {count} frames)")
    frames_root = output / "public" / "frames"
    manifest_path = frames_root / manifest_mod.MANIFEST_FILENAME

    if args.dry_run:
        heading("Dry run — nothing will be written")
        log(f"Would render {count} frames x {len(selected)} profile(s): {', '.join(selected)}")
        log(f"Would write manifest: {manifest_path}")
        return

    source_hash = gen.hash_project_sources(project)
    if manifest_path.exists() and not args.force:
        try:
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (existing.get("source", {}).get("sha256") == source_hash
                    and existing.get("polish") == polish
                    and set(existing.get("profiles", {})) == set(selected)):
                heading("Existing build found for this exact composition and settings — reusing it")
                log("(pass --force to rebuild from scratch)")
                summarize(output, existing)
                return
        except (json.JSONDecodeError, OSError):
            pass

    log("Checking ffmpeg (used to compress the rendered images).")
    ffmpeg = ensure_ffmpeg()
    gen.ensure_dependencies(project)

    warnings: list[str] = []
    raw_root = output / "_render-raw"
    try:
        for name in selected:
            heading(f"Rendering {name} frames")
            gen.render_sequence(project, gen.COMPOSITIONS[name], raw_root / name, count)
            heading(f"Compressing {name} frames")
            optimize = SCRIPT_DIR / "optimize_frames.py"
            subprocess.run([sys.executable, str(optimize), str(raw_root / name), str(frames_root / name),
                            "--format", fmt, "--quality", str(quality)], check=True)
        # Compositions render at the canonical profile dimensions
        # (SplashDesktop 1920x1080, SplashMobile 1080x1920), so `selected`
        # already matches what is on disk.

        heading("Rendering a designed poster frame")
        poster_frame = args.poster_frame if args.poster_frame is not None else gen.default_poster_frame(count)
        poster_frame = max(FRAME_START_INDEX, min(FRAME_START_INDEX + count - 1, poster_frame))
        poster_png = raw_root / "poster.png"
        gen.render_poster(project, poster_png, poster_frame - FRAME_START_INDEX, count)
        poster_dest = frames_root / f"poster.{fmt}"
        conv = [str(ffmpeg), "-y", "-i", str(poster_png)]
        if fmt == "webp":
            conv += ["-c:v", "libwebp", "-quality", str(quality), "-preset", "picture", "-lossless", "0"]
        elif fmt == "avif":
            conv += ["-c:v", "libaom-av1", "-crf", str(quality), "-still-picture", "1", "-cpu-used", "4"]
        elif fmt in ("jpg", "jpeg"):
            conv += ["-q:v", str(max(2, min(31, quality)))]
        conv.append(str(poster_dest))
        subprocess.run(conv, check=True, capture_output=True, timeout=300)
        shutil.copy2(poster_dest, output / "public" / f"poster.{fmt}")
        log(f"Poster: {poster_dest}")
    except gen.GenerateError as exc:
        raise SystemExit(f"Generated-sequence build failed: {exc}\nNo manifest was written.")
    finally:
        shutil.rmtree(raw_root, ignore_errors=True)

    fps = gen.FPS
    source_info = {"durationSeconds": round(count / fps, 3), "width": 1920, "height": 1080}
    package_and_finish(
        output, frames_root,
        polish=polish, count=count, fmt=fmt, quality=quality, selected=selected,
        poster_dest=poster_dest, poster_frame=poster_frame,
        first_profile=next(iter(selected)),
        source_path=project, source_hash=source_hash, source_info=source_info,
        ffmpeg=ffmpeg, args=args, warnings=warnings,
        generator_note="remotion",
    )


def summarize(output: Path, seq_manifest: dict) -> None:
    """Plain-language completion summary (no jargon)."""
    total_mib = seq_manifest["totalBytes"] / 1024 / 1024
    heading("Done — here's what you got")
    generated = seq_manifest.get("extraction", {}).get("effectiveArgs", {}).get("generatedBy")
    source_kind = "an animation designed in code" if generated else "your video"
    log(f"Created: a scrolling splash built from {source_kind} ({seq_manifest['frameCount']} images per screen size).")
    log(f"Quality profile: {seq_manifest['polish']}")
    log(f"Approximate size on disk: {total_mib:.1f} MB")
    log(f"Preview: open a terminal in {output} and run  python -m http.server 8000")
    log(f"  then visit http://localhost:8000/splash/parallax-vanilla/")
    log("A still-image version is included automatically for visitors who prefer less motion.")
    for w in seq_manifest.get("warnings", []):
        log(f"Note: {w}")
    log("")
    log("If you tell me the headline and supporting copy, I'll wire them in.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Frictionless entry point. Pass a URL or a video path.")
    parser.add_argument("input", help="URL to clone, a video file path, or a Remotion project folder (generated sequence)")
    parser.add_argument("--output", type=Path, default=Path("./parallax-output"), help="Where to put results (default: ./parallax-output)")
    parser.add_argument("--polish", choices=list(POLISH_TIERS), default=None, help=f"Smoothness tier for parallax (default: {DEFAULT_POLISH}). Ignored in clone mode.")
    # Advanced flags — sensible defaults, never required.
    parser.add_argument("--profile", action="append", choices=list(OUTPUT_PROFILES), default=None, help="Generate only this output profile (repeatable; default: all)")
    parser.add_argument("--poster-frame", type=int, default=None, help=f"1-based frame number to use as the poster (default: {FRAME_START_INDEX})")
    parser.add_argument("--max-output-bytes", type=int, default=None, help="Fail the build if generated frames exceed this many bytes")
    parser.add_argument("--max-source-bytes", type=int, default=media_probe.DEFAULT_MAX_SOURCE_BYTES, help="Reject source videos larger than this (default 2 GiB)")
    parser.add_argument("--contact-sheet", action="store_true", help="Also generate a tiled contact-sheet preview image")
    parser.add_argument("--format", choices=["webp", "avif", "jpg", "png"], default=None, help=f"Frame format (default {DEFAULT_FORMAT})")
    parser.add_argument("--quality", type=int, default=None, help=f"Codec quality (default {DEFAULT_QUALITY})")
    parser.add_argument("--force", action="store_true", help="Rebuild even if an identical build already exists")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be done without writing anything")
    parser.add_argument("--config", type=Path, default=None, help="Path to parallax.config.json (default: ./parallax.config.json if present)")
    args = parser.parse_args()

    # Layer precedence: CLI > project config > defaults.
    from config import apply_config
    apply_config(args)
    if args.polish is None:
        args.polish = DEFAULT_POLISH

    kind = detect_input_type(args.input)
    if kind == "url":
        clone_flow(args.input, args.output)
    elif kind == "video":
        video_flow(Path(args.input), args.output, args.polish, args)
    elif kind == "remotion":
        remotion_flow(Path(args.input), args.output, args.polish, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
