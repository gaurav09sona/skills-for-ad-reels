#!/usr/bin/env python3
"""
fetch_media.py - download the freely licensed example media listed in media.json.

The media are NOT stored in the repository (size + the Mixkit licence forbids redistributing raw files).
Every file is downloaded from its original source into its own folder, then checked against the
size and SHA-256 recorded in media.json. Nothing downloaded is ever executed.

Usage:
  python -I fetch_media.py                         # all items -> $VEP_MEDIA or ./media next to this script
  python -I fetch_media.py --dest D:/vep-media     # another folder
  python -I fetch_media.py --only sintel-trailer librivox-magi
  python -I fetch_media.py --list                  # what would be downloaded, with licences
  python -I fetch_media.py --verify                # only check files already present
  python -I fetch_media.py --pin                   # (maintainers) record size + sha256 of what was downloaded

Layout: <dest>/<id>/<file>. Example jobs reference ${VEP_MEDIA}/<id>/<file>.
Credits and licences: CREDITS.md (generated from media.json with --credits).
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "media.json")
UA = "vep-fetch-media/0.1 (example-media downloader; python-urllib)"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dst, expect_size=None):
    tmp = dst + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0) or expect_size or 0
        got = 0
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
            got += len(b)
            if total:
                sys.stdout.write("\r  %5.1f%% %.1f/%.1f MB" % (100.0 * got / total, got / 1e6, total / 1e6))
                sys.stdout.flush()
    sys.stdout.write("\r  %.1f MB in %.0fs%s\n" % (got / 1e6, time.time() - t0, " " * 20))
    os.replace(tmp, dst)


def main():
    ap = argparse.ArgumentParser(description="Download the example media (free licences) listed in media.json.")
    ap.add_argument("--dest", default=os.environ.get("VEP_MEDIA") or os.path.join(HERE, "media"),
                    help="target folder (default: $VEP_MEDIA or examples/media)")
    ap.add_argument("--only", nargs="*", help="item ids to fetch")
    ap.add_argument("--list", action="store_true", help="list items and licences, download nothing")
    ap.add_argument("--verify", action="store_true", help="only verify files already present")
    ap.add_argument("--pin", action="store_true", help="write size/sha256 of downloaded files back into media.json")
    ap.add_argument("--credits", help="write a CREDITS.md from media.json to this path and exit")
    a = ap.parse_args()

    man = json.load(open(MANIFEST, encoding="utf-8"))
    items = [i for i in man["items"] if not a.only or i["id"] in a.only]
    if a.credits:
        write_credits(man, a.credits)
        print("credits:", a.credits)
        return 0
    if a.list:
        tot = 0
        for i in items:
            tot += i.get("size", 0)
            print("%-24s %8.1f MB  %-34s %s" % (i["id"], i.get("size", 0) / 1e6, i["license"], i["url"]))
        print("total %.1f MB -> %s" % (tot / 1e6, a.dest))
        return 0

    bad = 0
    for i in items:
        folder = os.path.join(a.dest, i["id"])
        os.makedirs(folder, exist_ok=True)  # one folder per download (untrusted data stays apart)
        name = i.get("file") or os.path.basename(i["url"].split("?")[0])
        # size/sha256 in the manifest describe `target` (the extracted member for zip items)
        target = os.path.join(folder, i.get("extract") or name)
        print("[%s] %s" % (i["id"], i["title"]))
        have = os.path.exists(target) and (not i.get("sha256") or os.path.getsize(target) == i.get("size"))
        if have and (a.verify or a.pin or i.get("sha256")):
            pass
        elif a.verify:
            print("  MISSING", target); bad += 1; continue
        else:
            arch = os.path.join(folder, name)
            try:
                download(i["url"], arch, None if i.get("extract") else i.get("size"))
            except Exception as e:
                print("  DOWNLOAD FAILED:", e); bad += 1; continue
            if i.get("extract"):
                with zipfile.ZipFile(arch) as z:  # extract one named member only, never run anything
                    member = next(m for m in z.namelist() if m.endswith(i["extract"]))
                    with z.open(member) as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst, 1 << 20)
                os.remove(arch)  # the archive this run downloaded (exact path)
        check = target
        if a.pin:
            i["size"], i["sha256"] = os.path.getsize(check), sha256(check)
            print("  pinned", i["size"], i["sha256"][:16])
            continue
        if i.get("sha256"):
            s = sha256(check)
            if s != i["sha256"] or os.path.getsize(check) != i.get("size"):
                print("  HASH MISMATCH (source changed?)", s); bad += 1
            else:
                print("  ok", target)
        else:
            print("  ok (not pinned)", target)
    if a.pin:
        with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
            json.dump(man, f, indent=2, ensure_ascii=False)
            f.write("\n")
    return 1 if bad else 0


def write_credits(man, path):
    L = ["# Example media credits", "",
         "Media used by the example jobs. **None of these files are stored in this repository**: run",
         "`python -I examples/fetch_media.py` to download them from their original sources (URL, size and",
         "SHA-256 are pinned in `examples/media.json`). Licences were checked on the source pages on %s." % man.get("checked", "?"),
         "Rendered example outputs are derivative works and keep the attribution below.", "",
         "| id | title | author | source | licence | used in |", "|---|---|---|---|---|---|"]
    for i in man["items"]:
        L.append("| `%s` | %s | %s | [page](%s) · [file](%s) | %s | %s |" % (
            i["id"], i["title"], i["author"], i["page"], i["url"],
            "[%s](%s)" % (i["license"], i["licenseUrl"]), ", ".join(i.get("usedIn", []))))
    L += ["", "## Licences in short", ""]
    for k, v in man.get("licenses", {}).items():
        L.append("- **%s** — %s" % (k, v))
    L += ["", "Generated assets (sound effects, light leaks, LUTs, title cards) are made by the scripts in this",
          "repository and are covered by the repository licence; see `THIRD_PARTY.md`.", ""]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    sys.exit(main())
