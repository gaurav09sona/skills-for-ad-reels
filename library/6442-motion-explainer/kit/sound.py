"""Music and sound effects from ElevenLabs: sounds.conf -> out/sound/<name>.mp3 + out/sound.js.

    kit/mo sound <project>                 generate whatever is new or changed (cached by prompt + length)
    kit/mo sound <project> --only fan,tick
    kit/mo sound <project> --force music   regenerate one even if unchanged (a new take)

sounds.conf (project root), one sound per line:
    music: 200 | calm felt piano underscore, no drums, no vocals
    fan: 5 | quiet outdoor fan whirring steadily
    tick: 0.5 | soft wooden UI tick
`music` is the film's bed (Eleven Music, instrumental, 3–600 s); every other name is a sound
effect (0.5–30 s) that scenes place with sfx("fan", time) in build(). Put "music" before the
seconds to make an effect with the music model instead, for stingers that match the bed:
    reveal: music 4 | soft piano chord swell, resolving, same felt piano as the bed
For a bed that follows the film, give a composition plan instead of a prompt:
    music: plan | music-plan.json
The JSON is Eleven Music's composition_plan (positive_global_styles, negative_global_styles,
sections with section_name, positive_local_styles, negative_local_styles, duration_ms, lines);
match each section to a scene's length. Scenes shape the bed with music(level, time) in build(). Lines starting with # are ignored.
Needs ELEVENLABS_API_KEY.
"""
import argparse, hashlib, json, os, subprocess, sys, urllib.request
from pathlib import Path


def read_sounds(path: Path):
    out = {}
    for n, line in enumerate(path.read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _, rest = line.partition(":")
        secs, _, prompt = rest.partition("|")
        if not prompt.strip():
            sys.exit(f"sounds.conf:{n}: expected 'name: [music] seconds | prompt'")
        if secs.split()[0] == "plan":
            plan = (path.parent / prompt.strip()).read_text()
            total = sum(x["duration_ms"] for x in __import__("json").loads(plan)["sections"]) / 1000
            out[name.strip()] = (total, plan, "plan")
            continue
        api = "music" if name.strip() == "music" or secs.split()[0] == "music" else "sfx"
        out[name.strip()] = (float(secs.split()[-1]), prompt.strip(), api)
    return out


def call(path, body):
    key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("ELEVENLABS_API_KEY not set")
    req = urllib.request.Request(f"https://api.elevenlabs.io{path}", data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs {e.code}: {e.read().decode()[:400]}")


def duration(mp3: Path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                       capture_output=True, text=True, check=True)
    return round(float(r.stdout.strip()), 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--only", help="comma-separated names")
    ap.add_argument("--force", help="comma-separated names to regenerate anyway")
    a = ap.parse_args()

    conf = a.project / "sounds.conf"
    if not conf.exists():
        sys.exit(f"no sounds.conf in {a.project}")
    sounds = read_sounds(conf)
    only = set(a.only.split(",")) if a.only else None
    force = set(a.force.split(",")) if a.force else set()
    sdir = a.project / "out" / "sound"
    sdir.mkdir(parents=True, exist_ok=True)

    index, made, spent = {}, 0, 0
    for name, (secs, prompt, api) in sounds.items():
        mp3, meta = sdir / f"{name}.mp3", sdir / f"{name}.json"
        digest = hashlib.sha256(json.dumps([api != "sfx", secs, prompt]).encode()).hexdigest()[:16]
        fresh = mp3.exists() and meta.exists() and json.loads(meta.read_text()).get("hash") == digest
        wanted = only is None or name in only
        if wanted and (not fresh or name in force):
            print(f"  {name:>12}  generating {secs:g}s with the {api} model …", flush=True)
            if api == "plan":
                audio = call("/v1/music", {"composition_plan": json.loads(prompt)})
            elif api == "music":
                audio = call("/v1/music", {"prompt": prompt, "music_length_ms": int(secs * 1000),
                                           "force_instrumental": True})
            else:
                audio = call("/v1/sound-generation", {"text": prompt, "duration_seconds": secs,
                                                      "prompt_influence": 0.5})
            mp3.write_bytes(audio)
            meta.write_text(json.dumps({"hash": digest, "prompt": prompt, "seconds": secs}))
            made += 1
            spent += secs * (40 if api == "sfx" else 15)  # rough credits: ~900/min music, 40/s sfx
        elif not mp3.exists():
            print(f"  {name:>12}  missing (not generated because of --only)")
            continue
        elif not fresh:
            print(f"  {name:>12}  STALE (prompt changed; not regenerated because of --only)")
        index[name] = {"src": f"out/sound/{name}.mp3?{digest}", "duration": duration(mp3),
                       "kind": "music" if name == "music" else "sfx"}
        print(f"  {name:>12}  {index[name]['duration']:6.2f}s")

    (a.project / "out" / "sound.js").write_text("window.SOUNDS = " + json.dumps(index) + ";\n")
    print(f"{made} generated (~{spent:.0f} credits), {len(index)} sounds in out/sound.js")


if __name__ == "__main__":
    main()
