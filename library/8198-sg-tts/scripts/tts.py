#!/usr/bin/env python3
"""sg-tts: text -> mp3 + srt via Microsoft Edge TTS (edge-tts CLI). Stdlib only."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

VOICES = {
    # aliases -> full voice names
    "女": "zh-CN-XiaoxiaoNeural", "晓晓": "zh-CN-XiaoxiaoNeural", "xiaoxiao": "zh-CN-XiaoxiaoNeural",
    "晓伊": "zh-CN-XiaoyiNeural", "xiaoyi": "zh-CN-XiaoyiNeural",
    "男": "zh-CN-YunxiNeural", "云希": "zh-CN-YunxiNeural", "yunxi": "zh-CN-YunxiNeural",
    "云扬": "zh-CN-YunyangNeural", "yunyang": "zh-CN-YunyangNeural", "新闻": "zh-CN-YunyangNeural",
    "云健": "zh-CN-YunjianNeural", "yunjian": "zh-CN-YunjianNeural",
    "云夏": "zh-CN-YunxiaNeural", "yunxia": "zh-CN-YunxiaNeural",
    "东北": "zh-CN-liaoning-XiaobeiNeural", "陕西": "zh-CN-shaanxi-XiaoniNeural",
    "粤语": "zh-HK-HiuMaanNeural", "台湾": "zh-TW-HsiaoChenNeural",
    "en": "en-US-EmmaMultilingualNeural", "en-male": "en-US-AndrewMultilingualNeural",
}
DEFAULT_VOICE = "zh-CN-XiaoxiaoNeural"


def die(msg):
    print(f"sg-tts: {msg}", file=sys.stderr)
    sys.exit(1)


def edge_tts_bin():
    exe = shutil.which("edge-tts")
    if exe:
        return [exe]
    if shutil.which("uvx"):
        return ["uvx", "edge-tts"]
    die("edge-tts not found. Install with: brew install edge-tts  (or: uv tool install edge-tts)")


def pct(value, unit="%"):
    """'1.2' / '1.2x' -> '+20%' (multiplier); '-10' / '+5%' -> '-10%' / '+5%'."""
    if value is None:
        return None
    v = value.strip()
    if unit == "%" and (re.fullmatch(r"(\d*\.\d+|\d+(\.\d+)?x)", v)
                        or re.fullmatch(r"[1-3]", v)):  # bare 1/2/3 = multiplier
        n = round((float(v.rstrip("x")) - 1) * 100)
    else:
        n = round(float(v[: -len(unit)] if v.endswith(unit) else v))
    return f"{n:+d}{unit}"


def ts_to_ms(ts):
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def ms_to_ts(ms):
    ms = max(0, int(round(ms)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_srt(text):
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        a, b = [x.strip() for x in lines[1].split("-->")]
        cues.append([ts_to_ms(a), ts_to_ms(b), " ".join(lines[2:]).strip()])
    return cues


def width(s):
    # CJK counts 1, ASCII counts 0.5, so English lines get ~2x the characters
    return sum(1 if ord(c) > 0x2E80 else 0.5 for c in s)


def split_text(text, max_w):
    """Split at clause punctuation into chunks no wider than max_w (best effort)."""
    if width(text) <= max_w:
        return [text]
    parts = [p for p in re.split(r"(?<=[，、；：,;:！？!?。])\s*", text) if p]
    chunks, cur = [], ""
    for p in parts:
        if cur and width(cur + p) > max_w:
            chunks.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        chunks.append(cur)
    out = []
    for c in chunks:  # hard-wrap clauses that are still too long
        while width(c) > max_w * 1.5:
            cut, w = 0, 0
            for i, ch in enumerate(c):
                w += width(ch)
                if w > max_w:
                    cut = i
                    break
            # don't cut inside an English word
            sp = c.rfind(" ", 0, cut)
            cut = sp + 1 if sp > 0 else cut
            out.append(c[:cut])
            c = c[cut:]
        out.append(c)
    return [c.strip() for c in out if c.strip()]


def strip_trailing_punct(s):
    return re.sub(r"[，、；：,;:。]+$", "", s)


def resegment(cues, max_w):
    out = []
    for start, end, text in cues:
        pieces = split_text(text, max_w)
        total = sum(width(p) for p in pieces) or 1
        t = start
        for i, p in enumerate(pieces):
            dur = (end - start) * width(p) / total
            nxt = end if i == len(pieces) - 1 else t + dur
            out.append((t, nxt, strip_trailing_punct(p)))
            t = nxt
    return out


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(cues, 1):
            f.write(f"{i}\n{ms_to_ts(a)} --> {ms_to_ts(b)}\n{t}\n\n")


def slug(text):
    s = re.sub(r"[\s\\/:*?\"<>|，。！？、；：,.!?;:'“”‘’（）()\[\]【】]+", "", text)[:16]
    return s or "tts"


def cmd_voices(args):
    out = subprocess.run(edge_tts_bin() + ["--list-voices"], capture_output=True, text=True)
    if out.returncode:
        die(out.stderr.strip())
    lines = out.stdout.splitlines()
    flt = (args.lang or "zh-").lower()
    print("\n".join(lines[:2] + [l for l in lines[2:] if l.lower().startswith(flt)]))
    print("\nAliases: " + ", ".join(f"{k}={v}" for k, v in VOICES.items()), file=sys.stderr)


def cmd_say(args):
    if args.file:
        text = open(args.file, encoding="utf-8").read()
    elif args.text and args.text != "-":
        text = args.text
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        die("no text: pass TEXT, -f FILE, or pipe via stdin")
    text = text.strip()
    if not text:
        die("text is empty")

    voice = VOICES.get(args.voice, args.voice) if args.voice else DEFAULT_VOICE

    if args.output:
        base = os.path.splitext(args.output)[0]
    else:
        base = os.path.join(args.outdir, f"{time.strftime('%Y%m%d-%H%M%S')}-{slug(text)}")
    os.makedirs(os.path.dirname(os.path.abspath(base)), exist_ok=True)
    mp3, srt = base + ".mp3", base + ".srt"

    with tempfile.TemporaryDirectory() as tmp:
        txt = os.path.join(tmp, "in.txt")
        raw_srt = os.path.join(tmp, "raw.srt")
        with open(txt, "w", encoding="utf-8") as f:
            f.write(text)
        cmd = edge_tts_bin() + ["-f", txt, "-v", voice, "--write-media", mp3,
                                "--write-subtitles", raw_srt, "--no-progress"]
        for flag, val in (("--rate", pct(args.rate)), ("--volume", pct(args.volume)),
                          ("--pitch", pct(args.pitch, "Hz"))):
            if val:
                cmd.append(f"{flag}={val}")  # '=' so negative values aren't parsed as flags
        if args.proxy:
            cmd += ["--proxy", args.proxy]
        for attempt in range(3):
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0:
                break
            print(f"sg-tts: attempt {attempt + 1} failed: {r.stderr.strip()[-300:]}", file=sys.stderr)
            time.sleep(2 * (attempt + 1))
        else:
            die("edge-tts failed 3 times (network / voice name?). Try --proxy or check the voice with `tts.py voices`.")
        cues = parse_srt(open(raw_srt, encoding="utf-8").read())

    if args.max_chars > 0:
        cues = resegment(cues, args.max_chars)
    write_srt(cues, srt)

    duration = cues[-1][1] / 1000 if cues else None
    print(json.dumps({"mp3": os.path.abspath(mp3), "srt": os.path.abspath(srt), "voice": voice,
                      "duration_s": duration, "cues": len(cues), "chars": len(text)}, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(prog="tts.py", description="Text to mp3 + srt with Edge TTS")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("say", help="synthesize text")
    s.add_argument("text", nargs="?", help="text to speak; '-' or omit to read stdin")
    s.add_argument("-f", "--file", help="read text from a file")
    s.add_argument("-v", "--voice", help=f"voice name or alias (default {DEFAULT_VOICE} / 女)")
    s.add_argument("-r", "--rate", help="speed: 1.2 / 1.2x / +20%% / -10")
    s.add_argument("--volume", help="+0%% style")
    s.add_argument("--pitch", help="+0Hz style, e.g. -5")
    s.add_argument("-o", "--output", help="output path (extension ignored; writes .mp3 and .srt)")
    s.add_argument("-d", "--outdir", default=".", help="output dir when -o is not given (default: cwd)")
    s.add_argument("--max-chars", type=int, default=18,
                   help="max subtitle width per cue in CJK chars (English counts half); 0 = keep sentences")
    s.add_argument("--proxy", help="http proxy for edge-tts")
    s.set_defaults(func=cmd_say)

    v = sub.add_parser("voices", help="list voices")
    v.add_argument("lang", nargs="?", help="locale prefix, e.g. zh-CN, en-US (default zh-)")
    v.set_defaults(func=cmd_voices)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
