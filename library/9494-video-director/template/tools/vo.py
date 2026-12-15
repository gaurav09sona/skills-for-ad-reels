"""Draft voiceover with edge-tts (free Microsoft neural voices). For a final video, replace
assets/vo.mp3 with a real recording or an ElevenLabs export, then re-run tools/words.py.
usage: python tools/vo.py script.txt [--voice en-US-AndrewNeural] [--rate -4%]"""
import sys, asyncio, argparse, pathlib
import edge_tts
ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("--voice", default="en-US-AndrewNeural")
ap.add_argument("--rate", default="+0%"); ap.add_argument("--out", default="assets/vo.mp3")
a = ap.parse_args()
text = pathlib.Path(a.script).read_text(encoding="utf-8").strip()
asyncio.run(edge_tts.Communicate(text, a.voice, rate=a.rate).save(a.out))
print("wrote", a.out)
