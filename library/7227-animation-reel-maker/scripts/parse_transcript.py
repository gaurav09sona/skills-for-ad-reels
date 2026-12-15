"""transcript.txt -> scenes.json. Words are never altered; only grouped."""
import json, re, sys, pathlib

CTA = re.compile(r"\b(follow|subscribe|comment|share|save|link in bio|dm me|like)\b", re.I)
PRESETS = ["orbit", "bars", "grid", "pulse", "rise"]
STOP = set("a an the and or but so to of in on at for is are was were it this that you your i we they be with as by from just then than".split())

def split_scenes(text):
    paras = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    if len(paras) >= 3:
        return [" ".join(p.split()) for p in paras]
    sents = re.findall(r"[^.!?…]+[.!?…]+[\"')]*|[^.!?…]+$", " ".join(text.split()))
    sents = [s.strip() for s in sents if s.strip()]
    scenes, cur = [], ""
    for s in sents:
        if cur and len((cur + " " + s).split()) > 28:
            scenes.append(cur); cur = s
        else:
            cur = (cur + " " + s).strip()
        if len(cur.split()) >= 14:
            scenes.append(cur); cur = ""
    if cur: scenes.append(cur)
    return scenes

def voice_text(t):
    v = t.replace("vs.", "versus").replace("&", "and")
    v = re.sub(r"\s+—\s+|\s+-\s+", ", ", v)
    return v

def headline(t, role):
    first = re.split(r"[.!?…]", t)[0]
    words = [w for w in re.findall(r"[\w'%$₹-]+", first)]
    key = [w for w in words if w.lower() not in STOP] or words
    n = 4 if role == "hook" else 3
    return " ".join(key[:n]).upper()

def main(d):
    d = pathlib.Path(d)
    chunks = split_scenes((d / "transcript.txt").read_text(encoding="utf-8"))
    scenes = []
    for i, c in enumerate(chunks):
        last = i == len(chunks) - 1
        role = "hook" if i == 0 else ("cta" if last and CTA.search(c) else "conclusion" if last else "beat")
        scenes.append({"id": i, "role": role, "text": c, "voice": voice_text(c),
                       "headline": headline(c, role), "visual": PRESETS[i % len(PRESETS)]})
    (d / "scenes.json").write_text(json.dumps(scenes, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(scenes)} scenes -> {d/'scenes.json'}")

if __name__ == "__main__":
    main(sys.argv[1])
