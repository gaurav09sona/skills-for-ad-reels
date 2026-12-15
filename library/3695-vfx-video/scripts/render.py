#!/usr/bin/env python3
"""Canonical runner — render any vfxkit project to MP4 or a still PNG.

A "project" is a .py file that defines a module-level ``build()`` (or
``build_comp()``) returning a configured :class:`vfxkit.Composition`. This runner
puts the skill root on ``sys.path`` (so ``import vfxkit`` works from anywhere),
imports the project, calls build(), then renders.

Usage:
  python scripts/render.py PROJECT.py [OUT.mp4] [options]

Options:
  --still T          render a single PNG at time T (fast layout check)
  --out PATH         output path (default: <project>.mp4 / .png)
  --fps N            override fps
  --duration S       override duration
  --mb N             motion-blur sub-frames (e.g. 8); 0 = off
  --crf N            x264 quality (default 18; 23 = web, 16 = archival)
  --preset P         x264 preset (ultrafast for drafts, medium/slow for finals)
"""
import argparse
import importlib.util
import os
import sys

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SKILL_ROOT not in sys.path:
    sys.path.insert(0, SKILL_ROOT)
os.environ.setdefault("VFXKIT_HOME", SKILL_ROOT)


def load_build(project_path: str):
    spec = importlib.util.spec_from_file_location("vfx_project", project_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn = getattr(mod, "build", None) or getattr(mod, "build_comp", None)
    if fn is None:
        raise SystemExit(f"{project_path} must define build() returning a vfxkit.Composition")
    return fn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("out", nargs="?", default=None)
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--out", dest="out_opt", default=None)
    ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--mb", type=int, default=0)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    args = ap.parse_args()

    build = load_build(args.project)
    comp = build()
    if args.fps:
        comp.fps = args.fps
    if args.duration:
        comp.duration = args.duration

    base = os.path.splitext(args.project)[0]
    out = args.out or args.out_opt

    if args.still is not None:
        path = out or (base + ".png")
        comp.save_frame(args.still, path, motion_blur=args.mb)
        print("still ->", path, f"({os.path.getsize(path)} bytes)")
        return

    path = out or (base + ".mp4")
    comp.render_video(path, crf=args.crf, preset=args.preset, motion_blur=args.mb)
    print("video ->", path, f"({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
