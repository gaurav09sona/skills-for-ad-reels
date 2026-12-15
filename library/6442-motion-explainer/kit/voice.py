"""Voiceover, one clip per scene: scenes/<name>.txt -> out/voice/<name>.mp3, plus
out/voice.js with every scene's tag and word timings.

    kit/mo voice <project>                 regenerate only scenes whose text changed
    kit/mo voice <project> --scene idea    just this scene (add --force to redo it anyway)

scenes/<name>.txt
    Narration for that scene (~30-45s). A line "## intro" starts a tag (a named
    section of the scene). Lines starting with // are comments. Optional front matter overrides voice.conf:
        ---
        speed: 0.95
        ---

voice.conf (project root, key: value lines)
    voice: JBFqnCBsd6RMkjVDRZzb    model: eleven_multilingual_v2
    speed: 1.0  stability: 0.5  similarity: 0.75  style: 0

Each request also sends the neighbouring scenes' text as context, so separate
clips keep a continuous delivery. Needs ELEVENLABS_API_KEY.
"""
import argparse, base64, hashlib, json, os, re, sys, urllib.request
from pathlib import Path

DEFAULTS = {"voice": "JBFqnCBsd6RMkjVDRZzb", "model": "eleven_multilingual_v2", "speed": "1.0",
            "stability": "0.5", "similarity": "0.75", "style": "0"}
TAG = re.compile(r"^\s*##\s*([A-Za-z0-9_-]+)\s*$")
RESERVED = {"start", "voice", "end"}


def read_conf(path: Path):
    conf = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.split("#", 1)[0]
            if ":" in line:
                k, v = line.split(":", 1)
                conf[k.strip()] = v.strip()
    return conf


def parse(src: str, base: dict):
    conf = dict(base)
    m = re.match(r"\s*---\n(.*?)\n---\n", src, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                conf[k.strip()] = v.strip()
        src = src[m.end():]
    paras, tags = [], {}
    for l in src.splitlines():
        if l.lstrip().startswith("//"):
            continue
        m = TAG.match(l)
        if m:
            name = m.group(1)
            if name in tags or name in RESERVED:
                sys.exit(f"tag '{name}' is duplicated or reserved (start, voice, end)")
            tags[name] = len(" ".join(paras))  # char offset where the tag's text begins
            if paras: tags[name] += 1
            continue
        if l.strip():
            paras.append(re.sub(r"\s+", " ", l.strip()))
    text = " ".join(paras)
    if re.search(r"\[[A-Za-z0-9_-]+\]", text):
        print("note: [cues] are gone; use word(\"...\") in the scene's build instead", file=sys.stderr)
    return conf, text, tags


def scene_order(project: Path):
    """Scene names from Motion.film([...]) in index.html."""
    html = (project / "index.html").read_text()
    m = re.search(r"Motion\.film\(\s*\[(.*?)\]", html, re.S)
    if not m:
        sys.exit("couldn't find Motion.film([...]) in index.html")
    return re.findall(r"""["']([^"']+)["']""", m.group(1))


def tts(conf, text, prev_text, next_text):
    key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY not set")
    body = {
        "text": text,
        "model_id": conf["model"],
        "voice_settings": {"stability": float(conf["stability"]), "similarity_boost": float(conf["similarity"]),
                           "style": float(conf["style"]), "speed": float(conf["speed"])},
    }
    if prev_text: body["previous_text"] = prev_text
    if next_text: body["next_text"] = next_text
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{conf['voice']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs {e.code}: {e.read().decode()[:400]}")


def words_from(text, starts, ends):
    words, cur = [], None
    for i, ch in enumerate(text):
        if ch.isspace():
            if cur: words.append(cur); cur = None
            continue
        if cur is None:
            cur = {"w": "", "start": starts[i], "end": ends[i], "i": i}
        cur["w"] += ch
        cur["end"] = ends[i]
    if cur: words.append(cur)
    return words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--scene", action="append", help="only this scene (repeatable)")
    ap.add_argument("--force", action="store_true", help="regenerate even if unchanged")
    a = ap.parse_args()

    base = {**DEFAULTS, **read_conf(a.project / "voice.conf")}
    order = scene_order(a.project)
    vdir = a.project / "out" / "voice"
    vdir.mkdir(parents=True, exist_ok=True)

    parsed = {}
    for n in order:
        p = a.project / "scenes" / f"{n}.txt"
        if p.exists():
            conf, text, tags = parse(p.read_text(), base)
            if text:
                parsed[n] = (conf, text, tags)
    for n in a.scene or []:
        if n not in parsed:
            sys.exit(f"no narration for scene '{n}' (scenes/{n}.txt missing or empty)")

    texts = [parsed[n][1] if n in parsed else "" for n in order]
    scenes, total, made = {}, 0.0, 0
    for idx, n in enumerate(order):
        if n not in parsed:
            continue
        conf, text, tags = parsed[n]
        digest = hashlib.sha256(json.dumps([conf, text]).encode()).hexdigest()[:16]
        raw_path, mp3 = vdir / f"{n}.json", vdir / f"{n}.mp3"
        old = json.loads(raw_path.read_text()) if raw_path.exists() else None
        wanted = a.scene is None or n in a.scene
        fresh = old and old.get("hash") == digest and mp3.exists()
        if wanted and (not fresh or a.force):
            prev_text = " ".join(t for t in texts[:idx] if t)[-400:]
            next_text = " ".join(t for t in texts[idx + 1:] if t)[:400]
            print(f"  {n:>14}  synthesising {len(text)} chars …", flush=True)
            d = tts(conf, text, prev_text, next_text)
            mp3.write_bytes(base64.b64decode(d.pop("audio_base64")))
            raw_path.write_text(json.dumps({"hash": digest, "response": d}))
            made += 1
        elif not fresh:
            print(f"  {n:>14}  STALE (text changed; not regenerated because of --scene)")
            if not old:
                continue
            d = old["response"]
        else:
            d = old["response"]

        al = d["alignment"]
        spoken = "".join(al["characters"])
        if spoken != text and (wanted or fresh):
            sys.exit(f"{n}: alignment doesn't match the script; rerun with --scene {n} --force")
        starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
        words = words_from(spoken, starts, ends)
        at_word = lambda off: (lambda w: round(w["start"], 3) if w else round(ends[-1], 3))(
            next((w for w in words if w["i"] >= off), None))
        tag_t = {tag: (0.0 if off == 0 else at_word(off)) for tag, off in tags.items()}
        dur = round(ends[-1], 3)
        total += dur
        scenes[n] = {
            "duration": dur,
            "tags": tag_t,
            "words": [{"w": w["w"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in words],
            "text": spoken,
        }
        cue_s = "  ".join(f"## {k} {v:.2f}" for k, v in tag_t.items())
        print(f"  {n:>14}  {dur:5.2f}s  {cue_s}")

    (a.project / "out" / "voice.js").write_text(
        "window.VOICE = " + json.dumps({"scenes": scenes}, ensure_ascii=False) + ";\n")
    silent = [n for n in order if n not in parsed]
    print(f"{made} clip(s) generated, {len(scenes)} voiced scenes, {total:.1f}s of narration"
          + (f"; silent: {', '.join(silent)}" if silent else ""))


if __name__ == "__main__":
    main()
