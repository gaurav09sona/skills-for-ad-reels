#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
英文绘本故事视频合成：插画 Ken Burns 运镜 + 英文旁白 + 精修字幕 + 可选品牌 logo

在项目目录（含 stories.json 与 <id>/ 素材目录）下运行：
  python scripts/make-video.py                  # 合成全部故事
  python scripts/make-video.py --story tortoise # 只合成一个
输出（<id>/）：
  <id>-final.mp4     无字幕母片
  <id>-subtitled.mp4 +字幕
  <id>-branded.mp4   +logo（发布版，需项目目录下有 logo_alpha.png）
依赖：ffmpeg / ffprobe 在 PATH 中，或用环境变量 FFMPEG / FFPROBE 指定。
"""
import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(os.environ.get("BOOKS_DIR", Path.cwd()))
FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = os.environ.get("FFPROBE") or shutil.which("ffprobe") or "ffprobe"

W, H, FPS = 720, 1280, 25
LEAD, TAIL = 0.3, 0.8          # 每页旁白前/后留白
MIN_DUR = 4.0
GAP = 0.07                      # 字幕块间隙

ENC_V = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
ENC_A = ["-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2"]

# 字幕版式（PlayRes 720x1280 像素）
FONT = "Chalkboard SE Bold"
FS, OUTL, SHAD = 50, 4, 1
MARGIN_V, MARGIN_LR = 110, 55
LOGO_X, LOGO_Y, LOGO_W = 30, 40, 206


def fmt_ass(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def split_blocks(text, max_words=7, max_chars=46):
    sents = re.split(r'(?<=[.!?])\s+', text.strip())
    blocks = []
    for s in sents:
        s = s.strip()
        if not s:
            continue
        if len(s.split()) <= max_words and len(s) <= max_chars:
            blocks.append(s); continue
        parts = re.split(r'(?<=[,;:])\s+', s)
        buf = ""
        for p in parts:
            cand = (buf + " " + p).strip()
            if buf and (len(cand.split()) > max_words or len(cand) > max_chars):
                blocks.append(buf); buf = p
            else:
                buf = cand
        if buf:
            blocks.append(buf)
    return blocks


def kenburns(img: Path, dur: float, out: Path, zoom_in: bool):
    frames = int(round(dur * FPS))
    step = 0.12 / frames
    if zoom_in:
        z = f"zoompan=z='min(zoom+{step:.6f},1.12)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}"
    else:
        z = f"zoompan=z='if(lte(on,1),1.12,max(zoom-{step:.6f},1.0))':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}"
    vf = f"scale=2160:-2,{z},setsar=1,format=yuv420p"
    subprocess.run([FFMPEG, "-y", "-v", "error",
                    "-loop", "1", "-i", str(img),
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-vf", vf, "-t", f"{dur:.3f}", "-shortest",
                    *ENC_V, *ENC_A, str(out)], check=True)


def with_audio(seg: Path, wav: Path, dur: float, out: Path):
    af = (f"adelay={int(LEAD*1000)}|{int(LEAD*1000)},"
          f"apad=pad_dur={dur+1:.3f},atrim=0:{dur:.3f}")
    subprocess.run([FFMPEG, "-y", "-v", "error",
                    "-i", str(seg), "-i", str(wav),
                    "-filter_complex", f"[0:v]setsar=1,fps={FPS},format=yuv420p[v];[1:a]{af}[a]",
                    "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
                    *ENC_V, *ENC_A, str(out)], check=True)


def build_ass(events):
    header = f"""[Script Info]
Title: story
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narr,{FONT},{FS},&H00FFFFFF,&H00FFFFFF,&H00303030,&H7F000000,1,0,0,0,100,100,0,0,1,{OUTL},{SHAD},2,{MARGIN_LR},{MARGIN_LR},{MARGIN_V},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    return header + "\n".join(events) + "\n"


def build_book(book):
    bid = book["id"]
    bdir = ROOT / bid
    png_dir = bdir / "png"
    voice_dir = bdir / "voice"
    seg_dir = bdir / "segs"
    seg_dir.mkdir(exist_ok=True)
    vm = json.loads((voice_dir / "voice_manifest.json").read_text(encoding="utf-8"))

    print(f"\n=== {book['title']} ===")
    events = []
    segs = []
    cursor = 0.0
    for i, pg in enumerate(book["pages"]):
        num = pg["page"]
        adur = vm[num]["seconds"]
        dur = max(adur + LEAD + TAIL, MIN_DUR)
        seg = seg_dir / f"seg_p{num}.mp4"
        silent = seg_dir / f"kb_p{num}.mp4"
        kenburns(png_dir / f"p{num}.png", dur, silent, zoom_in=(i % 2 == 0))
        with_audio(silent, Path(vm[num]["file"]), dur, seg)
        silent.unlink()

        # 字幕事件
        base = cursor + LEAD
        blocks = split_blocks(pg["narration"])
        weights = [len(b) for b in blocks]
        total = sum(weights)
        t = base
        for b, w in zip(blocks, weights):
            d = w / total * adur
            events.append(f"Dialogue: 0,{fmt_ass(t)},{fmt_ass(t + max(d - GAP, 0.5))},Narr,,0,0,0,,{b}")
            t += d
        cursor += dur
        segs.append(seg)
        print(f"  p{num}  {dur:.2f}s")

    # concat
    lst = seg_dir / "concat.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs), encoding="utf-8")
    final = bdir / f"{bid}-final.mp4"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(final)], check=True)

    # 字幕
    ass = bdir / f"{bid}.ass"
    ass.write_text(build_ass(events), encoding="utf-8")
    sub = bdir / f"{bid}-subtitled.mp4"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(final),
                    "-vf", f"ass={ass}", *ENC_V, *ENC_A, str(sub)], check=True)

    # logo
    branded = bdir / f"{bid}-branded.mp4"
    logo = ROOT / "logo_alpha.png"
    if logo.exists():
        subprocess.run([FFMPEG, "-y", "-v", "error",
                        "-i", str(sub), "-i", str(logo),
                        "-filter_complex",
                        f"[1:v]scale={LOGO_W}:-1[lg];[0:v][lg]overlay=x={LOGO_X}:y={LOGO_Y}:format=auto",
                        *ENC_V, *ENC_A, str(branded)], check=True)
    else:
        import shutil
        shutil.copy(sub, branded)

    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(branded)], capture_output=True, text=True)
    print(f"  => {branded.name}  {float(r.stdout.strip() or 0):.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", default="")
    args = ap.parse_args()
    data = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))
    for book in data["books"]:
        if args.story and book["id"] != args.story:
            continue
        build_book(book)


if __name__ == "__main__":
    main()
