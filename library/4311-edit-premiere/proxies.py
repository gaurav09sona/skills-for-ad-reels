#!/usr/bin/env python3
"""
proxies.py — generate Kdenlive proxy clips (low-res editing stand-ins) for the heavy media in a take,
so playback is smooth. Export is unaffected: Kdenlive swaps back to the originals on render.

  python3 proxies.py TAKE_DIR [--force]

Proxies the big decoders: the 4K NINJAU, the subject matte, and the design .mov files. Opaque sources
-> H.264 (yuv420p); ALPHA sources (matte/transparent designs) -> ProRes 4444 (alpha preserved, so the
cutout/overlays still look right in preview). All scaled so the longest side is ~640px (tiny, instant
decode). Writes TAKE/proxy/*.mov + TAKE/proxy/proxy_map.json {original_abspath: proxy_abspath}; the
build picks that map up automatically (build_cut) so the next compose edits off the proxies.
"""
import sys, os, glob, json, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed

FFMPEG = os.environ.get("KDENLIVE_FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("KDENLIVE_FFPROBE", "ffprobe")
SCALE = "scale='if(gte(iw,ih),640,-2)':'if(gte(iw,ih),-2,640)'"   # longest side 640, even dims


def has_alpha(path):
    pf = subprocess.run([FFPROBE, "-v", "0", "-select_streams", "v:0", "-show_entries",
                         "stream=pix_fmt", "-of", "default=nk=1:nw=1", path],
                        capture_output=True, text=True).stdout.strip()
    return any(k in pf for k in ("yuva", "rgba", "bgra", "argb", "ya8", "ya16"))


def heavy_sources(take):
    out = []
    out += [f for f in glob.glob(os.path.join(take, "NINJAU_*.MOV")) if "/._" not in f]
    m = os.path.join(take, "matte", "subject_matte.mov")
    if os.path.isfile(m):
        out.append(m)
    out += sorted(glob.glob(os.path.join(take, "broll", "designs", "*.mov")))
    return [os.path.abspath(p) for p in out]


def proxy_name(src, pdir):
    h = hashlib.md5(src.encode()).hexdigest()[:8]
    return os.path.join(pdir, f"{os.path.splitext(os.path.basename(src))[0]}.{h}.mov")


def make_proxy(src, dst, force):
    if os.path.isfile(dst) and not force and os.path.getmtime(dst) >= os.path.getmtime(src):
        return dst, "cached"
    if has_alpha(src):                                  # preserve alpha so preview compositing is correct
        vcodec = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
    else:
        vcodec = ["-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    cmd = ([FFMPEG, "-y", "-v", "error", "-i", src, "-vf", SCALE, "-an"] + vcodec + [dst])
    subprocess.run(cmd, check=True)
    return dst, "made"


def main():
    take = sys.argv[1].rstrip("/")
    force = "--force" in sys.argv
    pdir = os.path.join(take, "proxy"); os.makedirs(pdir, exist_ok=True)
    srcs = heavy_sources(take)
    if not srcs:
        sys.exit("no heavy sources found to proxy")
    jobs = [(s, proxy_name(s, pdir)) for s in srcs]

    pmap = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(make_proxy, s, d, force): (s, d) for s, d in jobs}
        for f in as_completed(futs):
            s, d = futs[f]
            try:
                dst, how = f.result()
                pmap[s] = dst
                print(f"  [{how}] {os.path.basename(s)} -> {os.path.basename(dst)}")
            except subprocess.CalledProcessError:
                print(f"  !! proxy failed: {os.path.basename(s)} (will edit off the original)")

    json.dump(pmap, open(os.path.join(pdir, "proxy_map.json"), "w"), indent=2)
    print(f"wrote {os.path.join(pdir, 'proxy_map.json')} ({len(pmap)} proxies)")


if __name__ == "__main__":
    main()
