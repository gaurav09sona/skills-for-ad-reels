"""storyboard.md -> scenes/<s>.txt + the scene list in index.html + out/storyboard.js
(story.md and the parsed storyboard, for the player's Story and Storyboard tabs).

    kit/mo sync <project>            (voice, check and open run this first)
    kit/mo sync <project> --force    also overwrite .txt files that were hand-written

storyboard.md
    # setup                 a scene (name = file name: scenes/setup.js)
    speed: 0.95             optional voice overrides, right under the scene header
    VO: All of the scene's narration. Runs over several lines and paragraphs,
    up to the next FIELD: line or header.
    NOTES: how it looks and moves: shots, animation, transitions. Any other
    FIELD: (VISUAL, ON-SCREEN, ...) is shown as a note too.

    <!-- html comments --> are ignored. Text above the first "# scene" is ignored.
    A scene with no VO is silent: no .txt is written for it. "## sub" headers are
    ignored (old format), so their VO just joins the scene's.

Only the VO becomes narration; scene order comes from the "# " headers.
Generated .txt files carry a marker line and are never hand-edited.
"""
import argparse, json, re, sys
from pathlib import Path

MARK = "// generated from storyboard.md (edit there, not here)"
VOICE_KEYS = {"voice", "model", "speed", "stability", "similarity", "style"}
NAME = re.compile(r"^[A-Za-z0-9_-]+$")
FIELD = re.compile(r"^([A-Z][A-Z0-9 _-]*):\s?(.*)$")


def parse(src: str):
    src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
    scenes, scene, field = [], None, None
    for n, line in enumerate(src.splitlines(), 1):
        s = line.strip()
        if line.startswith("# "):
            name = s[2:].strip()
            if not NAME.match(name):
                sys.exit(f"storyboard.md:{n}: scene name '{name}' must be letters, digits, - or _")
            if any(x["name"] == name for x in scenes):
                sys.exit(f"storyboard.md:{n}: scene '{name}' appears twice")
            scene = {"name": name, "conf": {}, "vo": [], "fields": []}
            scenes.append(scene)
            field = None
        elif scene is None or line.startswith("## "):
            continue
        elif m := FIELD.match(s):
            field = m.group(1)
            scene["fields"].append([field, m.group(2).strip()])
            if field == "VO" and m.group(2).strip():
                scene["vo"].append(m.group(2).strip())
        elif field is None:
            k, _, v = s.partition(":")
            if v and k.strip() in VOICE_KEYS:
                scene["conf"][k.strip()] = v.strip()
        elif field:
            f = scene["fields"][-1]
            if not s:
                if f[1] and not f[1].endswith("\n\n"): f[1] += "\n\n"  # keep paragraphs in notes
                continue
            if s.startswith("- ") and field != "VO":
                f[1] = f"{f[1]}\n{s}" if f[1] else s  # list items keep their own line
            else:
                f[1] = f"{f[1]} {s}".strip() if not f[1].endswith("\n\n") else f[1] + s
            if field == "VO":
                scene["vo"].append(s)
    for sc in scenes:
        sc["fields"] = [[k, v.strip()] for k, v in sc["fields"]]
    return scenes


def render_txt(scene):
    out = []  # front matter must come first for voice.py, so the marker goes after it
    if scene["conf"]:
        out += ["---", *(f"{k}: {v}" for k, v in scene["conf"].items()), "---"]
    out += [MARK, " ".join(scene["vo"])]
    return "\n".join(out).rstrip() + "\n"


norm = lambda w: re.sub(r"[^\w']", "", w.lower())


def check_words(project: Path, scene):
    """Warn about word("x"), word("x", "after") and word("x", 2) targets the narration doesn't have."""
    js = project / "scenes" / f"{scene['name']}.js"
    if not js.exists():
        return [f"{scene['name']}: scenes/{scene['name']}.js doesn't exist yet"]
    seq = [norm(w) for w in " ".join(scene["vo"]).split()]
    warns = []
    for m in re.finditer(r"""word\(\s*["']([^"']+)["']\s*(?:,\s*(?:["']([^"']+)["']|(\d+)))?""", js.read_text()):
        w, after, nth = norm(m.group(1)), m.group(2), m.group(3)
        if nth:
            ok = seq.count(w) >= int(nth)
        else:
            start = (seq.index(norm(after)) if norm(after) in seq else None) if after else 0
            ok = start is not None and w in seq[start:]
        if not ok:
            warns.append(f'{scene["name"]}: {m.group(0)}…) isn\'t in the narration; it will land on the wrong moment')
    return warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--force", action="store_true", help="overwrite hand-written scenes/*.txt")
    a = ap.parse_args()

    sb = a.project / "storyboard.md"
    if not sb.exists():
        sys.exit(f"no storyboard.md in {a.project}")
    scenes = parse(sb.read_text())
    if not scenes:
        sys.exit("storyboard.md has no '# scene' headers")

    sdir = a.project / "scenes"
    sdir.mkdir(exist_ok=True)
    changed = []
    for sc in scenes:
        p = sdir / f"{sc['name']}.txt"
        old = p.read_text() if p.exists() else None
        if not sc["vo"]:  # silent scene
            if old is not None and MARK in old:
                p.unlink(); changed.append(f"{sc['name']}.txt (removed: silent)")
            continue
        new = render_txt(sc)
        if old == new:
            continue
        if old is not None and not MARK in old and not a.force:
            sys.exit(f"scenes/{p.name} was hand-written; move its narration into storyboard.md, "
                     f"then rerun with --force to overwrite it")
        p.write_text(new); changed.append(p.name)

    # Generated .txt for scenes no longer in the storyboard.
    names = {sc["name"] for sc in scenes}
    for p in sdir.glob("*.txt"):
        if p.stem not in names and MARK in p.read_text():
            p.unlink(); changed.append(f"{p.name} (removed)")

    # Scene order in index.html.
    html_p = a.project / "index.html"
    html = html_p.read_text()
    film = "[" + ", ".join(f'"{sc["name"]}"' for sc in scenes) + "]"
    new_html, n = re.subn(r"(Motion\.film\(\s*)\[.*?\]", lambda m: m.group(1) + film, html, count=1, flags=re.S)
    if not n:
        sys.exit("couldn't find Motion.film([...]) in index.html")
    if new_html != html:
        html_p.write_text(new_html); changed.append(f"index.html {film}")

    # For the player's tabs (it runs over file://, so it can't fetch the .md files itself).
    story = a.project / "story.md"
    data = {"story": story.read_text() if story.exists() else None,
            "scenes": [{"name": sc["name"], "conf": sc["conf"], "vo": " ".join(sc["vo"]),
                        "fields": [f for f in sc["fields"] if f[0] != "VO"]} for sc in scenes]}
    (a.project / "out").mkdir(exist_ok=True)
    (a.project / "out" / "storyboard.js").write_text(
        "window.STORYBOARD = " + json.dumps(data, ensure_ascii=False) + ";\n")

    # Estimated narration timing (2.6 words/s, a beat after each sentence) so scenes can be
    # roughed out and thumbnailed before voicing. The player uses it for any scene that
    # has no real voice yet, and plays no audio for it.
    est = {}
    for sc in scenes:
        t, words = 0.0, []
        for w in " ".join(sc["vo"]).split():
            d = 1 / 2.6
            words.append({"w": w, "start": round(t, 3), "end": round(t + d, 3)})
            t += d + (0.35 if re.search(r"[.!?]$", w) else 0.12 if w.endswith(",") else 0)
        if words:
            est[sc["name"]] = {"duration": round(t, 3), "words": words, "estimated": True,
                               "text": " ".join(w["w"] for w in words)}
    (a.project / "out" / "estimate.js").write_text(
        "window.ESTIMATE = " + json.dumps({"scenes": est}, ensure_ascii=False) + ";\n")

    warns = [w for sc in scenes for w in check_words(a.project, sc)]
    for w in warns:
        print(f"  warning: {w}", file=sys.stderr)
    words = sum(len(" ".join(sc["vo"]).split()) for sc in scenes)
    print(f"storyboard: {len(scenes)} scene(s), {words} words (~{words / 2.5:.0f}s)"
          + (f"; updated {', '.join(changed)}" if changed else "; up to date"))


if __name__ == "__main__":
    main()
