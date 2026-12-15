#!/usr/bin/env python3
"""End-to-end pipeline: turn a JSON narration script into a verified MP4.

Usage:
    python scripts/make_video.py --script examples/demo-3-beats.json
    python scripts/make_video.py --script path/to/your.json --output out/my-video.mp4

The JSON schema is documented in `examples/SCHEMA.md`.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "project-template"
DEFAULT_VOICE = "zh-CN-XiaoyiNeural"
DEFAULT_RATE = "+8%"
DEFAULT_PITCH = "+8Hz"
DEFAULT_SPEED = 1.32


def safe_ident(s):
    """Replace anything that is not [A-Za-z0-9_] with ``_``."""
    out = []
    for ch in s:
        out.append(ch if (ch.isalnum() or ch == "_") else "_")
    return "".join(out) or "video"


def comp_name_for(s):
    """Composition name safe for JSX identifiers: PascalCase, no dashes/dots."""
    parts = safe_ident(s).split("_")
    return "".join(p.capitalize() for p in parts if p)


def probe_duration(path):
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def generate_tts(script, audio_dir):
    import asyncio
    import edge_tts

    audio_dir.mkdir(parents=True, exist_ok=True)
    voice = script.get("voice", DEFAULT_VOICE)
    rate = script.get("rate", DEFAULT_RATE)
    pitch = script.get("pitch", DEFAULT_PITCH)
    speed = float(script.get("speed", DEFAULT_SPEED))
    beats = script["beats"]

    async def synth_one(beat_id, text):
        out = audio_dir / f"beat-{beat_id:02d}.mp3"
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        await communicate.save(str(out))
        return out

    async def synth_all():
        await asyncio.gather(*[synth_one(b["id"], b["narration"]) for b in beats])

    asyncio.run(synth_all())

    enriched = []
    for b in beats:
        d = probe_duration(audio_dir / f"beat-{b['id']:02d}.mp3") + 0.25
        enriched.append({
            "id": b["id"], "chapter": b["chapter"], "stage": b["stage"],
            "narration": b["narration"], "caption": b["caption"],
            "durationSec": round(max(1.9, d), 3),
        })
    return enriched


def write_data_files(name, beats, speed):
    data_dir = TEMPLATE / "src" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    name_id_upper = safe_ident(name).upper()

    durations_path = data_dir / f"{name}Durations.json"
    durations_path.write_text(
        json.dumps([b["durationSec"] for b in beats], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    raw_lines = []
    for b in beats:
        n = b["narration"].replace("\\", "\\\\").replace("\"", "\\\"")
        c = b["caption"].replace("\\", "\\\\").replace("\"", "\\\"")
        raw_lines.append(
            "  [" + str(b["chapter"]) + ", " + str(b["stage"]) + ", \"" + n + "\", \"" + c + "\"],"
        )
    raw = "\n".join(raw_lines)

    beats_path = data_dir / f"{name}Beats.ts"
    beats_ts = (
        "import durations from \"./" + name + "Durations.json\";\n"
        "import type { NovelBeat } from \"./novelBeats\";\n\n"
        "const RAW: Array<[number, number, string, string]> = [\n" + raw + "\n];\n"
        "const SPEED = " + str(speed) + ";\n"
        "export const " + name_id_upper + "_BEATS: NovelBeat[] = RAW.map((r, i) => ({\n"
        "  id: i + 1, chapter: r[0], stage: r[1], narration: r[2], caption: r[3],\n"
        "  durationSec: Math.max(1.9, (durations[i] ?? 4) / SPEED),\n"
        "}));\n"
        "export const " + name_id_upper + "_SPEED = SPEED;\n"
        "export const " + name_id_upper + "_TOTAL_SECONDS = " + name_id_upper + "_BEATS.reduce((s, b) => s + b.durationSec, 0);\n"
        "export const " + name_id_upper + "_TOTAL_FRAMES = Math.ceil(" + name_id_upper + "_TOTAL_SECONDS * 30);\n"
    )
    beats_path.write_text(beats_ts, encoding="utf-8")
    return name_id_upper


def write_composition(name, name_id_upper, comp_name):
    comp_dir = TEMPLATE / "src" / "compositions"
    comp_path = comp_dir / f"{comp_name}Horizontal.tsx"
    template = (Path(__file__).parent / "_template.tsx").read_text(encoding="utf-8")
    rendered = (
        template
        .replace("__NAME__", name)
        .replace("__NAME_CAP__", comp_name)
        .replace("__NAME_UPPER__", name.upper())
        .replace("__NAME_ID_UPPER__", name_id_upper)
    )
    comp_path.write_text(rendered, encoding="utf-8")
    return comp_path


def patch_root(name, name_id_upper, comp_name):
    """Append a new composition to src/Root.tsx idempotently.

    Handles both the singular JSX form ``() => (<Composition .../>)`` and the
    fragment form ``() => (<>...</>)``. The new composition and its frame
    import are inserted after the last existing import and before the closing
    ``</>`` of the fragment.
    """
    root_path = TEMPLATE / "src" / "Root.tsx"
    src = root_path.read_text(encoding="utf-8")
    comp_id = f"{comp_name}Horizontal"

    if f'id="{comp_id}"' in src:
        return root_path  # already registered; idempotent.

    new_import_comp = f'import {{{comp_id}}} from "./compositions/{comp_id}";'
    new_import_total = f'import {{{name_id_upper}_TOTAL_FRAMES}} from "./data/{name}Beats";'

    lines = src.split("\n")
    last_import_i = -1
    for i, line in enumerate(lines):
        stripped = line.rstrip()
        if line.startswith("import ") and stripped.endswith(";"):
            last_import_i = i

    if last_import_i == -1:
        lines.insert(0, new_import_total)
        lines.insert(0, new_import_comp)
    else:
        joined = "\n".join(lines)
        if new_import_comp not in joined:
            lines.insert(last_import_i + 1, new_import_comp)
            last_import_i += 1
        if new_import_total not in joined:
            lines.insert(last_import_i + 1, new_import_total)
            last_import_i += 1
    src = "\n".join(lines)

    # If the existing JSX is the singular ``(<Composition .../>)`` form, wrap
    # it in a fragment so multiple compositions can coexist.
    if "<>" not in src:
        m = re.search(r"<Composition\b[^/>]*/>", src, re.DOTALL)
        if m:
            existing = m.group(0)
            src = src.replace(existing, "<>\n    " + existing + "\n  </>", 1)

    new_comp = (
        f'    <Composition id="{comp_id}" '
        f"component={{{comp_id}}} "
        f"durationInFrames={{{name_id_upper}_TOTAL_FRAMES}} "
        'fps={30} width={1920} height={1080}/>\n  '
    )
    if "</>" in src:
        src = src.replace("</>", new_comp + "</>", 1)
    else:
        raise SystemExit(
            "Could not locate a </> fragment in src/Root.tsx. "
            "Edit it manually to register the composition."
        )

    root_path.write_text(src, encoding="utf-8")
    return root_path


def render(comp_name, output):
    composition = f"{comp_name}Horizontal"
    output.parent.mkdir(parents=True, exist_ok=True)
    env = {
        **subprocess.os.environ,
        "NODE_OPTIONS": "--max-old-space-size=8192",
        "PYTHONIOENCODING": "utf-8",
    }
    cmd = [
        "npm.cmd", "exec", "--", "remotion", "render", "src/index.ts",
        composition, str(output), "--concurrency=1", "--codec=h264", "--crf=18",
    ]
    res = subprocess.run(cmd, cwd=str(TEMPLATE), env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0:
        out = (res.stdout or b"").decode("utf-8", errors="replace")
        err = (res.stderr or b"").decode("utf-8", errors="replace")
        print(out[-2000:])
        print(err[-2000:])
        raise SystemExit("remotion render failed")
    return output


def validate(video, contact_sheet):
    """Run ffprobe + blackdetect + volumedetect and write a 4x4 contact sheet.

    The contact sheet pulls 16 evenly-spaced frames so it works for any video
    length (5s demo and 130s tutorial alike).
    """
    contact_sheet.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-show_entries", "format=duration,bit_rate", "-of", "default=nw=1", str(video),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(video), "-vf", "blackdetect=d=0.08:pix_th=0.10",
        "-an", "-f", "null", "-",
    ], check=True)
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video),
         "-af", "volumedetect", "-vn", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    for line in res.stderr.splitlines():
        if "mean_volume" in line or "max_volume" in line:
            print(line.strip())
    duration = probe_duration(video)
    # Always aim for 16 evenly-spaced frames; cap sample interval at 8s.
    interval = max(0.25, duration / 16.0)
    interval = min(interval, 8.0)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(video), "-vf", f"fps=1/{interval:.3f},scale=480:270,tile=4x4",
        "-frames:v", "1", "-y", str(contact_sheet),
    ], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True, help="path to JSON script")
    ap.add_argument("--name", help="composition name (default: derived from JSON name)")
    ap.add_argument("--output", help="output MP4 path (default: out/{name}.mp4)")
    ap.add_argument("--skip-render", action="store_true",
                    help="only generate TTS + data + composition (no render)")
    args = ap.parse_args()

    script_path = Path(args.script)
    script = json.loads(script_path.read_text(encoding="utf-8-sig"))
    name = args.name or script.get("name") or script_path.stem.replace(" ", "-").lower()
    comp_name = comp_name_for(name)
    output = (Path(args.output).resolve() if args.output else (ROOT / "out" / f"{name}.mp4").resolve())
    print(f"\n=== make_video: {name} -> {comp_name}Horizontal ===")
    print(f"beats: {len(script['beats'])}")

    audio_dir = TEMPLATE / "public" / f"audio-{name}"
    print("\n[1/6] Generating TTS...")
    beats = generate_tts(script, audio_dir)
    print(f"      wrote {len(beats)} MP3s to {audio_dir}")

    print("\n[2/6] Writing Remotion data files...")
    speed = float(script.get("speed", DEFAULT_SPEED))
    name_id_upper = write_data_files(name, beats, speed)

    print("\n[3/6] Generating composition wrapper...")
    write_composition(name, name_id_upper, comp_name)
    print(f"      project-template/src/compositions/{comp_name}Horizontal.tsx")

    print("\n[4/6] Registering composition in Root.tsx...")
    patch_root(name, name_id_upper, comp_name)

    if args.skip_render:
        print("\n[skip-render] DONE.")
        return

    print("\n[5/6] Rendering...")
    render(comp_name, output)
    print(f"      wrote {output}")

    print("\n[6/6] Validating...")
    validate(output, output.parent / f"{name}-contact.png")
    print(f"      contact sheet: {output.parent / f'{name}-contact.png'}")
    print("\nDONE.")


if __name__ == "__main__":
    main()
