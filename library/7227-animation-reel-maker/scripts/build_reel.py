"""One-shot: python build_reel.py <reel_dir>  (transcript.txt must exist)."""
import pathlib, sys, json
import parse_transcript, make_voice, render_reel, make_music

SK = pathlib.Path(__file__).resolve().parent.parent
d = pathlib.Path(sys.argv[1])
if not json.loads((SK / "references/style.json").read_text()).get("locked") and "--defaults" not in sys.argv:
    sys.exit("style.json is not locked: collect the user's reference style first (or pass --defaults).")
if not (d / "scenes.json").exists():
    parse_transcript.main(d)
make_voice.main(d)
if '--no-music' not in sys.argv:
    sys.argv = ['x', str(d)]; make_music_run = __import__('subprocess').run([sys.executable, str(pathlib.Path(__file__).parent/'make_music.py'), str(d)], check=True)
render_reel.main(d)
