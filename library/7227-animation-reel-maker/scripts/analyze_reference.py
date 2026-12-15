"""Analyze a reference reel video you already have: python analyze_reference.py <video> <out_dir> [lang]
Outputs transcript.txt (+ segments.json with timestamps), frames contact sheet, palette.json, pace stats."""
import json, pathlib, subprocess, sys
import numpy as np
from PIL import Image

def main(video, out, lang=None):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout)
    wav = out / "audio.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    import wave
    with wave.open(str(wav)) as wf: audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(audio, language=lang, vad_filter=True)
    segs = [{"s": round(x.start, 2), "e": round(x.end, 2), "text": x.text.strip()} for x in segs]
    (out / "segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "transcript.txt").write_text("\n\n".join(x["text"] for x in segs), encoding="utf-8")
    n = 12; fr = []
    for i in range(n):
        t = dur * (i + .5) / n; f = out / f"f{i}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf", "scale=270:-1", str(f)], check=True); fr.append(Image.open(f).convert("RGB"))
    w, h = fr[0].size; sheet = Image.new("RGB", (w * 6, h * 2))
    for i, im in enumerate(fr): sheet.paste(im, ((i % 6) * w, (i // 6) * h))
    sheet.save(out / "contact_sheet.png")
    px = np.concatenate([np.asarray(im.resize((60, 100))).reshape(-1, 3) for im in fr]).astype(int)
    q = (px // 32) * 32 + 16; vals, cnt = np.unique(q, axis=0, return_counts=True); top = vals[np.argsort(-cnt)[:8]]
    pal = ["#%02X%02X%02X" % tuple(c) for c in top]
    cuts = sum(1 for a, b in zip(fr, fr[1:]) if np.abs(np.asarray(a.resize((30, 50))).astype(int) - np.asarray(b.resize((30, 50))).astype(int)).mean() > 40)
    words = sum(len(x["text"].split()) for x in segs)
    st = {"duration_s": round(dur, 1), "language": info.language, "words": words, "words_per_sec": round(words / max(dur, 1), 2), "palette": pal, "big_visual_changes_in_12_samples": cuts}
    (out / "palette.json").write_text(json.dumps(st, indent=1), encoding="utf-8")
    for f in out.glob("f*.png"): f.unlink()
    print(json.dumps(st, indent=1)); print("transcript:", out / "transcript.txt")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
