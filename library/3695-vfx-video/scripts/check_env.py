#!/usr/bin/env python3
"""Environment check for vfx-video. Exit 0 = core ready (numpy/scipy/pillow/ffmpeg).

Manim is optional; LaTeX is optional (only for Manim's MathTex/Tex).
Run:  python3 scripts/check_env.py
"""
import shutil
import sys

G, R, Y, X = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[0m"


def line(c, tag, msg):
    print(f"{c}[{tag}]{X} {msg}")


def main() -> int:
    core_ok = True
    for mod in ("numpy", "scipy", "PIL"):
        try:
            m = __import__(mod)
            v = getattr(m, "__version__", "?")
            line(G, " ok ", f"{mod} {v}")
        except Exception as e:
            core_ok = False
            line(R, "FAIL", f"cannot import {mod}: {e}")
            line(Y, "fix ", "run scripts/setup.sh")

    if shutil.which("ffmpeg"):
        line(G, " ok ", "ffmpeg present")
    else:
        core_ok = False
        line(R, "FAIL", "ffmpeg missing (required to encode MP4)")
        line(Y, "fix ", "mac: brew install ffmpeg ; linux: apt-get install ffmpeg")

    # optional
    try:
        import manim  # noqa
        line(G, " ok ", f"manim {manim.__version__} (optional)")
    except Exception:
        line(Y, "info", "manim not installed (optional — only for LaTeX vector math)")
    line(G if shutil.which("latex") else Y, " ok " if shutil.which("latex") else "info",
         "LaTeX present" if shutil.which("latex") else "LaTeX absent (only needed for Manim MathTex)")

    print()
    print("CJK text: vfxkit auto-detects PingFang/Noto; pass cjk=True for Chinese text layers.")
    print()
    if core_ok:
        line(G, "PASS", "core ready — you can render special-effects video.")
        return 0
    line(R, "STOP", "core incomplete — fix FAIL items above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
