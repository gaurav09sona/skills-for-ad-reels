"""scenes.json (+ audio/mix.wav or voice.wav) -> reel.mp4. Pillow frames piped into ffmpeg; text via textassets (shaped)."""
import json, math, pathlib, random, re, subprocess, sys
from PIL import Image, ImageDraw
import textassets

SK = pathlib.Path(__file__).resolve().parent.parent
W, H = 1080, 1920
CY = 800  # visual centre of the animated shapes

def hexc(h):
    h = h.lstrip("#"); c = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    return c + ((int(h[6:8], 16),) if len(h) == 8 else (255,))

def ease_out(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def al(c, a): return tuple(c[:3]) + (int(max(0, min(255, a))),)
def norm(w): return re.sub(r"[^\wऀ-ॿ]", "", w)

def gradient(a, b):
    col = Image.new("RGB", (1, H))
    for y in range(H): col.putpixel((0, y), mix(a, b, y / (H - 1)))
    return col.resize((W, H)).convert("RGBA")

class R:
    def __init__(s, st, scenes):
        s.st = st; s.sz = st["safe_zone"]; s.th = {k: {kk: hexc(vv) for kk, vv in v.items()} for k, v in st["themes"].items()}
        s.bgs = {k: gradient(v["bg1"], v["bg2"]) for k, v in s.th.items()}
        s.build_text(scenes)

    def build_text(s, scenes):
        f = s.st["font"]; items = {}; gold = s.st["palette"]["caption_hl"]; white = s.st["palette"]["text"]
        for sc in scenes:
            th = s.th[sc["theme"]]
            for i, ln in enumerate(sc["headline"].split("\n")):
                col = "#%02X%02X%02X" % th["accent" if i % 2 else "text"][:3]
                items[("h", sc["id"], i)] = (ln, col, f["headline_size"])
            if sc.get("footer"): items[("f", sc["id"])] = (sc["footer"], "#FFFFFF", f["footer_size"])
            for w in sc["words"]:
                for c in (gold, white): items[("w", w["w"], c)] = (w["w"], c, f["caption_size"])
        s.t = textassets.build(items, f["family"])

    # ---------- backgrounds / animated visuals ----------
    def visual(s, d, sc, t, lt):
        k, th = sc["visual"], s.th[sc["theme"]]; a1, a2 = th["accent"], th["accent2"]; cx = W / 2
        dur = sc["duration"]; p = lt / dur
        if k == "canvas":   # colourful painting that drains to grey as the crowd judges
            col = mix(a1, (110, 120, 135), ease_out(p * 1.3)); col2 = mix(a2, (80, 92, 110), ease_out(p * 1.3))
            d.rounded_rectangle([cx - 300, CY - 200, cx + 300, CY + 330], 24, fill=(255, 255, 255, 235))
            for i in range(7):
                a = i * 0.9 + 1; r = 70 + 20 * math.sin(t + i); x = cx - 220 + (i % 4) * 150; y = CY - 90 + (i // 4) * 200 + 20 * math.sin(t * 1.3 + i)
                d.ellipse([x - r, y - r, x + r, y + r], fill=al(col if i % 2 else col2, 230))
            n = int(p * 9)
            for i in range(n):  # judging crowd closes in
                x = 130 + i * 110; yy = CY + 400 - 30 * math.sin(t * 2 + i); d.ellipse([x - 38, yy - 38, x + 38, yy + 38], fill=(90, 105, 130, 235)); d.rounded_rectangle([x - 48, yy + 40, x + 48, yy + 170], 40, fill=(90, 105, 130, 235))
        elif k == "glow":   # golden light from the heart
            for i in range(14):
                a = i * math.pi / 7 + t * 0.3; L = 520 + 90 * math.sin(t * 2 + i)
                d.polygon([(cx, CY), (cx + L * math.cos(a - 0.07), CY + L * math.sin(a - 0.07)), (cx + L * math.cos(a + 0.07), CY + L * math.sin(a + 0.07))], fill=al(a1, 55))
            for i, rr in enumerate([260, 190, 120]): d.ellipse([cx - rr, CY - rr, cx + rr, CY + rr], fill=al(a1 if i else a2, 70 + i * 50))
            hb = 1 + 0.08 * math.sin(t * 6); d.polygon([(cx, CY + 70 * hb), (cx - 90 * hb, CY - 20 * hb), (cx - 55 * hb, CY - 75 * hb), (cx, CY - 35 * hb), (cx + 55 * hb, CY - 75 * hb), (cx + 90 * hb, CY - 20 * hb)], fill=al((255, 240, 200), 255))
            rnd = random.Random(sc["id"])
            for i in range(26):
                a = rnd.uniform(0, 6.28); r0 = rnd.uniform(150, 480); y = CY - ((t * rnd.uniform(50, 140) + r0) % 650) + 300; x = cx + r0 * math.cos(a) * 0.8
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=al(a1, 200))
        elif k == "crowd":  # friends' ambitions drift into his head
            xs = [cx - 360, cx - 180, cx, cx + 180, cx + 360]
            for i, x in enumerate(xs):
                bob = 14 * math.sin(t * 2 + i); c = (95, 115, 150, 255) if i != 2 else (230, 235, 245, 255)
                d.ellipse([x - 46, CY + 120 + bob - 46, x + 46, CY + 120 + bob + 46], fill=c); d.rounded_rectangle([x - 60, CY + 180 + bob, x + 60, CY + 360], 50, fill=c)
                if i != 2:
                    for j, (rr, dy) in enumerate([(10, -80), (16, -140)]): d.ellipse([x - rr, CY + bob + dy - rr, x + rr, CY + bob + dy + rr], fill=al(a1, 200))
            k2 = ease_out(lt / 1.2)  # imagined car / house / status icons
            for j, (ix, kind) in enumerate([(cx - 300, "car"), (cx, "house"), (cx + 300, "star")]):
                y = CY - 150 + 20 * math.sin(t * 2 + j); sc2 = k2
                d.ellipse([ix - 130 * sc2, y - 105 * sc2, ix + 130 * sc2, y + 105 * sc2], fill=al(a2, 90), outline=al(a1, 200), width=4)
                if kind == "car": d.rounded_rectangle([ix - 80 * sc2, y - 20 * sc2, ix + 80 * sc2, y + 30 * sc2], 14, fill=al(a1, 240)); d.ellipse([ix - 60 * sc2, y + 15 * sc2, ix - 30 * sc2, y + 45 * sc2], fill=(20, 25, 40, 255)); d.ellipse([ix + 30 * sc2, y + 15 * sc2, ix + 60 * sc2, y + 45 * sc2], fill=(20, 25, 40, 255))
                elif kind == "house": d.polygon([(ix - 80 * sc2, y), (ix, y - 70 * sc2), (ix + 80 * sc2, y)], fill=al(a1, 240)); d.rectangle([ix - 60 * sc2, y, ix + 60 * sc2, y + 60 * sc2], fill=al(a1, 200))
                else:
                    pts = [(ix + (80 if q % 2 == 0 else 34) * sc2 * math.sin(q * math.pi / 5), y - (80 if q % 2 == 0 else 34) * sc2 * math.cos(q * math.pi / 5)) for q in range(10)]; d.polygon(pts, fill=al(a1, 240))
        elif k == "stage":  # stage (warm) vs audience (cool)
            d.polygon([(cx - 80, CY - 420), (cx + 80, CY - 420), (cx + 420, CY + 160), (cx - 420, CY + 160)], fill=al((255, 201, 60), 70))
            d.rectangle([cx - 460, CY + 160, cx + 460, CY + 200], fill=al((120, 70, 30), 255))
            sw = math.sin(t * 3) * 90 * (1 - p) ; fig = (255, 220, 150, 255)
            d.ellipse([cx + sw - 40, CY - 40, cx + sw + 40, CY + 40], fill=fig); d.rounded_rectangle([cx + sw - 55, CY + 45, cx + sw + 55, CY + 160], 40, fill=fig)
            for i in range(7):
                x = 100 + i * 147; bob = 10 * math.sin(t * 2.5 + i); d.ellipse([x - 42, CY + 300 + bob - 42, x + 42, CY + 300 + bob + 42], fill=(70, 85, 115, 255)); d.rounded_rectangle([x - 58, CY + 350 + bob, x + 58, CY + 520], 40, fill=(70, 85, 115, 255))
        elif k == "pulse":  # heartbeat rings
            for i in range(4):
                ph = (t * 0.55 + i / 4) % 1; r = 90 + ph * 520; d.ellipse([cx - r, CY - r, cx + r, CY + r], outline=al(a1, 220 * (1 - ph)), width=9)
            hb = 1 + 0.12 * max(0, math.sin(t * 7)) ** 3
            d.polygon([(cx, CY + 90 * hb), (cx - 120 * hb, CY - 25 * hb), (cx - 70 * hb, CY - 95 * hb), (cx, CY - 45 * hb), (cx + 70 * hb, CY - 95 * hb), (cx + 120 * hb, CY - 25 * hb)], fill=al(a1, 255))
        elif k == "dawn":   # world becomes colourful again
            r = 150 + 330 * ease_out(p)
            for i in range(16):
                a = i * math.pi / 8 + t * 0.2; L = 300 + 700 * ease_out(p)
                d.polygon([(cx, CY + 160), (cx + L * math.cos(a - 0.06), CY + 160 + L * math.sin(a - 0.06)), (cx + L * math.cos(a + 0.06), CY + 160 + L * math.sin(a + 0.06))], fill=al(a1, 60))
            d.ellipse([cx - r / 2, CY + 160 - r / 2 - 120 * ease_out(p), cx + r / 2, CY + 160 + r / 2 - 120 * ease_out(p)], fill=al(a1, 235))
            for i, c in enumerate([(255, 120, 90), (255, 201, 60), (79, 209, 197), (160, 120, 255), (255, 150, 200)]):
                x = 140 + i * 200; hh = 120 + 200 * ease_out(p) * (0.7 + 0.3 * math.sin(t * 2 + i)); d.rounded_rectangle([x - 55, CY + 420 - hh, x + 55, CY + 420], 30, fill=al(c, 230))

    # ---------- text ----------
    def paste(s, img, x, y, a=255, scale=1.0):
        if scale != 1: img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))))
        if a < 255: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: v * a // 255))
        s.cv.alpha_composite(img, (int(x - img.width / 2), int(y - img.height / 2)))

    def headline(s, sc, lt):
        lines = sc["headline"].split("\n"); k = back(lt / 0.35); a = int(255 * min(1, lt / 0.2)); y = s.sz["top"] + 190
        for i, _ in enumerate(lines):
            im = s.t[("h", sc["id"], i)]; ly = y + im.height / 2 + i * (im.height * 0.86)
            s.paste(im, W / 2, ly, a, max(k - 0.0 * i, 0.01) if lt < 0.45 else 1.0)
        if sc.get("footer"):
            im = s.t[("f", sc["id"])]; s.paste(im, W / 2, H - s.sz["bottom"] + 120, int(255 * min(1, max(0, lt - 0.8) / 0.4)))

    def captions(s, sc, lt):
        words = sc["words"]; n = s.st["captions"]["words_per_line"]; gold = sc.get("gold", []); G, Wt = s.st["palette"]["caption_hl"], s.st["palette"]["text"]
        idx = max([i for i, w in enumerate(words) if w["s"] <= lt] or [0]); g = idx // n; grp = words[g * n:(g + 1) * n]
        if not grp: return
        def wi(w): return s.t[("w", w["w"], G if norm(w["w"]) in gold else Wt)]
        sp = s.st["font"]["caption_size"] * 0.28; maxw = W - 2 * s.sz["side"]
        tot = sum(wi(w).width for w in grp) + sp * (len(grp) - 1); lines = [grp]
        if tot > maxw: h = (len(grp) + 1) // 2; lines = [grp[:h], grp[h:]]
        lh = max(wi(w).height for w in grp) * 0.85; y0 = H - s.sz["bottom"] - lh * len(lines) - 40
        for li, l in enumerate(lines):
            lw = sum(wi(w).width for w in l) + sp * (len(l) - 1); x = (W - lw) / 2
            for w in l:
                im = wi(w); on = w["s"] <= lt; cur = on and (w["e"] + 0.05 >= lt or w is words[idx])
                s.paste(im, x + im.width / 2, y0 + li * lh + im.height / 2, 255 if on else 70, 1.08 if w is words[idx] else 1.0)
                x += im.width + sp

    def frame(s, sc, lt, gt):
        bg = s.bgs[sc["theme"]].copy()
        if sc["visual"] == "canvas":  # warm -> cool drain across the hook
            bg = Image.blend(s.bgs["warm"], s.bgs["cool"], ease_out(lt / sc["duration"]))
        s.cv = bg
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.visual(ImageDraw.Draw(ov), sc, gt, lt); s.cv.alpha_composite(ov)
        vig = s.vig; s.cv.alpha_composite(vig)
        s.headline(sc, lt); s.captions(sc, lt)
        return s.cv.convert("RGB")

def main(dr):
    dr = pathlib.Path(dr); st = json.loads((SK / "references/style.json").read_text(encoding="utf-8"))
    scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8")); r = R(st, scenes); fps = st["canvas"]["fps"]
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(v)
    for i in range(10): vd.rectangle([i * 6, i * 6, W - i * 6, H - i * 6], outline=(0, 0, 0, 14))
    r.vig = v
    audio = dr / "audio" / ("mix.wav" if (dr / "audio/mix.wav").exists() else "voice.wav"); tr = st["motion"]["transition_sec"]
    out = dr / "reel.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-i", str(audio), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE)
    g = 0.0
    for sc in scenes:
        for f in range(round(sc["duration"] * fps)):
            lt = f / fps; img = r.frame(sc, lt, g + lt)
            if lt < tr and sc["id"] > 0 and st["motion"]["transition"] == "slide":
                off = int((1 - ease_out(lt / tr)) * W); c = Image.new("RGB", (W, H)); c.paste(img, (off, 0)); img = c
            ff.stdin.write(img.tobytes())
        g += sc["duration"]; print("rendered scene", sc["id"], flush=True)
    ff.stdin.close(); ff.wait(); print("->", out)

if __name__ == "__main__":
    main(sys.argv[1])
