import sys, pathlib, soundfile as sf, numpy as np
from kokoro import KPipeline

# usage: python scripts/tts.py vo.tsv [voice] [speed] [out dir]   vo.tsv lines: <id>\t<text>[\t<voice>[\t<speed>]] (per-line voice and speed override the defaults)
src, voice, speed = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "af_heart"), float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
pipes = {}
out = pathlib.Path(sys.argv[4] if len(sys.argv) > 4 else "public/vo"); out.mkdir(parents=True, exist_ok=True)
bad = []
for n, line in enumerate(pathlib.Path(src).read_text().splitlines(), 1):
    if not line.strip():
        continue
    if "\t" not in line:
        bad.append(n)
        print(f"{src}:{n}: no tab between id and text, take not made: {line}", file=sys.stderr)
        continue
    sid, text, *rest = line.split("\t")
    if not text.strip():
        print(f"{src}:{n}: {sid} has no text, skipped", file=sys.stderr)
        continue
    v = rest[0] if rest and rest[0] else voice
    sp = float(rest[1]) if len(rest) > 1 and rest[1] else speed
    if v[0] not in pipes:
        pipes[v[0]] = KPipeline(lang_code=v[0])
    audio = np.concatenate([a for _, _, a in pipes[v[0]](text, voice=v, speed=sp)])
    sf.write(out / f"{sid}.wav", audio, 24000)
    (out / f"{sid}.txt").write_text(text + "\n")
    print(f"{sid}\t{len(audio) / 24000:.2f}s\t{text}")
if bad:
    sys.exit(f"{len(bad)} line(s) without a tab in {src}: {', '.join(map(str, bad))}")
