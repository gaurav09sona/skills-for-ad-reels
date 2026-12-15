#!/usr/bin/env python3
"""Langkah 3: render edit.json jadi gambar diam, pratinjau, atau MP4 final bersuara.

Pakai:
  python render.py PROYEK --still 0.5,3,6.2,9     gambar diam di detik itu -> PROYEK/still/ + still/kontak.jpg
  python render.py PROYEK --pratinjau              540p 15 fps cepat -> PROYEK/pratinjau.mp4 (bersuara)
  python render.py PROYEK                          final -> PROYEK/final/<judul>.mp4
Opsi: --mulai 0 --sampai 5 (sebagian), --sub N (subbingkai motion blur; bawaan edit.json "blur" atau 1),
      --bisu (tanpa suara), --crf 18.

Cara kerja: server lokal kecil menyajikan folder proyek + aset skill, Chrome tanpa layar (Playwright) membuka
mesin-edit.html, memanggil renderBatch(t) yang menggambar setiap bingkai sebagai fungsi murni waktu, lalu JPEG-nya
dialirkan ke ffmpeg. Suara dirakit mix.py dari suara.wav + musik + bunyi (sfx.json dari mesin).
"""
import argparse
import base64
import functools
import http.server
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
from umum import ASSETS, FFMPEG, baca, jalankan, proyek, tulis

sys.path.insert(0, str(Path(__file__).parent))


class Penyaji(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, data_js=b"", **k):
        self.data_js = data_js
        super().__init__(*a, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        jalur = self.path.split("?")[0]
        if jalur in ("/", "/index.html"):
            return self.kirim((ASSETS / "mesin-edit.html").read_bytes(), "text/html; charset=utf-8")
        if jalur == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if jalur == "/_data.js":
            return self.kirim(self.data_js, "application/javascript; charset=utf-8")
        if jalur.startswith("/_skill/"):
            p = ASSETS / jalur[len("/_skill/"):]
            if p.is_file():
                jenis = {".js": "application/javascript", ".woff2": "font/woff2", ".ttf": "font/ttf"}.get(p.suffix, "application/octet-stream")
                return self.kirim(p.read_bytes(), jenis)
            return self.send_error(404)
        return super().do_GET()

    def kirim(self, isi, jenis):
        self.send_response(200)
        self.send_header("Content-Type", jenis)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)


def data_js(P, skala):
    edit = baca(P / "edit.json")
    kata = baca(P / "kata.json", {"kata": []})
    pot = baca(P / "potongan.json", {"potongan": [], "durasi": edit.get("durasi", 5)})
    isi = (f"window.EDIT={json.dumps(edit, ensure_ascii=False)};\nwindow.KATA={json.dumps(kata, ensure_ascii=False)};\n"
           f"window.POT={json.dumps(pot)};\nwindow.SKALA={skala};\n")
    return isi.encode("utf-8"), edit


def mulai_server(P, js):
    h = functools.partial(Penyaji, directory=str(P), data_js=js)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def buka_browser(p):
    args = ["--disable-web-security", "--force-color-profile=srgb"]
    for kanal in ("chrome", "msedge", None):
        try:
            return p.chromium.launch(channel=kanal, args=args) if kanal else p.chromium.launch(args=args)
        except Exception:
            continue
    raise SystemExit("Chrome/Edge tidak ditemukan untuk Playwright")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyek")
    ap.add_argument("--still")
    ap.add_argument("--pratinjau", action="store_true")
    ap.add_argument("--mulai", type=float, default=0)
    ap.add_argument("--sampai", type=float)
    ap.add_argument("--sub", type=int)
    ap.add_argument("--bisu", action="store_true")
    ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args()
    P = proyek(a.proyek)
    skala = 0.5 if a.pratinjau else 1.0
    js, edit = data_js(P, skala)
    srv, url = mulai_server(P, js)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = buka_browser(p)
        pg = br.new_page(viewport={"width": 540, "height": 960})
        galat = []
        pg.on("pageerror", lambda e: galat.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and galat.append(m.text))
        pg.goto(url)
        pg.wait_for_function("window.siap !== undefined", timeout=20000)
        pg.evaluate("window.siap")
        if galat:
            raise SystemExit("galat mesin: " + " | ".join(galat[:5]))
        M = pg.evaluate("({dur: MESIN.DUR, w: MESIN.W, h: MESIN.H, fps: MESIN.FPS, chunk: MESIN.chunk(), sfx: MESIN.kejadian()})")
        tulis(P / "sfx.json", {"durasi": M["dur"], "kejadian": M["sfx"]})
        print(f"durasi {M['dur']:.2f} dtk, {M['w']}x{M['h']} {M['fps']} fps, {M['chunk']} potongan caption, {len(M['sfx'])} bunyi")

        if a.still:
            folder = P / "still"
            folder.mkdir(exist_ok=True)
            for f in folder.glob("s_*.jpg"):
                f.unlink()
            ts = [float(x) for x in a.still.split(",") if x.strip()]
            for i, t in enumerate(ts):
                b = pg.evaluate("([t]) => renderBatch(t, 0, 1, 1, 0, 0.93)", [t])[0]
                (folder / f"s_{i:02d}_{t:05.2f}.jpg").write_bytes(base64.b64decode(b))
            kolom = min(4, len(ts))
            baris = (len(ts) + kolom - 1) // kolom
            lebar = 360 if M["h"] > M["w"] else 480
            kontak(folder, kolom, lebar)
            print(f"still: {folder}")
            br.close()
            srv.shutdown()
            return

        fps = 15 if a.pratinjau else M["fps"]
        sub = 1 if a.pratinjau else (a.sub or edit.get("blur", 1))
        t0 = max(0.0, a.mulai)
        t1 = min(M["dur"], a.sampai or M["dur"])
        n = int(round((t1 - t0) * fps))
        if a.pratinjau:
            keluar = P / "pratinjau.mp4"
        else:
            (P / "final").mkdir(exist_ok=True)
            nama = "".join(c for c in edit.get("judul", P.name) if c not in '\\/:*?"<>|').strip() or "video"
            keluar = P / "final" / f"{nama}.mp4"
        visual = P / ("_visual_pratinjau.mp4" if a.pratinjau else "_visual.mp4")
        enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps),
                                "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if a.pratinjau else "medium",
                                "-crf", str(28 if a.pratinjau else a.crf), "-pix_fmt", "yuv420p", "-r", str(fps),
                                str(visual)], stdin=subprocess.PIPE)
        mulai = time.time()
        i, batch, terakhir = 0, 6, -1
        while i < n:
            k = min(batch, n - i)
            out = pg.evaluate("([t0, dt, n, s]) => renderBatch(t0, dt, n, s, 0.5, 0.9)", [t0 + i / fps, 1 / fps, k, sub])
            for b in out:
                enc.stdin.write(base64.b64decode(b))
            i += k
            pr = int(100 * i / n) // 10
            if pr != terakhir:
                terakhir = pr
                print(f"  {100 * i / n:5.1f}%  {time.time() - mulai:6.1f} dtk", flush=True)
        enc.stdin.close()
        enc.wait()
        if galat:
            print("PERINGATAN galat mesin:", " | ".join(galat[:5]))
        br.close()
    srv.shutdown()
    if enc.returncode != 0:
        raise SystemExit("ffmpeg gagal menulis video")

    if a.bisu:
        visual.replace(keluar)
    else:
        from mix import rakit_audio
        wav = rakit_audio(P, M["dur"], t0, t1)
        jalankan([FFMPEG, "-v", "error", "-y", "-i", str(visual), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                  "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(keluar)])
        visual.unlink(missing_ok=True)
    print(f"selesai: {keluar}  ({time.time() - mulai:.0f} dtk)")


def kontak(folder, kolom, lebar):
    """Satukan gambar diam jadi satu lembar kontak (xstack, kolom x baris)."""
    berkas = sorted(folder.glob("s_*.jpg"))
    masuk = []
    for f in berkas:
        masuk += ["-i", str(f)]
    n = len(berkas)
    rangkai = "".join(f"[{i}:v]scale={lebar}:-2[v{i}];" for i in range(n))
    isi = "".join(f"[v{i}]" for i in range(n))
    tata = "|".join(f"{(i % kolom) * (lebar + 8)}_{'+'.join(['h0+8'] * (i // kolom)) or '0'}" for i in range(n))
    if n == 1:
        jalankan([FFMPEG, "-v", "error", "-y", *masuk, "-vf", f"scale={lebar}:-2", str(folder / "kontak.jpg")])
        return
    jalankan([FFMPEG, "-v", "error", "-y", *masuk, "-filter_complex",
              f"{rangkai}{isi}xstack=inputs={n}:layout={tata}:fill=0x222222", "-frames:v", "1", str(folder / "kontak.jpg")])


if __name__ == "__main__":
    main()
