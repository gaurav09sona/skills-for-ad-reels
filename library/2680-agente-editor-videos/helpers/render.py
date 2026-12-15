"""Render a video from an EDL.

Implements the HEURISTICS render pipeline in the correct order:

  1. Per-segment extract with color grade + 30ms audio fades baked in
  2. Lossless -c copy concat into base.mp4
  3. If overlays or subtitles: single filter graph that overlays animations
     (with PTS shift so frame 0 lands at the overlay window start)
     and applies `subtitles` filter LAST → final.mp4

Optionally builds a master SRT from the per-source transcripts + EDL
output-timeline offsets, applies the proven force_style (2-word
UPPERCASE chunks, Helvetica 18 Bold, MarginV=35).

Usage:
    python helpers/render.py <edl.json> -o final.mp4
    python helpers/render.py <edl.json> -o preview.mp4 --preview
    python helpers/render.py <edl.json> -o final.mp4 --build-subtitles
    python helpers/render.py <edl.json> -o final.mp4 --no-subtitles
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    from grade import get_preset, auto_grade_for_clip  # same directory
except Exception:
    def get_preset(name: str) -> str:
        return ""

    def auto_grade_for_clip(video, start=0.0, duration=None, verbose=False):  # type: ignore
        return "eq=contrast=1.03:saturation=0.98", {}


# -------- Subtitle style (bold-overlay, proven at 1920×1080 and 1080×1920) --
#
# MarginV is NOT taste — it is a platform safe-zone rule.
# TikTok / IG Reels / Shorts UI (caption, username, music, right-rail actions)
# covers roughly the bottom ~25–30% of a 1080×1920 frame. Captions placed near
# the bottom edge get clipped or obscured by the UI. libass auto-scales the
# render canvas relative to PlayResY=288, so MarginV=90 lands the caption
# baseline roughly 30% up from the bottom on any aspect — clear of the UI on
# every major vertical-video platform. Do not drop this below ~75 without a
# specific reason.
SUB_FORCE_STYLE = (
    "FontName=Helvetica,FontSize=18,Bold=1,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H00000000,"
    "BorderStyle=1,Outline=2,Shadow=0,"
    "Alignment=2,MarginV=90"
)

# -------- Helpers ------------------------------------------------------------


def run(cmd: list[str], quiet: bool = False) -> None:
    if not quiet:
        print(f"  $ {' '.join(str(c) for c in cmd[:6])}{' …' if len(cmd) > 6 else ''}")
    subprocess.run(cmd, check=True)


def resolve_grade_filter(grade_field: str | None) -> str:
    """The EDL's 'grade' field can be a preset name, a raw ffmpeg filter, or 'auto'.

    Returns the filter string to embed into the per-segment -vf chain.
    For 'auto', returns the sentinel "__AUTO__" which is resolved per-segment.
    """
    if not grade_field:
        return ""
    if grade_field == "auto":
        return "__AUTO__"
    # Preset names are short identifiers, filter strings contain '=' or ','.
    if re.fullmatch(r"[a-zA-Z0-9_\-]+", grade_field):
        try:
            return get_preset(grade_field)
        except KeyError:
            print(f"warning: unknown preset '{grade_field}', using as raw filter")
            return grade_field
    return grade_field


def resolve_path(maybe_path: str, base: Path) -> Path:
    """Resolve a path that may be absolute or relative to `base`."""
    p = Path(maybe_path)
    if p.is_absolute():
        return p
    return (base / p).resolve()


# -------- HDR → SDR tone mapping (HLG / PQ sources) --------------------------
#
# iPhone defaults to HLG HDR in Rec.2020 (and many mirrorless cameras ship PQ).
# If the source is HDR and we only downconvert bit depth (yuv420p10le → yuv420p)
# without tone-mapping, the output is 8-bit but still carries HLG/PQ transfer
# metadata. Players that honor the metadata (screen recorders, most social
# upload re-encodes) interpret 8-bit values in an HDR container and the result
# looks oversaturated / blown out. QuickTime on macOS can hide this locally —
# screen recording and uploaded renders cannot.
#
# Fix: detect HDR via color_transfer and prepend a zscale+tonemap chain to the
# vf graph so the output is clean Rec.709 SDR.

HDR_TRANSFERS = {"smpte2084", "arib-std-b67"}  # PQ (HDR10) and HLG

TONEMAP_CHAIN = (
    "zscale=t=linear:npl=100,"
    "format=gbrpf32le,"
    "zscale=p=bt709,"
    "tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,"
    "format=yuv420p"
)

# Fallback when ffmpeg lacks the zscale filter (libzimg not compiled in, as on
# stock homebrew-core ffmpeg). We can't do proper linear-light tonemapping, but
# HLG is largely SDR-backward-compatible, so a straight 8-bit downconvert plus a
# gentle contrast/saturation lift recovers the flatness without zscale.
TONEMAP_CHAIN_FALLBACK = "format=yuv420p,eq=contrast=1.06:saturation=1.08"


def has_zscale() -> bool:
    """True if this ffmpeg build exposes the zscale filter (needs libzimg)."""
    try:
        out = subprocess.run(
            ["ffmpeg", "-hide_banner", "-filters"],
            capture_output=True, text=True, check=True,
        )
        return " zscale " in out.stdout
    except Exception:
        return False


_HAS_ZSCALE = has_zscale()

# Set by --fast: use Apple videotoolbox hardware encoder + parallel segment
# extraction. Big win for long videos with many cut segments.
FAST = False


def is_hdr_source(video: Path) -> bool:
    """Return True if the source uses a PQ or HLG transfer function."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=color_transfer",
             "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
            capture_output=True, text=True, check=True,
        )
        return out.stdout.strip() in HDR_TRANSFERS
    except subprocess.CalledProcessError:
        return False


def source_fps(video: Path) -> str:
    """Source frame rate as an ffmpeg rate string (e.g. '30/1'). Falls back to
    '24' only if detection fails. Matching the source fps avoids the A/V drift
    that frame-rate conversion (e.g. forcing 24 on a 30fps source) introduces
    across many per-segment extractions."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=r_frame_rate",
             "-of", "default=nw=1:nk=1", str(video)],
            capture_output=True, text=True, check=True,
        )
        val = out.stdout.strip()
        if val and val != "0/0":
            return val
    except Exception:
        pass
    return "24"


def source_fps_float(video: Path) -> float:
    """Source frame rate as a float (e.g. 30.0). Used to quantize each segment's
    duration to a whole number of frames so audio and video end on the exact same
    boundary — otherwise the re-encoded video (whole frames) and the audio (exact
    seconds) drift by up to half a frame per segment and desync accumulates."""
    val = source_fps(video)
    try:
        if "/" in val:
            num, den = val.split("/")
            return float(num) / float(den)
        return float(val)
    except Exception:
        return 30.0


def _rotation_deg(video: Path) -> int:
    """Display rotation in degrees (0/90/180/270). Phones store landscape-coded
    frames + a rotation flag; ffmpeg auto-applies it on decode, so we must too."""
    for entry in ("stream_side_data=rotation", "stream_tags=rotate"):
        try:
            out = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", entry, "-of", "default=nw=1:nk=1", str(video)],
                capture_output=True, text=True, check=True,
            )
            line = out.stdout.strip().splitlines()
            if line and line[0].strip():
                return abs(int(float(line[0]))) % 360
        except Exception:
            continue
    return 0


def is_portrait_source(video: Path) -> bool:
    """Return True if the DISPLAYED video is portrait (height > width).

    Accounts for rotation metadata: a 1920x1080 stream flagged 90/270 actually
    displays as 1080x1920 (portrait)."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height",
             "-of", "csv=p=0", str(video)],
            capture_output=True, text=True, check=True,
        )
        nums = [int(x) for x in out.stdout.strip().split(",") if x.strip()]
        w, h = nums[0], nums[1]
        if _rotation_deg(video) in (90, 270):
            w, h = h, w
        return h > w
    except Exception:
        return False


# -------- Per-segment extraction (Rule 2 + Rule 3) --------------------------


def extract_segment(
    source: Path,
    seg_start: float,
    duration: float,
    grade_filter: str,
    out_path: Path,
    preview: bool = False,
    draft: bool = False,
) -> None:
    """Extract a cut range as its own MP4 with grade + 30ms audio fades baked in.

    `-ss` before `-i` for fast accurate seeking. Scale to 1080p from 4K.
    Portrait sources (height > width) are scaled by height to preserve orientation.

    Quality ladder:
      - final (default): 1080p libx264 fast CRF 20
      - preview:         1080p libx264 medium CRF 22 (evaluable for QC)
      - draft:           720p libx264 ultrafast CRF 28 (cut-point check only)
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)

    portrait = is_portrait_source(source)
    if draft:
        scale = "scale=-2:1280" if portrait else "scale=1280:-2"
    else:
        scale = "scale=-2:1920" if portrait else "scale=1920:-2"

    vf_parts: list[str] = []
    if is_hdr_source(source):
        vf_parts.append(TONEMAP_CHAIN if _HAS_ZSCALE else TONEMAP_CHAIN_FALLBACK)
    vf_parts.append(scale)
    if grade_filter:
        vf_parts.append(grade_filter)
    vf = ",".join(vf_parts)

    # Quantize the segment duration to a whole number of frames at the source fps.
    # The video is re-encoded at fixed fps (whole frames only); if the audio is cut
    # to the raw second-accurate `duration`, each segment's audio and video differ by
    # up to half a frame, and over many segments that desync accumulates audibly.
    # Snapping both to the same frame-aligned `target` keeps every cut in sync.
    fps_f = source_fps_float(source)
    n_frames = max(1, round(duration * fps_f))
    target = n_frames / fps_f

    # 30ms audio fades at both edges (Rule 3) — prevent pops. `apad` then the exact
    # `-t target` guarantee the audio stream is exactly as long as the video frames.
    fade_out_start = max(0.0, target - 0.03)
    af = (
        f"afade=t=in:st=0:d=0.03,"
        f"afade=t=out:st={fade_out_start:.3f}:d=0.03,apad"
    )

    if draft:
        preset, crf = "ultrafast", "28"
    elif preview:
        preset, crf = "medium", "22"
    else:
        preset, crf = "fast", "20"

    if FAST:
        # Apple hardware encoder — ~3x faster than libx264 on Apple Silicon.
        bitrate = "5M" if draft else ("8M" if preview else "12M")
        vcodec = ["-c:v", "h264_videotoolbox", "-b:v", bitrate]
    else:
        vcodec = ["-c:v", "libx264", "-preset", preset, "-crf", crf]

    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{seg_start:.3f}",
        "-i", str(source),
        "-vf", vf,
        "-af", af,
        "-frames:v", str(n_frames),       # exact video length (whole frames)
        *vcodec,
        "-pix_fmt", "yuv420p", "-r", source_fps(source), "-vsync", "cfr",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{target:.6f}",            # audio bounded to the same frame-aligned span
        "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def extract_all_segments(
    edl: dict,
    edit_dir: Path,
    preview: bool,
    draft: bool = False,
) -> list[Path]:
    """Extract every EDL range into edit_dir/clips_graded/seg_NN.mp4.
    Returns the ordered list of segment paths.

    If the EDL `grade` is "auto", analyze each segment range with
    `auto_grade_for_clip` and apply a per-segment subtle correction.
    Otherwise, apply the same preset/raw filter to every segment.
    """
    resolved = resolve_grade_filter(edl.get("grade"))
    is_auto = resolved == "__AUTO__"
    clips_dir = edit_dir / (
        "clips_draft" if draft else ("clips_preview" if preview else "clips_graded")
    )
    clips_dir.mkdir(parents=True, exist_ok=True)

    ranges = edl["ranges"]
    sources = edl["sources"]

    seg_paths: list[Path] = [None] * len(ranges)  # type: ignore[list-item]
    print(f"extracting {len(ranges)} segment(s) → {clips_dir.name}/")
    if is_auto:
        print("  (auto-grade per segment: analyzing each range)")

    def _extract_one(i: int, r: dict) -> None:
        src_name = r["source"]
        src_path = resolve_path(sources[src_name], edit_dir)
        # Snap cut points to the source frame grid BEFORE cutting (Rule 13).
        # Video is CFR — it can only cut on whole frames — but audio is continuous.
        # If a segment START is a fractional time, the video lands on the nearest
        # frame while the audio starts at the exact time, so per-segment they differ
        # by up to half a frame; over many cuts this accumulates into seconds of
        # progressive A/V drift (lip-sync visibly off, worst near the end). Snapping
        # both edges to k/fps makes each segment an exact whole number of frames whose
        # audio duration matches the video duration → zero drift.
        fps_f = source_fps_float(src_path)
        start = round(float(r["start"]) * fps_f) / fps_f
        end = round(float(r["end"]) * fps_f) / fps_f
        duration = end - start
        out_path = clips_dir / f"seg_{i:04d}_{src_name}.mp4"
        if is_auto:
            seg_filter, _stats = auto_grade_for_clip(src_path, start=start, duration=duration, verbose=False)
        else:
            seg_filter = resolved
        extract_segment(src_path, start, duration, seg_filter, out_path, preview=preview, draft=draft)
        seg_paths[i] = out_path

    if FAST and len(ranges) > 1:
        import os
        from concurrent.futures import ThreadPoolExecutor
        workers = min(6, max(2, (os.cpu_count() or 4) - 2))
        print(f"  fast mode: {workers} parallel workers + hardware encoder")
        done = [0]
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_extract_one, i, r) for i, r in enumerate(ranges)]
            for f in futs:
                f.result()
                done[0] += 1
                if done[0] % 25 == 0 or done[0] == len(ranges):
                    print(f"    {done[0]}/{len(ranges)} segments", flush=True)
    else:
        for i, r in enumerate(ranges):
            note = r.get("beat") or r.get("note") or ""
            print(f"  [{i:02d}] {r['source']}  {float(r['start']):7.2f}-{float(r['end']):7.2f}  {note}")
            _extract_one(i, r)

    return seg_paths


# -------- Lossless concat ----------------------------------------------------


def concat_segments(segment_paths: list[Path], out_path: Path, edit_dir: Path) -> None:
    """Concat via the concat demuxer with `-c copy` (lossless, no double-encode).

    This produces the correct VIDEO timeline. The concatenated AUDIO here is throwaway:
    each per-segment AAC carries ~20-30ms encoder priming and `-c copy` keeps all of it,
    so the audio drifts ~one frame per cut (up to ~1s by the tail). `main()` therefore
    discards this audio immediately after — see `build_synced_audio`/`replace_audio`,
    which rebuild the audio from source in one pass and mux it over this video (Rule 13).
    Video stays `-c:v copy` so the overlay/subtitle passes downstream are unaffected."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Concat list keyed to this output's base name → safe under concurrent renders.
    concat_list = edit_dir / f"_concat_{out_path.stem}.txt"
    concat_list.write_text("".join(f"file '{p.resolve()}'\n" for p in segment_paths))

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c", "copy",
        "-movflags", "+faststart",
        str(out_path),
    ]
    print(f"concat → {out_path.name}")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    concat_list.unlink(missing_ok=True)


# -------- Frame-synced audio rebuild (Rule 13) -------------------------------


def build_synced_audio(edl: dict, edit_dir: Path, out_audio: Path) -> None:
    """Rebuild the timeline audio from the SOURCE(s) in ONE pass and write PCM.

    Why: the per-segment pipeline encodes each cut to its own AAC clip; every clip
    carries ~20-30ms of encoder priming/padding, and a `-c copy` concat keeps all of
    it, so the audio drifts LATER than the video by ~one frame per cut — up to a full
    second of progressive lip-sync error by the end of a 35-cut talking-head edit.

    Fix: cut the audio straight from the source with sample-accurate `atrim`, snapping
    every boundary to the same frame grid the video segments use, then concat and
    encode it a SINGLE time. The result tracks the video frame-for-frame (measured 0ms
    drift end-to-end). This track replaces base.mp4's drifted audio before compositing.
    Tiny 8ms edge fades keep cut joins click-free without touching the voice timbre."""
    sources = edl["sources"]
    ranges = edl["ranges"]
    src_names = list(sources.keys())
    src_paths = {n: resolve_path(sources[n], edit_dir) for n in src_names}
    fps_by = {n: source_fps_float(src_paths[n]) for n in src_names}
    in_idx = {n: i for i, n in enumerate(src_names)}

    inputs: list[str] = []
    for n in src_names:
        inputs += ["-i", str(src_paths[n])]

    parts, labels = [], []
    for i, r in enumerate(ranges):
        n = r["source"]
        fps = fps_by[n]
        s = round(float(r["start"]) * fps) / fps   # snap to frame grid (match video)
        e = round(float(r["end"]) * fps) / fps
        fo = max(0.0, (e - s) - 0.008)
        parts.append(
            f"[{in_idx[n]}:a]atrim=start={s:.6f}:end={e:.6f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.008,afade=t=out:st={fo:.6f}:d=0.008[a{i}]"
        )
        labels.append(f"[a{i}]")
    parts.append("".join(labels) + f"concat=n={len(ranges)}:v=0:a=1[aout]")

    fc_file = edit_dir / f"_audsync_{out_audio.stem}.txt"
    fc_file.write_text(";\n".join(parts))
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-/filter_complex", str(fc_file),
        "-map", "[aout]", "-c:a", "pcm_s16le", "-ar", "48000",
        str(out_audio),
    ]
    print(f"  rebuilding frame-synced audio ({len(ranges)} segs, single pass)")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    fc_file.unlink(missing_ok=True)


def replace_audio(video_in: Path, audio_in: Path, out_path: Path) -> None:
    """Mux the frame-synced PCM audio over base.mp4's video (video copied as-is)."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_in), "-i", str(audio_in),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


# -------- Master SRT (Rule 5) ------------------------------------------------


PUNCT_BREAK = set(".,!?;:")


def _srt_timestamp(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    h, rem = divmod(total_ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _words_in_range(transcript: dict, t_start: float, t_end: float) -> list[dict]:
    out: list[dict] = []
    for w in transcript.get("words", []):
        if w.get("type") != "word":
            continue
        ws = w.get("start")
        we = w.get("end")
        if ws is None or we is None:
            continue
        if we <= t_start or ws >= t_end:
            continue
        out.append(w)
    return out


def build_master_srt(edl: dict, edit_dir: Path, out_path: Path) -> None:
    """Build an output-timeline SRT from per-source transcripts.

    - 2-word chunks (break on any punctuation in between)
    - UPPERCASE text
    - Output times computed as word.start - segment_start + segment_offset
    """
    transcripts_dir = edit_dir / "transcripts"
    sources = edl["sources"]

    entries: list[tuple[float, float, str]] = []
    seg_offset = 0.0

    for r in edl["ranges"]:
        src_name = r["source"]
        seg_start = float(r["start"])
        seg_end = float(r["end"])
        seg_duration = seg_end - seg_start

        tr_path = transcripts_dir / f"{src_name}.json"
        if not tr_path.exists():
            print(f"  no transcript for {src_name}, skipping captions for this segment")
            seg_offset += seg_duration
            continue

        transcript = json.loads(tr_path.read_text())
        words_in_seg = _words_in_range(transcript, seg_start, seg_end)

        # Group into 2-word chunks, break on punctuation
        chunks: list[list[dict]] = []
        current: list[dict] = []
        for w in words_in_seg:
            text = (w.get("text") or "").strip()
            if not text:
                continue
            current.append(w)
            # Break if the current text ends in punctuation or we hit 2 words
            ends_in_punct = bool(text) and text[-1] in PUNCT_BREAK
            if len(current) >= 2 or ends_in_punct:
                chunks.append(current)
                current = []
        if current:
            chunks.append(current)

        for chunk in chunks:
            local_start = max(seg_start, chunk[0].get("start", seg_start))
            local_end = min(seg_end, chunk[-1].get("end", seg_end))
            out_start = max(0.0, local_start - seg_start) + seg_offset
            out_end = max(0.0, local_end - seg_start) + seg_offset
            if out_end <= out_start:
                out_end = out_start + 0.4
            text = " ".join((w.get("text") or "").strip() for w in chunk)
            text = re.sub(r"\s+", " ", text).strip()
            # Strip trailing punctuation for cleaner uppercase look
            text = text.rstrip(",;:")
            text = text.upper()
            entries.append((out_start, out_end, text))

        seg_offset += seg_duration

    # Sort and write as SRT
    entries.sort(key=lambda e: e[0])
    lines: list[str] = []
    for i, (a, b, t) in enumerate(entries, start=1):
        lines.append(str(i))
        lines.append(f"{_srt_timestamp(a)} --> {_srt_timestamp(b)}")
        lines.append(t)
        lines.append("")
    out_path.write_text("\n".join(lines))
    print(f"master SRT → {out_path.name} ({len(entries)} cues)")


# -------- Loudness normalization (social-ready audio) -----------------------


# Social-media standard: -14 LUFS integrated, -1 dBTP peak, LRA 11 LU.
# Matches YouTube / Instagram / TikTok / X / LinkedIn normalization targets.
LOUDNORM_I = -14.0
LOUDNORM_TP = -1.0
LOUDNORM_LRA = 11.0


def measure_loudness(video_path: Path) -> dict[str, str] | None:
    """Run ffmpeg loudnorm first pass and parse the JSON measurement.

    Returns a dict with measured_i, measured_tp, measured_lra, measured_thresh,
    target_offset, or None if measurement failed.
    """
    filter_str = (
        f"loudnorm=I={LOUDNORM_I}:TP={LOUDNORM_TP}:LRA={LOUDNORM_LRA}:print_format=json"
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-nostats",
        "-i", str(video_path),
        "-af", filter_str,
        "-vn", "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    # loudnorm prints the JSON to stderr at the end of the run
    stderr = proc.stderr

    # Find the JSON block — loudnorm output contains a `{ ... }` block
    start = stderr.rfind("{")
    end = stderr.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        data = json.loads(stderr[start : end + 1])
    except json.JSONDecodeError:
        return None
    needed = {"input_i", "input_tp", "input_lra", "input_thresh", "target_offset"}
    if not needed.issubset(data.keys()):
        return None
    return data


def apply_loudnorm_two_pass(
    input_path: Path,
    output_path: Path,
    preview: bool = False,
) -> bool:
    """Run two-pass loudnorm on input_path, write normalized copy to output_path.

    Returns True on success, False if measurement failed (caller should fall
    back to copying the input unchanged).

    In preview mode, skips the measurement pass and uses a one-pass approximation
    for speed. Final mode always does the proper two-pass.
    """
    if preview:
        # One-pass approximation — faster, slightly less accurate.
        filter_str = f"loudnorm=I={LOUDNORM_I}:TP={LOUDNORM_TP}:LRA={LOUDNORM_LRA}"
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-nostats",
            "-i", str(input_path),
            "-c:v", "copy",
            "-af", filter_str,
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart",
            str(output_path),
        ]
        print(f"  loudnorm (1-pass preview) → {output_path.name}")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return True

    # Full two-pass
    print(f"  loudnorm pass 1: measuring {input_path.name}")
    measurement = measure_loudness(input_path)
    if measurement is None:
        print("  loudnorm measurement failed — falling back to 1-pass")
        return apply_loudnorm_two_pass(input_path, output_path, preview=True)

    print(f"    measured: I={measurement['input_i']} LUFS  "
          f"TP={measurement['input_tp']}  LRA={measurement['input_lra']}")

    filter_str = (
        f"loudnorm=I={LOUDNORM_I}:TP={LOUDNORM_TP}:LRA={LOUDNORM_LRA}"
        f":measured_I={measurement['input_i']}"
        f":measured_TP={measurement['input_tp']}"
        f":measured_LRA={measurement['input_lra']}"
        f":measured_thresh={measurement['input_thresh']}"
        f":offset={measurement['target_offset']}"
        f":linear=true"
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-nostats",
        "-i", str(input_path),
        "-c:v", "copy",
        "-af", filter_str,
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(output_path),
    ]
    print(f"  loudnorm pass 2: normalizing → {output_path.name}")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return True


# -------- Final compositing (Rule 1 + Rule 4) -------------------------------


def build_final_composite(
    base_path: Path,
    overlays: list[dict],
    subtitles_path: Path | None,
    out_path: Path,
    edit_dir: Path,
) -> None:
    """Final pass: base → overlays (PTS-shifted) → subtitles LAST → out.

    If there are no overlays and no subtitles, just copy base to out.
    """
    has_overlays = bool(overlays)
    has_subs = subtitles_path is not None and subtitles_path.exists()

    if not has_overlays and not has_subs:
        # Nothing to do — just rename/copy base to final name
        run(["ffmpeg", "-y", "-i", str(base_path), "-c", "copy", str(out_path)], quiet=True)
        return

    inputs: list[str] = ["-i", str(base_path)]
    for ov in overlays:
        ov_path = resolve_path(ov["file"], edit_dir)
        inputs += ["-i", str(ov_path)]

    filter_parts: list[str] = []
    # PTS-shift every overlay so its frame 0 lands at start_in_output
    for idx, ov in enumerate(overlays, start=1):
        t = float(ov["start_in_output"])
        filter_parts.append(f"[{idx}:v]setpts=PTS-STARTPTS+{t}/TB[a{idx}]")

    # Chain overlays on top of base
    current = "[0:v]"
    for idx, ov in enumerate(overlays, start=1):
        t = float(ov["start_in_output"])
        dur = float(ov["duration"])
        end = t + dur
        next_label = f"[v{idx}]"
        filter_parts.append(
            f"{current}[a{idx}]overlay=enable='between(t,{t:.3f},{end:.3f})'{next_label}"
        )
        current = next_label

    # Subtitles LAST — Rule 1
    if has_subs:
        subs_abs = str(subtitles_path.resolve()).replace(":", r"\:").replace("'", r"\'")
        filter_parts.append(
            f"{current}subtitles='{subs_abs}':force_style='{SUB_FORCE_STYLE}'[outv]"
        )
        out_label = "[outv]"
    else:
        # Rename the last overlay output to [outv] for consistency
        if has_overlays:
            filter_parts.append(f"{current}null[outv]")
            out_label = "[outv]"
        else:
            out_label = "[0:v]"

    filter_complex = ";".join(filter_parts)

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", out_label,
        "-map", "0:a",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(out_path),
    ]
    print(f"compositing → {out_path.name}")
    print(f"  overlays: {len(overlays)}, subtitles: {'yes' if has_subs else 'no'}")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


# -------- Main ---------------------------------------------------------------


def main() -> None:
    ap = argparse.ArgumentParser(description="Render a video from an EDL")
    ap.add_argument("edl", type=Path, help="Path to edl.json")
    ap.add_argument("-o", "--output", type=Path, required=True, help="Output video path")
    ap.add_argument(
        "--preview",
        action="store_true",
        help="Preview mode: 1080p, medium, CRF 22 — evaluable for QC, faster than final.",
    )
    ap.add_argument(
        "--draft",
        action="store_true",
        help="Draft mode: 720p, ultrafast, CRF 28 — cut-point verification only.",
    )
    ap.add_argument(
        "--build-subtitles",
        action="store_true",
        help="Build master.srt from transcripts + EDL offsets before compositing",
    )
    ap.add_argument(
        "--no-subtitles",
        action="store_true",
        help="Skip subtitles even if the EDL references one",
    )
    ap.add_argument(
        "--no-loudnorm",
        action="store_true",
        help="Skip audio loudness normalization. Default is on (-14 LUFS, -1 dBTP, LRA 11).",
    )
    ap.add_argument(
        "--fast",
        action="store_true",
        help="Long-video mode: Apple videotoolbox hardware encoder + parallel segment extraction.",
    )
    args = ap.parse_args()

    if args.fast:
        global FAST
        FAST = True

    edl_path = args.edl.resolve()
    if not edl_path.exists():
        sys.exit(f"edl not found: {edl_path}")

    edl = json.loads(edl_path.read_text())
    edit_dir = edl_path.parent
    out_path = args.output.resolve()

    # 1. Extract per-segment (auto-grade per range if EDL grade is "auto")
    segment_paths = extract_all_segments(
        edl, edit_dir, preview=args.preview, draft=args.draft
    )

    # 2. Concat → base. Name the temp per OUTPUT so two renders running at once
    # (e.g. re-rendering several videos) never clobber each other's base/concat list.
    tier = "draft" if args.draft else ("preview" if args.preview else "final")
    base_path = edit_dir / f"base_{out_path.stem}_{tier}.mp4"
    concat_segments(segment_paths, base_path, edit_dir)

    # 2b. Replace the concatenated audio (which accumulates per-segment AAC priming →
    # progressive lip-sync drift) with audio rebuilt from source in a single pass,
    # frame-snapped to match the video. Keeps A/V locked end-to-end (Rule 13).
    synced_audio = edit_dir / f"_audsync_{out_path.stem}_{tier}.wav"
    base_synced = edit_dir / f"base_{out_path.stem}_{tier}_sync.mp4"
    build_synced_audio(edl, edit_dir, synced_audio)
    replace_audio(base_path, synced_audio, base_synced)
    base_path.unlink(missing_ok=True)
    synced_audio.unlink(missing_ok=True)
    base_path = base_synced

    # 3. Subtitles: build if requested, resolve final path
    subs_path: Path | None = None
    if not args.no_subtitles:
        if args.build_subtitles:
            subs_path = edit_dir / "master.srt"
            build_master_srt(edl, edit_dir, subs_path)
        elif edl.get("subtitles"):
            subs_path = resolve_path(edl["subtitles"], edit_dir)
            if not subs_path.exists():
                print(f"warning: subtitles path in EDL does not exist: {subs_path}")
                subs_path = None

    # 4. Composite (overlays + subtitles LAST) → intermediate (pre-loudnorm) path
    overlays = edl.get("overlays") or []
    if args.no_loudnorm:
        # Composite directly to final output
        build_final_composite(base_path, overlays, subs_path, out_path, edit_dir)
    else:
        # Composite to a temp file, then run loudnorm → final output
        tmp_composite = out_path.with_suffix(".prenorm.mp4")
        build_final_composite(base_path, overlays, subs_path, tmp_composite, edit_dir)
        print("loudness normalization → social-ready (-14 LUFS / -1 dBTP / LRA 11)")
        apply_loudnorm_two_pass(tmp_composite, out_path, preview=args.draft)
        tmp_composite.unlink(missing_ok=True)

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"\ndone: {out_path} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
