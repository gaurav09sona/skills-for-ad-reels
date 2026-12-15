"""Shared by speak.py and align.py: where the voice packages live, and word-time helpers. Standard library only."""
import importlib
import os
import sys
from pathlib import Path


def voice_home():
    """Same rule as voiceHome() in voice-setup.mjs."""
    if os.environ.get("UMD_VOICE_HOME"):
        return Path(os.environ["UMD_VOICE_HOME"])
    if sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "umd" / "voice"
    cache = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(cache) / "umd" / "voice"


def home_python():
    venv = voice_home() / "venv"
    return venv / "Scripts" / "python.exe" if sys.platform == "win32" else venv / "bin" / "python"


def require(module, setup):
    """Import a speech package, restarting once inside the voice folder's Python when it is not in this one."""
    if (voice_home() / "hf").exists():
        os.environ.setdefault("HF_HOME", str(voice_home() / "hf"))
    try:
        return importlib.import_module(module)
    except ImportError as e:
        py = home_python()
        if py.exists() and not os.environ.get("UMD_VOICE_RESTARTED"):
            import subprocess
            env = {**os.environ, "UMD_VOICE_RESTARTED": "1"}
            sys.exit(subprocess.call([str(py), *sys.argv], env=env))
        sys.stderr.write(f"This needs the '{module}' speech package ({e}).\nSee what it would install: node {setup}\n")
        sys.exit(2)


def fill_times(words, lo, hi):
    """Give words without a time an even share of the gap they sit in, and mark them as guesses."""
    i = 0
    while i < len(words):
        if words[i]["start"] is not None:
            i += 1
            continue
        j = i
        while j < len(words) and words[j]["start"] is None:
            j += 1
        a = words[i - 1]["end"] if i else lo
        b = max(a, words[j]["start"] if j < len(words) else hi)
        step = (b - a) / (j - i)
        for k in range(i, j):
            words[k].update(start=a + step * (k - i), end=a + step * (k - i + 1), guess=True)
        i = j
    return words
