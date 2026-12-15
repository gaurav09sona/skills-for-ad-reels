"""Loads API keys from env or skill_dir/.env (KEY=value lines). Never print keys."""
import os, pathlib
def load():
    f = pathlib.Path(__file__).resolve().parent.parent / ".env"
    if f.exists():
        for ln in f.read_text(encoding="utf-8").splitlines():
            if "=" in ln and not ln.strip().startswith("#"):
                k, v = ln.split("=", 1); os.environ.setdefault(k.strip(), v.strip().strip('"\''))
def key(name):
    load(); return os.environ.get(name, "")
