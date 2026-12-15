#!/usr/bin/env python3
"""
run_examples.py - fetch (or verify) the example media, render every example in every format with QC, and
print where the MP4s and contact sheets are.

  python -I run_examples.py                         # media in $VEP_MEDIA (or examples/media), outputs in $VEP_OUT (or examples/out)
  python -I run_examples.py --only cinematic --draft
  python -I run_examples.py --vegas                 # also build editable VEGAS projects (needs the vegas-pro-19 skill)
Examples: short-story (animated captions), cinematic, promo-tutorial, jumpcut-talk. Each renders 16:9 and 9:16.
"""
import argparse
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")


def main():
    ap = argparse.ArgumentParser(description="Render all examples (both formats) with QC.")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--encoder")
    ap.add_argument("--skip-fetch", action="store_true")
    ap.add_argument("--vegas", action="store_true")
    a = ap.parse_args()
    os.environ.setdefault("VEP_MEDIA", os.path.join(HERE, "media"))
    os.environ.setdefault("VEP_OUT", os.path.join(HERE, "out"))
    if not a.skip_fetch:
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "fetch_media.py"), "--dest", os.environ["VEP_MEDIA"]])
        if r.returncode:
            print("media missing or changed; see above"); return 1
    # real-media examples only (ffbuild-test is the synthetic engine test, run by tests/ and its own script)
    jobs = sorted(j for j in glob.glob(os.path.join(HERE, "*", "job.json")) if "${VEP_MEDIA}" in open(j, encoding="utf-8").read())
    if a.only:
        jobs = [j for j in jobs if os.path.basename(os.path.dirname(j)) in a.only]
    summary = []
    for j in jobs:
        name = os.path.basename(os.path.dirname(j))
        res = os.path.join(os.environ["VEP_OUT"], name, "job.ffbuild.result.json")
        os.makedirs(os.path.dirname(res), exist_ok=True)
        cmd = [sys.executable, os.path.join(SCRIPTS, "ffbuild.py"), j, "--qc", "--result", res]
        if a.draft:
            cmd.append("--draft")
        if a.encoder:
            cmd += ["--encoder", a.encoder]
        print("\n#### %s" % name, flush=True)
        rc = subprocess.run(cmd).returncode
        out = json.load(open(res, encoding="utf-8"))
        for o in out["outputs"]:
            r = o.get("render", {})
            qc = (o.get("qc") or {}).get("report", ["(no qc)"])[0]
            summary.append("%-16s %-5s %s  %s" % (name, o.get("format"), r.get("file", o.get("error")), qc.split()[1] if "QC" in qc else qc))
        if a.vegas and rc == 0:
            subprocess.run([sys.executable, os.path.join(SCRIPTS, "vegas_prep.py"), j, "--run",
                            "--out-dir", os.path.join(os.environ["VEP_OUT"], name, "vegas")])
    print("\n" + "\n".join(summary))
    print("contact sheets: <output>-sheet.png next to each MP4; look at every tile (references/checklist.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
