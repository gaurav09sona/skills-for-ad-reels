"""Generate one continuous dance by chaining muse-video clips (last frame -> next first frame).

usage: chain_dance.py FIRST_FRAME.png OUTDIR --look "..." --move "..." --move "..." [...]
Each --move is one ~10s clip. Clip N uses clip N-1's last frame, so joints are seamless and
nothing repeats. Existing OUTDIR/clip_XX.mp4 files are reused (safe to rerun after a failure).
Automatically detects and trims trailing close-up push-ins before extracting clip_XX_last.jpg
so intermediate clips never poison downstream prompts with half-body shots (disable via --no-trim-zoom).
Writes OUTDIR/clips.json. Costs one video generation per new clip.

Backend: muse2api by default. Any other image-to-video model works via --generator, a shell
command template run once per clip with {first} {prompt_file} {out} {seconds} {ratio} filled in
(paths shell-quoted). It must write a video to {out} and exit 0.
"""
import argparse, json, os, shlex, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = ("Smooth continuous natural motion at normal speed, no slow motion, no cuts. Static locked-off camera, "
         "no zoom, no pan. Whole body including feet always fully in frame. Background stays a flat uniform pure "
         "chroma key green screen, no floor, no props.")

ap = argparse.ArgumentParser()
ap.add_argument("first"); ap.add_argument("outdir")
ap.add_argument("--look", required=True, help="English appearance description, repeated in every clip")
ap.add_argument("--move", action="append", required=True, help="choreography for one clip, in order")
ap.add_argument("--seconds", type=int, default=10); ap.add_argument("--ratio", default="9:16")
ap.add_argument("--no-trim-zoom", action="store_true", help="disable automatic trailing push-in trim")
ap.add_argument("--generator", help="shell command template for a non-muse image-to-video backend")
a = ap.parse_args()


def generate(prompt, first, out, i):
    if not a.generator:
        import muse_client as m
        m.download(m.video(prompt, first, a.seconds, a.ratio), out)
        return
    pf = os.path.join(a.outdir, f"clip_{i:02d}_prompt.txt")
    open(pf, "w").write(prompt)
    cmd = a.generator.format(first=shlex.quote(first), prompt_file=shlex.quote(pf), out=shlex.quote(out),
                             seconds=a.seconds, ratio=shlex.quote(a.ratio))
    subprocess.run(cmd, shell=True, check=True)
    if not os.path.exists(out) or os.path.getsize(out) == 0:
        raise SystemExit(f"generator finished but {out} is missing/empty")


def maybe_trim_zoom(mp4_path, is_final):
    if a.no_trim_zoom:
        return
    try:
        import trim_pushin
        trim_pushin.trim_trailing_pushin(mp4_path, is_final=is_final)
        return
    except ImportError:
        pass
    uv = shutil.which("uv")
    if uv:
        flag = ["--final"] if is_final else []
        subprocess.run([uv, "run", "--offline", "--with", "opencv-python", "--with", "numpy",
                        "python3", os.path.join(HERE, "trim_pushin.py"), mp4_path, *flag], check=False)


os.makedirs(a.outdir, exist_ok=True)

clips, frame = [], a.first
total = len(a.move)
for i, move in enumerate(a.move, start=1):
    out = os.path.join(a.outdir, f"clip_{i:02d}.mp4")
    if os.path.exists(out):
        print(f"clip {i}: reuse {out}")
    else:
        lead = ("The anime character in the image starts dancing from this exact pose. " if i == 1 else
                "The anime character in the image continues the same dance seamlessly from this exact pose. ")
        prompt = lead + move + f" Keep her exact appearance from the image: {a.look}. " + RULES
        print(f"clip {i}: generating", flush=True)
        generate(prompt, frame, out, i)
    maybe_trim_zoom(out, is_final=(i == total))
    clips.append(out)
    frame = os.path.join(a.outdir, f"clip_{i:02d}_last.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.08", "-i", out, "-frames:v", "1", "-q:v", "2", frame],
                   check=True)
json.dump(clips, open(os.path.join(a.outdir, "clips.json"), "w"), indent=1)
print("clips:", clips)
