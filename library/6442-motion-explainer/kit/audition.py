"""Voice auditions: voice one scene in several voices/settings so you can pick by ear
before paying for the whole film.

    kit/mo audition <project>                   first scene, every variant
    kit/mo audition <project> --scene hook --only george-v3,brian

Variants come from <project>/auditions.conf, one per line:
    label: voice=<id> model=<model> stability=0.3 style=0.35 speed=0.95 text=<file>
Anything left out falls back to voice.conf. `text=` (relative to the project) swaps in
other narration, e.g. a copy with v3 audio tags like [curious]. Without the file, a
default set is used. Output: out/auditions/<scene>-<label>.mp3, cached by settings.
Prints each take's length and whether the model returned word timestamps (sync needs them).
"""
import argparse, base64, hashlib, json, os, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from voice import DEFAULTS, read_conf, parse, scene_order

DEFAULT_SET = """
current: model=eleven_multilingual_v2
loose: model=eleven_multilingual_v2 stability=0.3 style=0.35 speed=0.95
v3: model=eleven_v3 stability=0.5
v3-creative: model=eleven_v3 stability=0.0
"""


def variants(project: Path):
    p = project / "auditions.conf"
    out = []
    for line in (p.read_text() if p.exists() else DEFAULT_SET).splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        label, rest = line.split(":", 1)
        out.append((label.strip(), dict(kv.split("=", 1) for kv in rest.split())))
    return out


def request(conf, text, timestamps):
    key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY not set")
    body = {"text": text, "model_id": conf["model"],
            "voice_settings": {"stability": float(conf["stability"]), "similarity_boost": float(conf["similarity"]),
                               "style": float(conf["style"]), "speed": float(conf["speed"])}}
    path = "/with-timestamps" if timestamps else ""
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{conf['voice']}{path}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r) if timestamps else {"audio_base64": base64.b64encode(r.read()).decode()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--scene", help="scene to voice (default: the first)")
    ap.add_argument("--only", help="comma-separated variant labels")
    a = ap.parse_args()

    base = {**DEFAULTS, **read_conf(a.project / "voice.conf")}
    scene = a.scene or scene_order(a.project)[0]
    _, script, _ = parse((a.project / "scenes" / f"{scene}.txt").read_text(), base)
    only = set(a.only.split(",")) if a.only else None
    odir = a.project / "out" / "auditions"
    odir.mkdir(parents=True, exist_ok=True)

    for label, over in variants(a.project):
        if only and label not in only:
            continue
        conf = {**base, **{k: v for k, v in over.items() if k != "text"}}
        text = (a.project / over["text"]).read_text().strip() if "text" in over else script
        digest = hashlib.sha256(json.dumps([conf, text]).encode()).hexdigest()[:16]
        mp3, meta = odir / f"{scene}-{label}.mp3", odir / f"{scene}-{label}.json"
        if mp3.exists() and meta.exists() and json.loads(meta.read_text()).get("hash") == digest:
            info = json.loads(meta.read_text())
        else:
            stamps = True
            try:
                d = request(conf, text, True)
            except urllib.error.HTTPError as e:
                err = e.read().decode()[:200]
                if e.code not in (400, 422):
                    print(f"  {label}: ElevenLabs {e.code}: {err}"); continue
                print(f"  {label}: no timestamps ({e.code}: {err}); retrying plain", flush=True)
                stamps = False
                try:
                    d = request(conf, text, False)
                except urllib.error.HTTPError as e2:
                    print(f"  {label}: ElevenLabs {e2.code}: {e2.read().decode()[:300]}"); continue
            mp3.write_bytes(base64.b64decode(d["audio_base64"]))
            al = d.get("alignment")
            info = {"hash": digest, "timestamps": stamps and bool(al),
                    "duration": round(al["character_end_times_seconds"][-1], 2) if al else None,
                    "conf": conf, "text": text}
            meta.write_text(json.dumps(info))
        dur = f"{info['duration']:5.1f}s" if info["duration"] else "    ?s"
        print(f"  {label:>16}  {dur}  timestamps: {'yes' if info['timestamps'] else 'NO'}  "
              f"{conf['voice'][:8]} {conf['model']} stab={conf['stability']} style={conf['style']} speed={conf['speed']}"
              f"  -> {mp3.relative_to(a.project)}")


if __name__ == "__main__":
    main()
