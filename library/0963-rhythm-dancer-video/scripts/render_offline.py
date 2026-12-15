"""Sandbox-safe offline 1080p stage renderer (Pillow + OpenCV + NumPy + FFmpeg, zero Chromium/network).

Use when macOS Seatbelt / container sandboxes block headless Chromium Mach ports
(bootstrap_check_in Permission denied 1100) or 127.0.0.1 loopback sockets.
Reads STAGE_DIR/stage.json (+ optional tempo.json, cues.json, music.wav) and renders
the full Euclidean dial + 16-step beat track + lights + chroma-key dancer + floor reflection.

usage: render_offline.py STAGE_DIR OUT.mp4 [--secs N] [--fps 30] [--size 1920x1080]
"""
import argparse, json, math, os, subprocess, sys, tempfile, time, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("stage")
ap.add_argument("out")
ap.add_argument("--secs", type=float, default=None)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--size", default="1920x1080")
a = ap.parse_args()

W, H = [int(x) for x in a.size.lower().split("x")]
SX, SY = W / 1920.0, H / 1080.0
FPS = a.fps
STAGE = a.stage

cfg = json.load(open(os.path.join(STAGE, "stage.json"), encoding="utf-8"))
tempo_p = os.path.join(STAGE, "tempo.json")
cues_p = os.path.join(STAGE, "cues.json")
tempo = json.load(open(tempo_p)) if os.path.isfile(tempo_p) else {}
cues = json.load(open(cues_p)) if os.path.isfile(cues_p) else {}

BPM = float(cfg.get("bpm") or tempo.get("bpm") or cues.get("bpm") or 120.0)
PH = float(cfg.get("phase") if "phase" in cfg else tempo.get("phase", 0.0))
BEAT = 60.0 / BPM
SPB = BEAT / 4.0
BAR = BEAT * 4.0

SECTIONS = cfg.get("sections") or [
    {"name": "INTRO", "kick": [3, 8, 0], "snare": None, "hat": [4, 16, 2], "cap": "E(3,8) TRESILLO"},
    {"name": "GROOVE", "kick": [5, 8, 0], "snare": [2, 8, 2], "hat": [8, 16, 1], "cap": "E(5,8) CINQUILLO"},
]
bars_per_sec = int(cfg.get("barsPerSection") or 4)
default_len = float(cfg.get("duration") or cues.get("length") or (BAR * bars_per_sec * len(SECTIONS)))
DUR = float(a.secs or default_len)


def euclid(k, n, r=0):
    return [(((i + r) % n) * k) % n < k for i in range(n)]


def to16(p):
    if not p:
        return [False] * 16
    e = euclid(*p)
    s = max(1, 16 // len(e))
    return [i % s == 0 and e[i // s] for i in range(16)]


for sec in SECTIONS:
    sec["E"] = euclid(*sec["kick"])
    sec["K"] = to16(sec["kick"])
    sec["S"] = to16(sec.get("snare"))
    sec["H"] = to16(sec.get("hat"))

wav_path = os.path.join(STAGE, cfg.get("music") or "music.wav")
tmp_wav = None
if not os.path.isfile(wav_path):
    # Synthesize minimal stereo Euclidean drum track if compose_song.py wasn't run
    sr = 48000
    ns = int((DUR + 0.5) * sr)
    buf = np.zeros(ns, dtype=np.float64)
    rng = np.random.default_rng(7)
    nb = int((DUR - PH) / BAR) + 2
    for b in range(nb):
        t0 = PH + b * BAR
        si = min(len(SECTIONS) - 1, int((max(0.0, t0) / DUR) * len(SECTIONS)))
        sec = SECTIONS[si]
        for s in range(16):
            te = t0 + s * SPB
            if te < 0 or te >= DUR:
                continue
            o = int(te * sr)
            if sec["K"][s]:
                n = int(0.32 * sr); tt = np.arange(n) / sr
                k_w = np.sin(2 * np.pi * np.cumsum(48 + 95 * np.exp(-tt / 0.03)) / sr) * np.exp(-tt / 0.14) * 0.65
                e = min(ns, o + n); buf[o:e] += k_w[:e - o]
            if sec["S"][s]:
                n = int(0.20 * sr); tt = np.arange(n) / sr
                s_w = (rng.standard_normal(n) * 0.35 + np.sin(2 * np.pi * 190 * tt) * 0.3) * np.exp(-tt / 0.08)
                e = min(ns, o + n); buf[o:e] += s_w[:e - o]
            if sec["H"][s]:
                n = int(0.05 * sr); tt = np.arange(n) / sr
                h_w = rng.standard_normal(n) * 0.10 * np.exp(-tt / 0.015)
                e = min(ns, o + n); buf[o:e] += h_w[:e - o]
    buf = np.tanh(buf[:int(DUR * sr)] * 1.1) * 0.85
    st = np.stack([buf, buf], axis=1)
    tmp_wav = os.path.join(tempfile.mkdtemp(), "euclid.wav")
    with wave.open(tmp_wav, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())
    wav_path = tmp_wav

vis_events = []
nbars_vis = int((DUR - PH) / BAR) + 2
for b in range(nbars_vis):
    t0 = PH + b * BAR
    if t0 >= DUR:
        break
    si = min(len(SECTIONS) - 1, int((max(0.0, t0) / DUR) * len(SECTIONS)))
    sec = SECTIONS[si]
    for s in range(16):
        te = t0 + s * SPB
        if te < 0 or te >= DUR:
            continue
        if sec["K"][s]: vis_events.append({"t": te, "type": "kick", "s": s, "si": si})
        if sec["S"][s]: vis_events.append({"t": te, "type": "snare", "s": s, "si": si})
        if sec["H"][s]: vis_events.append({"t": te, "type": "hat", "s": s, "si": si})
for h in cues.get("hits", []):
    if h.get("type") == "crash":
        vis_events.append({"t": float(h["t"]), "type": "crash", "s": 0, "si": 0})
vis_events.sort(key=lambda e: e["t"])


def pulse_at(kind, t, tau):
    best = -1.0
    for ev in vis_events:
        if ev["t"] > t: break
        if ev["type"] == kind: best = ev["t"]
    return 0.0 if best < 0 else math.exp(-(t - best) / tau)


def active_step_at(kind, t, si):
    best_s, best_dt = -1, 999.0
    for ev in vis_events:
        if ev["t"] > t: break
        if ev["type"] == kind and ev["si"] == si and 0.0 <= (t - ev["t"]) <= 0.13:
            if (t - ev["t"]) < best_dt:
                best_dt = t - ev["t"]; best_s = ev["s"]
    return best_s


DW, DH = int(432 * SX), int(768 * SY)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def key_dancer(bgr):
    bgr_s = cv2.resize(bgr, (DW, DH), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(bgr_s, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = np.maximum(r, b)
    a = 1.0 - smoothstep(0.09, 0.29, g - m)
    g_clean = np.where(g > m, g * 0.06 + m * 0.94, g)
    edge = a * (1.0 - a) * 3.2
    rgba = np.stack([
        np.clip(r + edge * 0.30, 0.0, 1.0),
        np.clip(g_clean + edge * 0.18, 0.0, 1.0),
        np.clip(b + edge * 0.34, 0.0, 1.0),
        a,
    ], axis=-1)
    return (rgba * 255.0).astype(np.uint8)


def font(sz):
    return ImageFont.load_default(size=max(9, int(round(sz * SY))))


F_BRAND, F_SUB, F_FORM = font(26), font(13), font(28)
F_SEC_LBL, F_SEC, F_BPM, F_BPM_S = font(12), font(22), font(32), font(11)
F_TRK_H, F_ROW, F_CLK, F_TL, F_CAP = font(13), font(12), font(12), font(10), font(20)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t_v = np.clip(yy / (H * 0.72), 0.0, 1.0)
bg_base = np.zeros((H, W, 3), dtype=np.float32)
bg_base[..., 0] = 17 * (1 - t_v) + 5 * t_v
bg_base[..., 1] = 24 * (1 - t_v) + 7 * t_v
bg_base[..., 2] = 52 * (1 - t_v) + 16 * t_v
cx_d = 1310.0 * SX
rad_d = np.sqrt(((xx - cx_d) / (760 * SX)) ** 2 + ((yy - 380 * SY) / (520 * SY)) ** 2)
amb = np.clip(1.0 - rad_d, 0.0, 1.0) ** 1.8
bg_base[..., 0] += amb * 38; bg_base[..., 1] += amb * 24; bg_base[..., 2] += amb * 54
floor_y = int(825 * SY)
fl_mask = (yy >= floor_y).astype(np.float32)
fl_fade = np.clip((yy - floor_y) / (140.0 * SY), 0.0, 1.0)
floor_rgb = np.stack([24 * (1 - fl_fade) + 5 * fl_fade,
                      26 * (1 - fl_fade) + 6 * fl_fade,
                      48 * (1 - fl_fade) + 12 * fl_fade], axis=-1)
bg_base = bg_base * (1 - fl_mask[..., None]) + floor_rgb * fl_mask[..., None]
vig = np.sqrt(((xx - W * 0.54) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.62)) ** 2)
vig_f = np.clip(1.0 - 0.48 * np.clip(vig - 0.55, 0.0, 1.2), 0.35, 1.0)
dx_sp = (xx - cx_d) / np.maximum(60.0 * SX, (yy + 80.0 * SY) * 0.36)
spot_cone = np.exp(-(dx_sp ** 2) * 2.2) * np.clip(1.0 - yy / (960.0 * SY), 0.0, 1.0)
spot_pool = np.exp(-(((xx - cx_d) / (270.0 * SX)) ** 2 + ((yy - 878.0 * SY) / (42.0 * SY)) ** 2) * 1.8)

p_rng = np.random.default_rng(42)
particles = [[float(p_rng.uniform(40, W - 40)), float(p_rng.uniform(0, H)),
              float(p_rng.uniform(0.35, 1.15)), float(p_rng.uniform(1.2, 3.0)), float(p_rng.uniform(0.3, 0.95))]
             for _ in range(90)]

vid_p = os.path.join(STAGE, cfg.get("video") or "dancer.mp4")
pos_p = os.path.join(STAGE, cfg.get("poster") or "poster.png")
cap_v = cv2.VideoCapture(vid_p) if os.path.isfile(vid_p) else None
v_fps = (cap_v.get(cv2.CAP_PROP_FPS) or 30.0) if cap_v else 30.0
v_total = int(cap_v.get(cv2.CAP_PROP_FRAME_COUNT)) if cap_v else 0
poster_bgr = cv2.imread(pos_p) if os.path.isfile(pos_p) else np.zeros((1280, 720, 3), dtype=np.uint8)
last_bgr = poster_bgr

title_pair = cfg.get("title") or ["RHYTHM", "STAGE"]
sub_txt = cfg.get("subtitle") or "EUCLID / STAGE"

ff_out = subprocess.Popen([
    "ffmpeg", "-v", "error", "-y",
    "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", wav_path, "-t", str(DUR),
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-af", "volume=-2.5dB,alimiter=limit=0.78:level=false",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out,
], stdin=subprocess.PIPE)

N_FRAMES = int(round(DUR * FPS))
t_start = time.time()
cur_v_idx = -1

for fi in range(N_FRAMES):
    t = fi / FPS
    if cap_v and v_total > 0:
        want = min(v_total - 1, int(round((t % DUR) * v_fps)))
        while cur_v_idx < want:
            ok, bgr = cap_v.read()
            if not ok:
                cap_v.set(cv2.CAP_PROP_POS_FRAMES, 0)
                cur_v_idx = -1
                ok, bgr = cap_v.read()
                if not ok: break
            last_bgr = bgr
            cur_v_idx += 1
    d_rgba = key_dancer(last_bgr)

    si = min(len(SECTIONS) - 1, int((t / DUR) * len(SECTIONS)))
    sec = SECTIONS[si]
    k_p, s_p, c_p = pulse_at("kick", t, 0.12), pulse_at("snare", t, 0.14), pulse_at("crash", t, 0.45)

    frame_f = bg_base.copy()
    sp_gain = 0.65 + 0.35 * s_p + 0.35 * c_p
    frame_f[..., 0] += (spot_cone * 34 + spot_pool * 62) * sp_gain
    frame_f[..., 1] += (spot_cone * 28 + spot_pool * 44) * sp_gain
    frame_f[..., 2] += (spot_cone * 46 + spot_pool * 68) * sp_gain

    img = Image.fromarray(np.clip(frame_f * vig_f[..., None], 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    od.line([(int(760 * SX), floor_y), (int(1860 * SX), floor_y)], fill=(255, 212, 121, int(155 + 80 * k_p)), width=2)
    for px in (int(860 * SX), int(1740 * SX)):
        od.rounded_rectangle([px - 4, int(260 * SY), px + 4, int(680 * SY)], radius=4, fill=(255, 224, 240, int(95 + 135 * s_p)))

    rcx, rcy = int(cx_d), int(480 * SY)
    r_orb = int((340 + 16 * k_p) * SY)
    rot = (t * 22.0) % 360.0
    od.arc([rcx - r_orb, rcy - r_orb, rcx + r_orb, rcy + r_orb], start=rot - 148, end=rot - 28, fill=(255, 212, 121, int(130 + 115 * k_p)), width=4)
    od.arc([rcx - r_orb, rcy - r_orb, rcx + r_orb, rcy + r_orb], start=rot + 32, end=rot + 152, fill=(255, 158, 199, int(130 + 115 * s_p)), width=4)

    for p in particles:
        p[1] -= p[2] * (1.2 + 5.0 * s_p + 4.0 * c_p)
        if p[1] < -6: p[1] = H + 5
        pa = int(min(255, p[4] * 130 + s_p * 110))
        od.ellipse([p[0] - p[3], p[1] - p[3], p[0] + p[3], p[1] + p[3]], fill=(255, 228, 244, pa))

    img = Image.alpha_composite(img, ov)

    sc_d = 1.0 + 0.012 * k_p
    dw_s, dh_s = int(DW * sc_d), int(DH * sc_d)
    d_cur = cv2.resize(d_rgba, (dw_s, dh_s), interpolation=cv2.INTER_LINEAR)
    dx_cam = int(math.sin(t * 0.65) * 6 * SX)
    d_x = int(cx_d) + dx_cam - dw_s // 2
    foot_y = int(884 * SY)
    d_y = foot_y - int(dh_s * 0.945)

    refl = d_cur[::-1].copy()
    refl_h = min(H - foot_y - 2, int(dh_s * 0.34))
    if refl_h > 8:
        r_start = int(dh_s * 0.055)
        rc = refl[r_start:r_start + refl_h].copy()
        rc[..., 3] = (rc[..., 3].astype(np.float32) * np.linspace(0.24, 0.0, rc.shape[0], dtype=np.float32)[:, None]).astype(np.uint8)
        img.alpha_composite(Image.fromarray(rc, "RGBA"), (d_x, foot_y + 2))

    img.alpha_composite(Image.fromarray(d_cur, "RGBA"), (d_x, d_y))

    hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hud)
    t1_s = str(title_pair[0])
    t2_s = str(title_pair[1]) if len(title_pair) > 1 else ""
    x_b = int(88 * SX)
    hd.text((x_b, int(56 * SY)), t1_s, font=F_BRAND, fill=(240, 244, 255, 245))
    hd.text((x_b + int(hd.textlength(t1_s + "  ", font=F_BRAND)), int(56 * SY)), t2_s, font=F_BRAND, fill=(255, 158, 199, 255))
    hd.text((x_b, int(92 * SY)), f"{sub_txt} · {BPM:.1f} BPM", font=F_SUB, fill=(210, 220, 245, 140))

    hd.text((int(1832 * SX), int(56 * SY)), "SECTION", font=F_SEC_LBL, fill=(210, 220, 245, 130), anchor="ra")
    hd.text((int(1832 * SX), int(74 * SY)), sec["name"], font=F_SEC, fill=(255, 240, 248, 250), anchor="ra")

    k_val, n_val, _ = sec["kick"]
    active_k = active_step_at("kick", t, si)
    s_div = max(1, 16 // n_val)
    active_e = (active_k // s_div) if (active_k >= 0 and active_k % s_div == 0) else -1
    f_font = font(22) if n_val > 8 else F_FORM
    fx_c, fy_c = x_b, int(132 * SY)
    pfx = f"E({k_val},{n_val}) = [ "
    hd.text((fx_c, fy_c), pfx, font=f_font, fill=(242, 245, 255, 240))
    fx_c += int(hd.textlength(pfx, font=f_font))
    for ie, he in enumerate(sec["E"]):
        tok = "x " if he else ". "
        col = (255, 240, 248, 255) if (he and ie == active_e) else ((255, 120, 170, 235) if he else (200, 215, 245, 110))
        hd.text((fx_c, fy_c), tok, font=f_font, fill=col)
        fx_c += int(hd.textlength(tok, font=f_font))
    hd.text((fx_c, fy_c), "]", font=f_font, fill=(242, 245, 255, 240))

    DCX, DCY = int(365 * SX), int(438 * SY)
    R_MAIN, R_OUT = int(182 * SY), int(210 * SY)
    bar_phase = (max(0.0, t - PH) % BAR) / BAR if t >= PH else 0.0
    hd.ellipse([DCX - R_OUT, DCY - R_OUT, DCX + R_OUT, DCY + R_OUT], outline=(210, 222, 255, 36), width=2)
    if bar_phase > 0.002:
        hd.arc([DCX - R_OUT, DCY - R_OUT, DCX + R_OUT, DCY + R_OUT], start=-90, end=-90 + bar_phase * 360.0, fill=(255, 158, 199, 235), width=4)
    hd.ellipse([DCX - R_MAIN, DCY - R_MAIN, DCX + R_MAIN, DCY + R_MAIN], fill=(10, 13, 26, 195), outline=(235, 240, 255, 195), width=2)

    poly_pts = []
    for i_n in range(n_val):
        ang = i_n / n_val * math.pi * 2.0
        vx, vy = DCX + math.sin(ang) * (R_MAIN - 30 * SY), DCY - math.cos(ang) * (R_MAIN - 30 * SY)
        hd.ellipse([vx - 3, vy - 3, vx + 3, vy + 3], fill=(220, 230, 255, 95))
        if sec["E"][i_n]: poly_pts.append((vx, vy, i_n))
    if len(poly_pts) >= 3:
        pts_xy = [(p[0], p[1]) for p in poly_pts]
        hd.polygon(pts_xy, fill=(255, 120, 175, 24), outline=(255, 130, 185, 205))
    for vx, vy, i_n in poly_pts:
        hit = (i_n == active_e)
        rd = int((10 if hit else 5) * SY)
        hd.ellipse([vx - rd, vy - rd, vx + rd, vy + rd], fill=(255, 245, 250, 255) if hit else (255, 110, 165, 245))

    h_ang = bar_phase * math.pi * 2.0
    hd.line([(DCX, DCY), (DCX + math.sin(h_ang) * (R_MAIN - 22 * SY), DCY - math.cos(h_ang) * (R_MAIN - 22 * SY))], fill=(255, 255, 255, 245), width=3)
    hd.text((DCX, DCY + int(64 * SY)), str(round(BPM)), font=F_BPM, fill=(255, 255, 255, 245), anchor="mm")
    hd.text((DCX, DCY + int(88 * SY)), "BPM", font=F_BPM_S, fill=(210, 222, 255, 140), anchor="mm")

    tx0, ty0 = x_b, int(694 * SY)
    hd.text((tx0, ty0), "BEAT TRACK", font=F_TRK_H, fill=(240, 244, 255, 235))
    gx0, cw, cg = tx0 + int(78 * SX), int(31 * SX), int(5 * SX)
    for ri, (lbl, pat, fs_i, ch_col) in enumerate([
        ("KICK", sec["K"], active_k, (255, 212, 121)),
        ("SNARE", sec["S"], active_step_at("snare", t, si), (255, 110, 165)),
        ("HAT", sec["H"], active_step_at("hat", t, si), (255, 185, 220)),
    ]):
        ry = ty0 + int((38 + ri * 38) * SY)
        hd.text((tx0 + 8, ry + 6), lbl, font=F_ROW, fill=(235, 240, 255, 225))
        for ci in range(16):
            cx = gx0 + ci * (cw + cg)
            if ci == fs_i:
                hd.rounded_rectangle([cx - 1, ry - 2, cx + cw + 1, ry + int(28 * SY)], radius=3, fill=(255, 250, 255, 255))
            elif pat[ci]:
                hd.rounded_rectangle([cx, ry + 2, cx + cw, ry + int(24 * SY)], radius=3, fill=(*ch_col, 125))
            else:
                hd.rounded_rectangle([cx, ry + 2, cx + cw, ry + int(24 * SY)], radius=3, fill=(255, 255, 255, 16))

    tly = ty0 + int(168 * SY)
    tlw = gx0 + 16 * (cw + cg) - tx0
    px_h = tx0 + int(min(1.0, t / DUR) * tlw)
    hd.line([(tx0, tly), (tx0 + tlw, tly)], fill=(210, 222, 255, 45), width=1)
    hd.line([(tx0, tly), (px_h, tly)], fill=(255, 158, 199, 235), width=2)
    hd.text((tx0 + tlw, tly - int(18 * SY)), f"{int(t//60):02d}:{t%60:05.2f} / {int(DUR//60):02d}:{DUR%60:05.2f}", font=F_CLK, fill=(210, 222, 255, 145), anchor="ra")

    cap_s = str(sec.get("cap") or "")
    if all(ord(ch) < 256 for ch in cap_s):
        hd.text((W // 2, int(1018 * SY)), cap_s, font=F_CAP, fill=(246, 248, 255, 235), anchor="mm")

    ff_out.stdin.write(Image.alpha_composite(img, hud).convert("RGB").tobytes())

if cap_v: cap_v.release()
ff_out.stdin.close()
rc = ff_out.wait()
if tmp_wav and os.path.exists(tmp_wav): os.remove(tmp_wav)
if rc != 0: sys.exit(f"ffmpeg failed ({rc})")
print(f"done {a.out} ({N_FRAMES} frames in {time.time()-t_start:.1f}s)")
