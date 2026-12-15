#!/usr/bin/env python3
"""Local frame inspection and sprite export; remote operations belong to the MCP host."""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def new_dir(path):
    path = Path(path)
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError(f"Output is not an empty directory: {path}")
    path.mkdir(parents=True, exist_ok=True)
    return path


def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{command[0]} failed: {result.stderr[-2000:]}")
    return result.stdout


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("Expected a positive integer.")
    return number


def dimensions(value):
    try:
        parts = tuple(map(int, value.lower().split("x")))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use 128 or 128x128.") from exc
    if len(parts) == 1:
        parts *= 2
    if len(parts) != 2 or min(parts) < 1:
        raise argparse.ArgumentTypeError("Use positive dimensions, e.g. 128x128.")
    return parts


def inspect_video(args):
    for binary in ("ffmpeg", "ffprobe"):
        if not shutil.which(binary):
            raise ValueError(f"Install {binary} and put it on PATH.")
    video = Path(args.video).resolve()
    probe = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_streams", "-show_frames", "-show_entries",
        "stream=width,height:frame=best_effort_timestamp_time,pkt_duration_time,duration_time",
        "-of", "json", str(video)]))
    frames = probe.get("frames", [])
    if len(frames) < 2 or len(frames) > args.max_frames:
        raise ValueError(f"Need 2..{args.max_frames} frames; got {len(frames)}. Trim the video or raise --max-frames.")
    times = [float(f["best_effort_timestamp_time"]) for f in frames]
    if not all(math.isfinite(t) for t in times) or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("Missing or non-increasing presentation timestamps; cannot infer faithful timing.")
    start = times[0]
    times = [t - start for t in times]
    try:
        tail = float(frames[-1].get("duration_time", frames[-1].get("pkt_duration_time")))
    except (TypeError, ValueError):
        tail = times[-1] - times[-2]
    if not math.isfinite(tail) or tail <= 0:
        tail = times[-1] - times[-2]
    out = new_dir(args.out)
    raw = out / "frames"
    raw.mkdir()
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video),
         "-map", "0:v:0", "-fps_mode", "passthrough", str(raw / "%06d.png")])
    paths = sorted(raw.glob("*.png"))
    if len(paths) != len(frames):
        raise ValueError("Decoded frame count differs from probed timestamps; do not use this export.")
    with Image.open(paths[0]) as image:
        width, height = image.size
    records = []
    timeline = times + [times[-1] + tail]
    for i, path in enumerate(paths):
        with Image.open(path) as image:
            if image.size != (width, height):
                raise ValueError("Source frame dimensions change within the video.")
        records.append({"index": i, "file": f"frames/{path.name}", "timeSeconds": times[i],
                        "durationSeconds": timeline[i + 1] - timeline[i]})
    write_json(out / "inspection.json", {"version": 1, "sourceVideo": video.name,
        "sourceSha256": hashlib.sha256(video.read_bytes()).hexdigest(), "canvas": {"w": width, "h": height},
        "frameCount": len(records), "durationSeconds": timeline[-1], "frames": records})
    per_page = args.columns * args.rows
    thumb_w, thumb_h = args.thumb, max(1, round(args.thumb * height / width))
    for first in range(0, len(paths), per_page):
        page = paths[first:first + per_page]
        sheet = Image.new("RGB", (args.columns * thumb_w, math.ceil(len(page) / args.columns) * (thumb_h + 22)), "#262833")
        draw = ImageDraw.Draw(sheet)
        for j, path in enumerate(page):
            x, y = j % args.columns * thumb_w, j // args.columns * (thumb_h + 22)
            with Image.open(path) as image:
                sheet.paste(image.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.NEAREST), (x, y))
            draw.text((x + 4, y + thumb_h + 4), f"{first+j} | {times[first+j]:.3f}s", fill="white")
        sheet.save(out / f"contact-{first:06d}.png")
    return {"inspection": str(out / "inspection.json"), "frames": len(paths)}


def prepare(args):
    path = Path(args.inspection)
    inspection = read_json(path)
    records = inspection["frames"]
    indices = [int(x.strip()) for x in args.frames.split(",")]
    if len(indices) < 2 or min(indices) < 0 or any(b <= a for a, b in zip(indices, indices[1:])):
        raise ValueError("Select at least two unique, strictly increasing nonnegative frame indices.")
    if args.end_frame <= indices[-1] or args.end_frame > len(records):
        raise ValueError("--end-frame is exclusive, after the last selected frame, and at most frameCount.")
    width, height = inspection["canvas"]["w"], inspection["canvas"]["h"]
    columns = min(args.columns, len(indices))
    rows = math.ceil(len(indices) / columns)
    sheet = Image.new("RGBA", (columns * width, rows * height))
    first_time = records[indices[0]]["timeSeconds"]
    selected = []
    for j, i in enumerate(indices):
        frame_path = (path.parent / records[i]["file"]).resolve()
        if not frame_path.is_relative_to(path.parent.resolve()):
            raise ValueError("Frame path escapes the inspection directory.")
        with Image.open(frame_path) as raw:
            image = raw.convert("RGBA")
        if image.size != (width, height):
            raise ValueError("Frame dimensions differ from inspection metadata.")
        sheet.paste(image, (j % columns * width, j // columns * height))
        following = indices[j + 1] if j + 1 < len(indices) else args.end_frame
        next_time = records[following]["timeSeconds"] if following < len(records) else inspection["durationSeconds"]
        duration = round((next_time - first_time) * 1000) - round((records[i]["timeSeconds"] - first_time) * 1000)
        if duration < 1:
            raise ValueError("Selected pose duration must be at least one millisecond.")
        selected.append({"sourceFrameIndex": i, "sourceTimeSeconds": records[i]["timeSeconds"], "durationMs": duration})
    out = new_dir(args.out)
    sheet.save(out / "source-sheet.png")
    write_json(out / "selection.json", {"version": 1, "sourceVideo": inspection["sourceVideo"],
        "sourceSha256": inspection.get("sourceSha256"), "canvas": {"w": width, "h": height},
        "columns": columns, "rows": rows, "frameCount": len(selected), "endFrameExclusive": args.end_frame,
        "durationMs": sum(f["durationMs"] for f in selected), "frames": selected})
    return {"manifest": str(out / "selection.json"), "sheet": str(out / "source-sheet.png"), "frames": len(selected)}


def fit_frame(image, size):
    scale = min(size[0] / image.width, size[1] / image.height)
    resized = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    offset = ((size[0] - resized[0]) // 2, (size[1] - resized[1]) // 2)
    result = Image.new("RGBA", size)
    result.paste(image.resize(resized, Image.Resampling.NEAREST), offset)
    return result, {"scale": scale, "offset": list(offset), "resizedCanvas": list(resized)}


def alpha_stats(image):
    alpha = image.getchannel("A")
    hist = alpha.histogram()
    width, height = image.size
    borders = [alpha.crop((0, 0, width, 1)), alpha.crop((0, height - 1, width, height)),
               alpha.crop((0, 0, 1, height)), alpha.crop((width - 1, 0, width, height))]
    return {"alphaMin": alpha.getextrema()[0], "alphaMax": alpha.getextrema()[1],
        "transparentPixels": hist[0], "visiblePixels": width * height - hist[0],
        "partialAlphaPixels": sum(hist[1:255]), "edgeAlphaMax": max(b.getextrema()[1] for b in borders)}


def package(args):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", args.name):
        raise ValueError("Use a filename-safe lowercase --name, e.g. walk-right.")
    manifest = read_json(args.manifest)
    width, height = manifest["canvas"]["w"], manifest["canvas"]["h"]
    columns, rows, records = manifest["columns"], manifest["rows"], manifest["frames"]
    if not records or len(records) != manifest["frameCount"] or len(records) > columns * rows:
        raise ValueError("Invalid frame count in selection manifest.")
    with Image.open(args.alpha_sheet) as raw:
        if "A" not in raw.getbands() and "transparency" not in raw.info:
            raise ValueError("Input sheet has no alpha or transparency metadata.")
        sheet = raw.convert("RGBA")
    if sheet.size != (columns * width, rows * height):
        raise ValueError("Alpha sheet geometry changed; require the original full-resolution grid.")
    native, small, validations = [], [], []
    for j in range(len(records)):
        x, y = j % columns * width, j // columns * height
        frame = sheet.crop((x, y, x + width, y + height))
        native_stats = alpha_stats(frame)
        if native_stats["alphaMax"] == 0 or native_stats["transparentPixels"] == 0:
            raise ValueError(f"Frame {j} is empty or opaque; inspect background removal.")
        resized, transform = fit_frame(frame, args.cell)
        stats = alpha_stats(resized)
        if stats["alphaMax"] == 0 or stats["transparentPixels"] == 0:
            raise ValueError(f"Frame {j} loses its subject or transparency at the target size.")
        native.append(frame)
        small.append(resized)
        validations.append({"frame": j, "native": native_stats, "export": stats})
    cw, ch = args.cell
    origin = {"x": cw / 2, "y": ch, "basis": "unverified bottom-center default; choose a gameplay anchor"}
    if args.origin:
        ox, oy = map(float, args.origin.split(","))
        if not all(math.isfinite(v) for v in (ox, oy)) or not (0 <= ox <= cw and 0 <= oy <= ch):
            raise ValueError("Origin must be finite and inside the output cell.")
        origin = {"x": ox, "y": oy, "basis": "user/agent-supplied shared origin"}
    durations = [int(r["durationMs"]) for r in records]
    if any(d < 1 for d in durations):
        raise ValueError("Invalid source duration in manifest.")
    if args.fps:
        durations = [round((j+1)*1000/args.fps) - round(j*1000/args.fps) for j in range(len(records))]
    archive = Path(str(args.out) + ".zip")
    if archive.exists():
        raise ValueError(f"Archive exists: {archive}; choose a new output path.")
    out = new_dir(args.out)
    (out / "frames").mkdir()
    (out / "frames-native").mkdir()
    atlas = Image.new("RGBA", (columns * cw, rows * ch))
    entries = {}
    for j, (image, original, record) in enumerate(zip(small, native, records)):
        name = f"{args.name}_{j:02d}.png"
        image.save(out / "frames" / name)
        original.save(out / "frames-native" / name)
        x, y = j % columns * cw, j // columns * ch
        atlas.paste(image, (x, y))
        entries[name] = {"frame": {"x": x, "y": y, "w": cw, "h": ch}, "rotated": False,
            "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": cw, "h": ch},
            "sourceSize": {"w": cw, "h": ch}, "duration": durations[j], **record}
    atlas.save(out / f"{args.name}-sheet.png")
    sheet.save(out / f"{args.name}-sheet-native.png")
    write_json(out / f"{args.name}.json", {"frames": entries, "meta": {
        "image": f"{args.name}-sheet.png", "format": "RGBA8888", "size": {"w": atlas.width, "h": atlas.height},
        "scale": "1", "frameTags": [{"name": args.name, "from": 0, "to": len(records)-1, "direction": "forward"}]},
        "animation": {"name": args.name, "loop": not args.no_loop, "durationMs": sum(durations), "origin": origin,
        "registration": "Shared source canvas; no independent crop or centering.", "resize": transform, "source": manifest}})
    preview = []
    zoom = max(1, min(3, 512 // max(args.cell)))
    for image in small:
        bg = Image.new("RGBA", args.cell, "#d3dfdc")
        draw = ImageDraw.Draw(bg)
        for y in range(0, ch, 8):
            for x in range(0, cw, 8):
                if (x // 8 + y // 8) % 2:
                    draw.rectangle((x, y, x + 7, y + 7), fill="#e6eeea")
        bg.alpha_composite(image)
        preview.append(bg.convert("RGB").resize((cw * zoom, ch * zoom), Image.Resampling.NEAREST))
    options = {} if args.no_loop else {"loop": 0}
    preview[0].save(out / "preview.gif", save_all=True, append_images=preview[1:],
        duration=[max(10, round(d/10)*10) for d in durations], disposal=2, **options)
    small[0].save(out / "preview-transparent.webp", save_all=True, append_images=small[1:],
        duration=durations, lossless=True, loop=1 if args.no_loop else 0)
    distinct = len({im.tobytes() for im in small})
    warnings = []
    if any(v["native"]["edgeAlphaMax"] > 0 for v in validations):
        warnings.append("A source frame touches the canvas edge; inspect for clipping.")
    if distinct < len(small):
        warnings.append("Some exported poses are identical; verify these are intentional holds.")
    if not args.origin:
        warnings.append("Gameplay origin has not been measured.")
    write_json(out / "validation.json", {"frameCount": len(small), "distinctFrames": distinct,
        "structuralValidation": "passed", "visualReview": "required", "gameplayTest": "not performed",
        "warnings": warnings, "frames": validations})
    (out / "README.txt").write_text(
        f"{args.name}\n\n{len(small)} transparent RGBA frames; {cw} x {ch} cells; {columns} columns x {rows} rows.\n"
        "Read left-to-right then top-to-bottom. Trailing cells are padding, not animation frames.\n"
        f"Duration: {sum(durations)} ms. Loop: {not args.no_loop}. JSON durations are milliseconds.\n"
        "Use nearest/point filtering and one shared draw origin. Native frames preserve the source canvas.\n"
        "preview.gif has a baked checkerboard for viewing; PNGs and animated WebP have real alpha.\n"
        "The helper verifies geometry and alpha, not anatomy or seamless motion. Inspect the preview and test in your game.\n",
        encoding="utf-8")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(out.rglob("*")):
            if path.is_file():
                bundle.write(path, Path(out.name) / path.relative_to(out))
    return {"directory": str(out), "archive": str(archive), "frames": len(small), "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Decode frames, measure timestamps, and draw contact sheets.")
    inspect.add_argument("--video", required=True)
    inspect.add_argument("--out", required=True)
    inspect.add_argument("--columns", type=positive, default=6)
    inspect.add_argument("--rows", type=positive, default=8)
    inspect.add_argument("--thumb", type=positive, default=160)
    inspect.add_argument("--max-frames", type=positive, default=2000)
    inspect.set_defaults(func=inspect_video)
    select = commands.add_parser("prepare", help="Build a source sheet from manually selected poses.")
    select.add_argument("--inspection", required=True)
    select.add_argument("--frames", required=True)
    select.add_argument("--end-frame", type=positive, required=True)
    select.add_argument("--columns", type=positive, default=4)
    select.add_argument("--out", required=True)
    select.set_defaults(func=prepare)
    pack = commands.add_parser("package", help="Slice a transparent sheet and export a sprite pack.")
    pack.add_argument("--manifest", required=True)
    pack.add_argument("--alpha-sheet", required=True)
    pack.add_argument("--name", default="walk-right")
    pack.add_argument("--cell", type=dimensions, default=(128, 128))
    pack.add_argument("--origin", help="Shared anchor x,y in output-cell pixels.")
    pack.add_argument("--fps", type=positive, help="Optional fixed FPS; defaults to source timing.")
    pack.add_argument("--no-loop", action="store_true")
    pack.add_argument("--out", required=True)
    pack.set_defaults(func=package)
    args = parser.parse_args()
    if getattr(args, "fps", None) and args.fps > 1000:
        parser.error("--fps must be at most 1000 to retain millisecond timing.")
    try:
        print(json.dumps(args.func(args), indent=2))
    except (ValueError, OSError, KeyError, IndexError, TypeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
