#!/usr/bin/env python3
"""Start a new website project from the starter.

    python3 new_site.py <target-folder> [--name "Brand"] [--port 4500]

Creates <target-folder> with the starter site, a private copy of the live animation
gallery at <target-folder>/_gallery/ (never uploaded: it sits outside dist/), and
preview entries in the nearest .claude/launch.json (the file the desktop app reads its
preview servers from; pass --no-launch to skip this) so both can be opened in the browser:

    <slug>-site      serves <target-folder>/dist       (the website)
    <slug>-gallery   serves <target-folder>            (open /_gallery/ for the animations)

Python 3 standard library only. Refuses to overwrite a folder that is not empty.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--name", default="")
    ap.add_argument("--port", type=int, default=4500)
    ap.add_argument("--no-launch", action="store_true", help="do not add preview entries to .claude/launch.json")
    a = ap.parse_args()

    target = Path(a.target).expanduser().resolve()
    if target.exists() and any(target.iterdir()):
        sys.exit(f"{target} already has files in it. Choose a new folder name.")
    shutil.copytree(SKILL / "assets" / "starter", target, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("dist", "__pycache__", ".DS_Store"))

    gallery = (SKILL / "assets" / "gallery" / "index.html").read_text(encoding="utf-8")
    gallery = gallery.replace("../starter/public/assets/", "../public/assets/")
    (target / "_gallery").mkdir(exist_ok=True)
    (target / "_gallery" / "index.html").write_text(gallery, encoding="utf-8")

    if a.name:
        cfg = json.loads((target / "site.json").read_text(encoding="utf-8"))
        cfg["name"] = a.name
        (target / "site.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

    subprocess.run([sys.executable, str(target / "build.py")], check=True, stdout=subprocess.DEVNULL)

    if a.no_launch:
        print(f"created   {target}")
        print(f"preview   python3 -m http.server {a.port} --directory {target}/dist   and   --directory {target}  (then open /_gallery/)")
        return

    # preview entries: use the closest existing .claude/launch.json above the target, else make one beside it
    slug = re.sub(r"[^a-z0-9]+", "-", target.name.lower()).strip("-") or "site"
    base = next((p for p in [target, *target.parents] if (p / ".claude" / "launch.json").exists()), target.parent)
    launch = base / ".claude" / "launch.json"
    cfg = json.loads(launch.read_text(encoding="utf-8")) if launch.exists() else {"version": "0.0.1", "configurations": []}
    used = {c.get("port") for c in cfg["configurations"]}
    port = a.port
    while port in used or port + 1 in used:
        port += 2
    rel = target.relative_to(base).as_posix() if target != base else "."
    for name, folder, p in ((f"{slug}-site", f"{rel}/dist", port), (f"{slug}-gallery", rel, port + 1)):
        cfg["configurations"] = [c for c in cfg["configurations"] if c.get("name") != name]
        cfg["configurations"].append({"name": name, "runtimeExecutable": "python3",
                                      "runtimeArgs": ["-m", "http.server", str(p), "--bind", "127.0.0.1", "--directory", folder],
                                      "port": p})
    launch.parent.mkdir(exist_ok=True)
    launch.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

    print(f"created   {target}")
    print(f"site      preview '{slug}-site'     http://localhost:{port}")
    print(f"gallery   preview '{slug}-gallery'  http://localhost:{port + 1}/_gallery/   (add ?accent=HEX&bg=HEX&ink=HEX or ?dark=1)")
    print(f"launch    {launch}")


if __name__ == "__main__":
    main()
