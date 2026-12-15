"""Sound checks on the finished film (decode the MP4, not the WAV).

    PY render/audio_qa.py film.mp4 events.json [--fps 24] [--types hit,pop] [--skip vo,music] [--csv out.csv]

events.json = {dur, ev: [{t, type, ...}]} from `node render/events.mjs <project>`.
Per event: sync offset of the sound vs the picture time (ms and frames) and hit-over-bed dB. Onset = half-way up the
10 ms RMS rise into the peak; level = that peak vs the median RMS of the 0.4 s before the event. Whole film:
loudness, true peak, DC, phone-band (200 Hz-6 kHz) share and sub-60 Hz share of the energy.
Rules (references/sound/sound-voice-music.md): sound lands 0-2 frames after the picture
(1 is ideal), hits 3-6 dB over the bed, most energy in the phone band, true peak <= -1 dBTP.
Overlapping sounds (no dip under half-rise before the peak) show nan timing. Levels are unweighted RMS: a guide.
Exit 0 all pass, 1 something flagged, 2 usage / unreadable file.
"""
import argparse, json, re, subprocess, sys
import numpy as np

SR = 48000


def decode(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode or not r.stdout:
        print(f"audio_qa: cannot decode audio from {path}: {r.stderr.decode(errors='ignore')[-300:]}"); sys.exit(2)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True, errors="ignore")
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
    return (float(i.group(1)) if i else None), (float(p.group(1)) if p and p.group(1) != "-inf" else None)


def db(x):
    return 10 * np.log10(np.maximum(x, 1e-12))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4"); ap.add_argument("events")
    ap.add_argument("--fps", type=float, default=None, help="default: events.json fps, else 24")
    ap.add_argument("--types", default="", help="only these event types count as hits (comma list)")
    ap.add_argument("--skip", default="vo,voice,line,music,sub,subtitle,rise,riser,swell,bed,amb", help="event types to ignore (voice, music, risers that lead a hit on purpose)")
    ap.add_argument("--csv", default="")
    a = ap.parse_args()
    try:
        evs = json.load(open(a.events, encoding="utf-8"))
    except Exception as e:
        print(f"audio_qa: cannot read {a.events}: {e}"); sys.exit(2)
    fps = a.fps or (evs.get("fps") if isinstance(evs, dict) else None) or 24
    evs = evs.get("ev", evs) if isinstance(evs, dict) else evs
    for e in evs:                                     # type may be called kind / snd in older projects
        e["type"] = str(e.get("type") or e.get("kind") or e.get("snd") or "?")
    want = {s for s in a.types.split(",") if s}
    skip = {s for s in a.skip.split(",") if s}
    evs = sorted((e for e in evs if "t" in e and (e.get("type") in want if want else e.get("type") not in skip)),
                 key=lambda e: e["t"])

    x = decode(a.mp4)
    mono = x.mean(axis=1)
    lufs, tp = loudness(a.mp4)
    dc = x.mean(axis=0)

    # spectrum shares (Welch-style average of 8192-point frames)
    n = 8192; hop = n // 2
    frames = [mono[i:i + n] * np.hanning(n) for i in range(0, len(mono) - n, hop)][::4] or [np.pad(mono, (0, n))[:n]]
    P = np.mean([np.abs(np.fft.rfft(f)) ** 2 for f in frames], axis=0)
    fr = np.fft.rfftfreq(n, 1 / SR)
    tot = P[fr >= 20].sum() + 1e-20
    phone = P[(fr >= 200) & (fr <= 6000)].sum() / tot
    sub60 = P[(fr >= 20) & (fr < 60)].sum() / tot

    # 10 ms RMS envelope on a 1 ms hop
    win, hp = int(0.010 * SR), int(0.001 * SR)
    c = np.concatenate([[0], np.cumsum(mono ** 2)])
    idx = np.arange(0, len(mono) - win, hp)
    env = db((c[idx + win] - c[idx]) / win)          # time of sample k = idx/SR + win/2
    et = idx / SR + win / (2 * SR)
    fd = 1000 / fps

    rows, flags = [], []
    for e in evs:
        t = float(e["t"])
        bed = env[(et >= t - 0.45) & (et < t - 0.05)]
        win_m = (et >= t - 0.05) & (et <= t + 0.15)
        if bed.size < 50 or not win_m.any():
            continue
        b = float(np.median(bed)); seg = env[win_m]; st = et[win_m]
        k = int(np.argmax(seg)); pk = float(seg[k])
        over = pk - b
        half = b + 0.5 * over
        below = np.nonzero(seg[:k + 1] < half)[0]      # walk back from the peak to the last point under half-rise
        on_ms, pk_ms = float("nan"), (st[k] - t) * 1000
        if below.size:
            on_ms = (st[min(below[-1] + 1, k)] - t) * 1000
        if over < 3:                                   # no clear rise over the bed: timing is not measurable
            on_ms = pk_ms = float("nan")
        rows.append((t, e.get("type", "?"), on_ms, pk_ms, over))
    if not rows:
        print("audio_qa: no usable events (check --types / --skip)")
    print(f"file: {a.mp4}")
    print(f"loudness {lufs} LUFS · true peak {tp} dBTP · DC L {dc[0]:+.5f} R {dc[1]:+.5f}")
    print(f"phone band 200 Hz-6 kHz: {phone * 100:.0f}% of energy · under 60 Hz: {sub60 * 100:.0f}%")
    if tp is not None and tp > -1.0: flags.append(f"true peak {tp} dBTP > -1 (limit the WAV to about -2.2 dBTP)")
    if max(abs(dc)) > 0.002: flags.append("DC offset > 0.002: subtract each channel's mean")
    if phone < 0.5: flags.append(f"only {phone * 100:.0f}% of energy in the phone band")
    if sub60 > 0.4: flags.append(f"{sub60 * 100:.0f}% of energy under 60 Hz")
    if rows:
        print(f"\n{'t (s)':>8} {'type':<12} {'onset ms':>9} {'(fr)':>6} {'peak ms':>8} {'(fr)':>6} {'over bed dB':>11}")
        for t, ty, o, p, ov in rows:
            mark = " <" if (ov < 3 or o < -fd * 0.5 or o > fd * 2.5) else ""
            print(f"{t:8.2f} {ty[:12]:<12} {o:9.0f} {o / fd:6.1f} {p:8.0f} {p / fd:6.1f} {ov:11.1f}{mark}")
        on = np.array([r[2] for r in rows]); ov = np.array([r[4] for r in rows]); on = on[~np.isnan(on)]
        on = on if on.size else np.array([np.nan])
        early = int((on < -fd * 0.5).sum()); late = int((on > fd * 2.5).sum()); buried = int((ov < 3).sum())
        print(f"\nhits: {len(rows)} ({int(np.isfinite(on).sum())} timed) · median onset {np.median(on):.0f} ms ({np.median(on) / fd:.1f} fr) · "
              f"median over bed {np.median(ov):.1f} dB · early {early} · late {late} · under 3 dB {buried} · "
              f"over 12 dB {int((ov > 12).sum())}")
        if early: flags.append(f"{early} hits start before their picture")
        if late: flags.append(f"{late} hits start more than 2 frames late")
        if buried > len(rows) / 4: flags.append(f"{buried} of {len(rows)} hits under 3 dB over the bed")
        if a.csv:
            with open(a.csv, "w") as f:
                f.write("t,type,onset_ms,peak_ms,over_bed_db\n")
                f.writelines(f"{t:.3f},{ty},{o:.1f},{p:.1f},{v:.2f}\n" for t, ty, o, p, v in rows)
    print("\nFLAGS:\n- " + "\n- ".join(flags) if flags else "\nall checks pass")
    sys.exit(1 if flags else 0)


if __name__ == "__main__":
    main()
