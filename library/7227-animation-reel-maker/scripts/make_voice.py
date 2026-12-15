"""scenes.json -> audio/scene_N.mp3 + audio/voice.wav; adds duration + word timings."""
import asyncio, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))

SK = pathlib.Path(__file__).resolve().parent.parent

async def synth(text, voice, rate, pitch, vol, out):
    import edge_tts
    words = []
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=vol, boundary="WordBoundary")
    with open(out, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "s": ch["offset"] / 1e7, "e": (ch["offset"] + ch["duration"]) / 1e7})
    return words

def eleven(text, cfg, prev, nxt, out):
    import base64, urllib.request, config
    key = config.key("ELEVENLABS_API_KEY"); vid = cfg["voice_id"]
    body = {"text": text, "model_id": cfg.get("model", "eleven_multilingual_v2"), "previous_text": prev, "next_text": nxt,
            "voice_settings": {"stability": cfg.get("stability", .35), "similarity_boost": .8, "style": cfg.get("style", .55), "use_speaker_boost": True}}
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128", data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    j = json.load(urllib.request.urlopen(r, timeout=120)); open(out, "wb").write(base64.b64decode(j["audio_base64"]))
    al = j["alignment"]; words, cur, s0, e0 = [], "", None, 0
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur: words.append({"w": cur, "s": s0, "e": e0}); cur = ""
        else:
            if not cur: s0 = a
            cur += ch; e0 = b
    if cur: words.append({"w": cur, "s": s0, "e": e0})
    return words

def edge_emotive(text, cfg, role, out):
    """Sentence-by-sentence edge-tts with slower, lower delivery and real pauses between sentences."""
    import re, subprocess as sp
    sents = [x.strip() for x in re.split(r"(?<=[।.?!])\s+", text) if x.strip()]; words, off, parts = [], 0.0, []
    for i, t in enumerate(sents):
        f = out.with_name(out.stem + f"_{i}.mp3"); last = i == len(sents) - 1
        w = asyncio.run(synth(t, cfg["voice"], cfg["rate"].get(role, "+0%") if not last else "-6%", cfg.get("pitch", "-4Hz"), cfg["volume"], f))
        d = probe(f); gap = .55 if t.endswith(("?", "।", ".")) else .3
        words += [{"w": x["w"], "s": x["s"] + off, "e": x["e"] + off} for x in w]; parts.append((f, gap)); off += d + gap
    ins = []; fl = []
    for i, (f, g) in enumerate(parts): ins += ["-i", str(f)]; fl.append(f"[{i}:a]aresample=44100,apad=pad_dur={g}[a{i}]")
    fc = ";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]"
    sp.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[o]", str(out)], check=True); return words

def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())

def main(d):
    d = pathlib.Path(d); (d / "audio").mkdir(exist_ok=True)
    cfg = json.loads((SK / "references/voice.json").read_text())
    style = json.loads((SK / "references/style.json").read_text())
    scenes = json.loads((d / "scenes.json").read_text(encoding="utf-8"))
    inputs, filt = [], []
    for i, s in enumerate(scenes):
        mp3 = d / "audio" / f"scene_{i}.mp3"
        rate = cfg["rate"].get(s["role"], "+0%")
        for attempt in range(4):
            try:
                import config
                if cfg.get("engine", "auto") != "edge" and config.key("ELEVENLABS_API_KEY"):
                    words = eleven(s["voice"], cfg, scenes[i - 1]["voice"] if i else "", scenes[i + 1]["voice"] if i + 1 < len(scenes) else "", mp3)
                elif cfg.get("emotive", True): words = edge_emotive(s["voice"], cfg, s["role"], mp3)
                else: words = asyncio.run(synth(s["voice"], cfg["voice"], rate, cfg["pitch"], cfg["volume"], mp3))
                break
            except Exception as e:
                print(f"scene {i} TTS attempt {attempt+1} failed: {type(e).__name__}")
                if attempt == 3: raise
        sp = probe(mp3)
        if not words:  # fallback: spread words by character count
            toks = s["voice"].split(); tot = sum(len(t) for t in toks); t0 = 0
            for t in toks:
                w = sp * len(t) / tot; words.append({"w": t, "s": t0, "e": t0 + w}); t0 += w
        pad = style["pacing"]["hook_pad"] if s["role"] == "hook" else style["pacing"]["scene_pad"]
        s["words"], s["speech"], s["duration"] = words, sp, round(sp + pad, 3)
        inputs += ["-i", str(mp3)]
        filt.append(f"[{i}:a]aresample=44100,apad=pad_dur={pad}[a{i}]")
        print(f"scene {i} [{s['role']}] {s['duration']:.2f}s" + ("  <-- check length" if s["duration"] > 9 or s["duration"] < 1.2 else ""))
    n = len(scenes)
    fc = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[o]",
                    "-ar", "44100", str(d / "audio" / "voice.wav")], check=True)
    (d / "scenes.json").write_text(json.dumps(scenes, indent=2, ensure_ascii=False), encoding="utf-8")
    print("total", round(sum(s["duration"] for s in scenes), 2), "s")

if __name__ == "__main__":
    main(sys.argv[1])
