"""Idempotent resource check/install for the BlenderBrain pipeline.
Run via run.sh (which sets BB_BLENDER, BB_MODULES, BB_VER and PYTHONPATH).
  setup.py [atlas]            -> ensure deps + add-on + (optional) atlas; print STATUS/READY
  setup.py --find <atlas> <kw>-> list region acronyms whose name/acronym matches <kw>
Fast when everything is already present. Emits compact lines only.
"""
import os, sys, json, subprocess, importlib, glob, shutil

BLENDER = os.environ["BB_BLENDER"]; MODULES = os.environ["BB_MODULES"]; VER = os.environ.get("BB_VER", "")
BPY = sys.executable
args = sys.argv[1:]

def have(m):
    try: importlib.import_module(m); return True
    except Exception: return False

# ---- region search mode (assumes deps already installed) ----
if args and args[0] == "--find":
    atlas, kw = args[1], args[2].lower()
    from brainglobe_atlasapi import BrainGlobeAtlas
    a = BrainGlobeAtlas(atlas, check_latest=False)
    hits = 0
    for s in a.structures.values():
        if kw in s["name"].lower() or kw in s["acronym"].lower():
            try: mesh = os.path.exists(a.meshfile_from_structure(s["acronym"]))
            except Exception: mesh = False
            if mesh:
                print(f'{s["acronym"]}\t{s["name"]}'); hits += 1
    if not hits: print(f"(no mesh-backed structures matching '{kw}' in {atlas})")
    sys.exit(0)

status = {}

# ---- python deps into Blender's user scripts/modules (app bundle is read-only) ----
need = [(m, p) for m, p in (("brainglobe_atlasapi", "brainglobe-atlasapi"),
                            ("imageio_ffmpeg", "imageio-ffmpeg")) if not have(m)]
installed_bg = False
for m, pkg in need:
    subprocess.run([BPY, "-m", "pip", "install", "--target", MODULES, "--upgrade", pkg],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if m == "brainglobe_atlasapi": installed_bg = True
if installed_bg:
    # drop the numpy pip pulled in so Blender's bundled (ABI-matched) numpy is used
    for p in (glob.glob(os.path.join(MODULES, "numpy")) + glob.glob(os.path.join(MODULES, "numpy.libs"))
              + glob.glob(os.path.join(MODULES, "numpy-*.dist-info"))):
        shutil.rmtree(p, ignore_errors=True)
importlib.invalidate_caches()
status["brainglobe_atlasapi"] = "installed" if any(m == "brainglobe_atlasapi" for m, _ in need) else "present"
status["imageio_ffmpeg"]      = "installed" if any(m == "imageio_ffmpeg" for m, _ in need) else "present"

# ---- BlenderBrain add-on (install the main-branch extension, which imports brainglobe_atlasapi) ----
extdir = os.path.join(os.path.expanduser("~/Library/Application Support/Blender"), VER,
                      "extensions", "user_default", "BlenderBrain")
if os.path.isdir(extdir):
    status["addon"] = "present"
else:
    import tempfile, urllib.request, zipfile
    tmp = tempfile.mkdtemp(); base = "https://raw.githubusercontent.com/ArtemKirsanov/BlenderBrain/main/BlenderBrain/"
    try:
        for fn in ("__init__.py", "blender_manifest.toml"):
            urllib.request.urlretrieve(base + fn, os.path.join(tmp, fn))
        zp = os.path.join(tmp, "bb.zip")
        with zipfile.ZipFile(zp, "w") as z:
            z.write(os.path.join(tmp, "__init__.py"), "__init__.py")
            z.write(os.path.join(tmp, "blender_manifest.toml"), "blender_manifest.toml")
        subprocess.run([BLENDER, "--command", "extension", "install-file", "-r", "user_default", "-e", zp],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        status["addon"] = "installed" if os.path.isdir(extdir) else "FAILED"
    except Exception as e:
        status["addon"] = "FAILED: %r" % e

# ---- atlas (optional) ----
atlas = args[0] if args else None
try:
    from brainglobe_atlasapi.list_atlases import get_downloaded_atlases
    dl = list(get_downloaded_atlases())
    if atlas and atlas not in dl:
        from brainglobe_atlasapi import BrainGlobeAtlas
        BrainGlobeAtlas(atlas)               # downloads
        dl = list(get_downloaded_atlases())
except Exception as e:
    dl = []; status["atlas_error"] = "%r" % e
status["atlases_downloaded"] = dl

print("STATUS", json.dumps(status))
ok = (atlas in dl) if atlas else (len(dl) > 0)
ready = ok and status.get("addon", "").startswith(("present", "installed")) \
        and "FAILED" not in status.get("brainglobe_atlasapi", "")
print("READY" if ready else "NOT_READY (see STATUS)")
