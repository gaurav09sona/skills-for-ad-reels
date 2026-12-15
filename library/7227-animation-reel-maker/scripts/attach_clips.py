"""Attach your own downloaded clips: python attach_clips.py <reel_dir> <folder_with_mp4s>  (files sorted by name -> scenes in order)."""
import json, pathlib, shutil, sys
d = pathlib.Path(sys.argv[1]); src = sorted(pathlib.Path(sys.argv[2]).glob("*.mp4")); sc = json.loads((d / "scenes.json").read_text(encoding="utf-8")); (d / "clips").mkdir(exist_ok=True)
for s, f in zip(sc, src):
    dst = d / "clips" / f"scene{s['id']}.mp4"; shutil.copy(f, dst); s["clip"] = str(dst); print("scene", s["id"], "<-", f.name)
(d / "scenes.json").write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")
