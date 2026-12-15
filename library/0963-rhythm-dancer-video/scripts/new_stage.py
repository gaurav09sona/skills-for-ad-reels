"""Create a stage directory from the template: index.html + stage.json (+ open-helper for macOS).

usage: new_stage.py OUT_DIR [--title RHYTHM DRAGON] [--subtitle "..."] [--bpm 120]
Refuses to overwrite an existing index.html or stage.json.
"""
import argparse, json, os, shutil, stat

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, "..", "assets", "stage", "index.html")

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--title", nargs=2, default=["RHYTHM", "DRAGON"])
ap.add_argument("--subtitle", default="EUCLID / DANCE")
ap.add_argument("--bpm", type=int, default=120)
a = ap.parse_args()

os.makedirs(a.out, exist_ok=True)
for name in ("index.html", "stage.json"):
    if os.path.exists(os.path.join(a.out, name)):
        raise SystemExit(f"{name} already exists in {a.out}; not overwriting")
shutil.copy(TPL, os.path.join(a.out, "index.html"))
cfg = {
    "title": a.title, "subtitle": a.subtitle, "bpm": a.bpm, "barsPerSection": 4,
    "video": "dancer.mp4", "poster": "poster.png",
    "sections": [
        {"name": "INTRO", "kick": [3, 8, 0], "snare": None, "hat": [4, 16, 2], "bass": False,
         "cap": "E(3,8)：把 3 个鼓点尽量均匀地放进 8 格 —— 这就是 Tresillo。"},
        {"name": "GROOVE", "kick": [3, 8, 0], "snare": [2, 8, 2], "hat": [8, 16, 1], "bass": False,
         "cap": "欧几里得求最大公约数的那几步余数，恰好给出最均匀的分布。"},
        {"name": "COMBO", "kick": [5, 8, 0], "snare": [2, 8, 2], "hat": [12, 16, 0], "bass": True,
         "cap": "E(5,8)：5 个点放进 8 格 —— 古巴的 Cinquillo。"},
        {"name": "CLIMAX", "kick": [7, 16, 0], "snare": [4, 16, 2], "hat": [16, 16, 0], "bass": True,
         "cap": "E(7,16)：16 格放 7 个点 —— 桑巴的骨架。"},
        {"name": "POSE", "kick": [3, 8, 0], "snare": [1, 8, 4], "hat": None, "bass": False,
         "cap": "均匀，但不平均 —— 律动就藏在这点不对称里。"},
    ],
}
json.dump(cfg, open(os.path.join(a.out, "stage.json"), "w"), ensure_ascii=False, indent=2)
opener = os.path.join(a.out, "双击打开.command")
if not os.path.exists(opener):
    open(opener, "w").write('#!/bin/zsh\ncd "$(dirname "$0")"\nPORT=${PORT:-8766}\n'
                            'lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1 || (python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 &)\n'
                            'sleep 1\nopen "http://127.0.0.1:$PORT/index.html"\n')
    os.chmod(opener, os.stat(opener).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
loop = cfg["barsPerSection"] * len(cfg["sections"]) * 16 * (60 / a.bpm / 4)
print(f"stage created in {a.out}; loop length {loop:.2f}s -> join dancer clips to --length {loop:g}")
