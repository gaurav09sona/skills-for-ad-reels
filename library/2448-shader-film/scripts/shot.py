#!/usr/bin/env python3
"""Rendert Einzelbilder eines shader-film (film.html) per Playwright und Software-WebGL.

python shot.py film.html [Zeiten...] [--size 1280x720 --size 390x844] [--out DIR] [--sound] [--sequence FPS]

Exit 0 ohne Fehler, 1 bei Console- oder Page-Fehlern, 2 wenn kein Browser startet.
"""
import argparse
import pathlib
import sys
import tempfile

ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
RAF2 = "()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"

# Schwarzbild-Check: Helligkeit des 99,5-%-Perzentils (0..255), also der hellsten Pixel. Der
# Hintergrund soll dunkel sein und zaehlt nicht; gewarnt wird, wenn kein helles Motiv im Bild ist.
# Gemessen am Geruest (Texte ausgeblendet): Bilder mit Motiv 68-205, reiner Hintergrund 13,
# schwarze Bilder (Fade-in bei T=0, Ende) 2.
DARK = 40.0

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def die_browser(e1, e2):
    print("Kein Browser startbar.\n  gebuendeltes Chromium: %s\n  channel=chrome: %s" % (str(e1).splitlines()[0], str(e2).splitlines()[0]))
    print("Einrichten: python -m pip install playwright  und  python -m playwright install chromium")
    sys.exit(2)


def launch(pw):
    try:
        return pw.chromium.launch(args=ARGS)
    except Exception as e1:
        try:
            return pw.chromium.launch(channel="chrome", args=ARGS)
        except Exception as e2:
            die_browser(e1, e2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("times", nargs="*", type=float)
    ap.add_argument("--size", action="append", metavar="WxH")
    ap.add_argument("--out")
    ap.add_argument("--sound", action="store_true")
    ap.add_argument("--sequence", type=float, metavar="FPS")
    a = ap.parse_args()

    f = pathlib.Path(a.html).resolve()
    if not f.is_file():
        print("Datei nicht gefunden:", f)
        return 2
    sizes = []
    for s in a.size or ["1280x720", "390x844"]:
        w, h = s.lower().split("x")
        sizes.append((int(w), int(h)))
    if a.sequence and len(sizes) > 1:
        # eine Bildfolge hat genau ein Format: die erste Groesse (Default 1280x720)
        sizes = sizes[:1]
        print("--sequence: nur %dx%d" % sizes[0])
    out = pathlib.Path(a.out) if a.out else pathlib.Path(tempfile.mkdtemp(prefix="shader-film-"))
    out.mkdir(parents=True, exist_ok=True)
    print("Out:", out)

    try:
        import io
        from PIL import Image
        def bright(pg):
            # eigener Screenshot ohne HTML-Texte und Labels: gemessen wird nur, was der Shader zeigt
            pg.evaluate("document.body.classList.add('__probe')")
            png = pg.screenshot()
            pg.evaluate("document.body.classList.remove('__probe')")
            hist = Image.open(io.BytesIO(png)).convert("L").histogram()
            limit, acc = sum(hist) * 0.995, 0
            for v, n in enumerate(hist):
                acc += n
                if acc >= limit:
                    return float(v)
            return 255.0
    except ImportError:
        print("Hinweis: Pillow fehlt, der Schwarzbild-Check entfaellt (python -m pip install pillow).")
        bright = None

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        die_browser(e, e)

    errs = []  # (art, ort, text)
    nshots = 0

    def watch(pg, where):
        pg.on("console", lambda m: m.type == "error" and errs.append(("console", where(), m.text)))
        pg.on("pageerror", lambda e: errs.append(("pageerror", where(), str(e))))

    with sync_playwright() as pw:
        br = launch(pw)
        film = None
        for (w, h) in sizes:
            ctx = {"t": "load"}
            pg = br.new_page(viewport={"width": w, "height": h})
            watch(pg, lambda: "%dx%d @%s" % (w, h, ctx["t"]))
            pg.goto(f.as_uri())
            pg.add_style_tag(content="body.__probe .cap,body.__probe .lab{visibility:hidden!important}")
            pg.evaluate("document.fonts.ready.then(()=>1)")
            if not pg.evaluate("typeof window.__seek==='function'&&!!window.__film"):
                print("%dx%d: __seek/__film fehlt (Seite initialisiert nicht), siehe Fehler unten" % (w, h))
                errs.append(("fehler", "%dx%d" % (w, h), "__seek/__film nicht vorhanden"))
                pg.close()
                continue
            film = pg.evaluate("window.__film")
            S, D, TR = film["START"], film["DUR"], film["TR"]
            if a.sequence:
                n = int(D * a.sequence) + 1
                times = [i / a.sequence for i in range(n)]
            elif a.times:
                times = a.times
            else:
                times = []
                for j, s in enumerate(S):
                    lo = s + (TR if j > 0 else 0)
                    hi = (S[j + 1] - TR) if j + 1 < len(S) else D
                    times.append(round((lo + hi) / 2, 2))
                    if j > 0:
                        times.append(s)
                times.append(D - 0.5)
                times = sorted(set(times))
            low = []
            for i, t in enumerate(times):
                ctx["t"] = "%.2f" % t
                try:
                    pg.evaluate("t=>window.__seek(t)", t)
                except Exception as e:  # Fehler im Seek selbst (JS-Laufzeitfehler in render)
                    errs.append(("pageerror", "%dx%d @%.2f" % (w, h, t), str(e).splitlines()[0]))
                pg.evaluate(RAF2)
                if a.sequence:
                    p = out / ("f%05d.png" % i)
                else:
                    p = out / ("t%06.2f_%dx%d.png" % (t, w, h))
                pg.screenshot(path=str(p))
                nshots += 1
                b = bright(pg) if bright else None
                if b is not None and b < DARK:
                    low.append(t)
                if not a.sequence or i % max(1, int(a.sequence)) == 0:
                    print("%s  t=%.2f  %dx%d  Helligkeit (hellste 0,5 %%, ohne Texte) %s%s" % (
                        p.name, t, w, h, "%.1f" % b if b is not None else "n/a",
                        "  WARNUNG dunkel (<%g)" % DARK if b is not None and b < DARK else ""))
            if a.sequence and low:
                print("WARNUNG: %d von %d Frames unter Helligkeit %g (erste bei t=%.2f)" % (len(low), len(times), DARK, low[0]))
            pg.close()

        if a.sound:
            w, h = sizes[0]
            ctx = {"t": "sound"}
            pg = br.new_page(viewport={"width": w, "height": h})
            before = len(errs)
            watch(pg, lambda: "%dx%d @%s" % (w, h, ctx["t"]))
            pg.goto(f.as_uri())
            if pg.query_selector("#go") and pg.is_visible("#go"):
                pg.click("#go")
                pg.wait_for_timeout(1000)
                print("sound: #go geklickt, 1 s gelaufen, %d Fehler" % (len(errs) - before))
            else:
                print("sound: #go nicht sichtbar (Seite initialisiert nicht)")
            pg.close()
        br.close()

    nc = sum(1 for e in errs if e[0] == "console")
    npe = sum(1 for e in errs if e[0] == "pageerror")
    for kind, where, text in errs:
        print("%s [%s]: %s" % (kind.upper(), where, text))
    print("Summe Fehler: %d (console %d + pageerror %d + sonstige %d), %d Bilder" % (
        len(errs), nc, npe, len(errs) - nc - npe, nshots))
    if a.sequence and nshots:
        print("ffmpeg -framerate %g -i %s -c:v libx264 -preset veryfast -pix_fmt yuv420p %s" % (
            a.sequence, (out / "f%05d.png").as_posix(), (out / "film.mp4").as_posix()))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
