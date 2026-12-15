"""Film director helper: the checks and choices a director repeats on every film.

  python -I director.py preflight                       # GPU, RAM, disk, ComfyUI, LTX files, ffmpeg: what is ready
  python -I director.py new <slug> [--title "..."] [--aspect 9:16] [--lane code|sprites|aivideo|footage|3d|hybrid] [--root films]
  python -I director.py music --mood funny,light --secs 45 [--bpm 95-130] [--ad | --ad-credit] [--seed N] [--top 5] [--exclude a,b] [--json] [--pack DIR]
  python -I director.py qc film.mp4 [--expect 45] [--sheet N]

Settings (all optional, environment variables):
  FILM_ROOT        where `new` creates projects (default ./films)
  FILM_MUSIC_PACK  your licensed music folder for `music` (scan.json + moods.json + README.md credit table, see SKILL.md)
  COMFY_URL        ComfyUI server for preflight (default http://127.0.0.1:8188)
  COMFY_DIR        ComfyUI folder, to check that the LTX-2.5 model files are in place
"""
import argparse, datetime, json, os, random, re, shutil, subprocess, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SKILL = Path(__file__).resolve().parent.parent
COMFY_URL = os.environ.get('COMFY_URL', 'http://127.0.0.1:8188').rstrip('/')
COMFY_DIR = Path(os.environ['COMFY_DIR']).expanduser() if os.environ.get('COMFY_DIR') else None
SHOT_SKILL = SKILL.parent / 'storyboard-to-ai-video-shot-director-ltx-2-5-image-to-video'


def run(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:  # missing tool or timeout: the caller reports it
        return f'ERR {e}'


def free_ram_gb():
    """(available GB, total GB) on Windows, Linux or macOS with psutil; None when it cannot be read."""
    try:
        import psutil
        m = psutil.virtual_memory()
        return m.available / 2 ** 30, m.total / 2 ** 30
    except Exception:
        pass
    if os.name == 'nt':
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong)] + [(f'x{i}', ctypes.c_ulonglong) for i in range(5)]
        m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.avail / 2 ** 30, m.tot / 2 ** 30
    try:
        info = dict(l.split(':', 1) for l in Path('/proc/meminfo').read_text().splitlines() if ':' in l)
        kb = lambda k: int(info[k].strip().split()[0])
        return kb('MemAvailable') / 2 ** 20, kb('MemTotal') / 2 ** 20
    except Exception:
        return None


# ---------------------------------------------------------------- preflight
def preflight(a):
    rows = []

    def row(name, ok, detail):
        rows.append((name, 'ok' if ok else ('--' if ok is None else 'NO'), detail))

    g = run(['nvidia-smi', '--query-gpu=name,memory.used,memory.total,utilization.gpu', '--format=csv,noheader,nounits'])
    if 'ERR' in g or ',' not in g:
        row('GPU', False, 'nvidia-smi not answering (LTX-2.5 shots need an NVIDIA GPU; the code lanes do not)')
    else:
        name, used, total, util = [x.strip() for x in g.strip().splitlines()[0].split(',')]
        free = int(total) - int(used)
        row('GPU', free > 11000, f'{name}: {free} MiB free of {total}, {util}% busy' + ('' if free > 11000 else '  <- something else is using it; wait before LTX'))
    r = free_ram_gb()
    if r:
        row('RAM', r[0] > 14, f'{r[0]:.0f} GB free of {r[1]:.0f}' + ('' if r[0] > 14 else '  <- close heavy apps before an LTX batch'))
    else:
        row('RAM', None, 'not read (pip install psutil)')
    root = Path(os.environ.get('FILM_ROOT', 'films')).resolve()
    probe = root if root.exists() else Path.cwd()
    fr = shutil.disk_usage(probe).free / 2 ** 30
    row('Disk', fr > 20, f'{fr:.0f} GB free where projects go ({probe.name or probe})')
    try:
        with urllib.request.urlopen(COMFY_URL + '/system_stats', timeout=3) as rr:
            v = json.loads(rr.read()).get('system', {}).get('comfyui_version', '?')
        q = json.loads(urllib.request.urlopen(COMFY_URL + '/queue', timeout=3).read())
        busy = len(q.get('queue_running', [])) + len(q.get('queue_pending', []))
        row('ComfyUI', True, f'running at {COMFY_URL} (v{v}), {busy} job(s) in its queue')
    except Exception:
        row('ComfyUI', None, f'not answering at {COMFY_URL} - needed only for LTX shots')
    if COMFY_DIR:
        models = COMFY_DIR / 'models'
        dm = models / 'diffusion_models'
        ltx = sorted(x.name for x in dm.glob('ltx-2.5-22b-*transformer*.safetensors')) if dm.exists() else []
        row('LTX-2.5 transformer', bool(ltx), ', '.join(ltx) or f'none in {dm} (download_ltx_models.sh)')
        lo = sorted(x.name for x in (models / 'loras').glob('ltx-2.5-22b-*lora*.safetensors')) if (models / 'loras').exists() else []
        row('LTX-2.5 LoRAs', True if lo else None, ', '.join(n.replace('ltx-2.5-22b-', '').replace('.safetensors', '') for n in lo) or 'none yet (cinemagraph and the 2x upscaler are the ones the example film used)')
        graphs = Path(os.environ.get('LTX_GRAPHS', COMFY_DIR / 'user' / 'default' / 'ltx25'))
        need = ['video_ltx2_5_i2v_api.json', 'v2v_iclora_api.json']
        have = [n for n in need if (graphs / n).exists()]
        row('LTX graphs', len(have) == len(need), f'{len(have)}/{len(need)} API exports in {graphs}' + ('' if len(have) == len(need) else ' (references/setup-ltx-comfyui.md in the shot skill)'))
    else:
        row('COMFY_DIR', None, 'not set: model files not checked (only needed for LTX shots)')
    row('shot skill', SHOT_SKILL.exists(), SHOT_SKILL.name if SHOT_SKILL.exists() else 'not found next to this skill (install the whole repo)')
    ff = run(['ffmpeg', '-hide_banner', '-encoders'])
    if 'ERR' in ff:
        row('ffmpeg', False, 'not on PATH')
    else:
        row('ffmpeg + NVENC', True if 'h264_nvenc' in ff else None, 'h264_nvenc available' if 'h264_nvenc' in ff else 'no NVENC: encodes fall back to libx264 (slower, fine)')
    try:
        import PIL  # noqa: F401
        row('Pillow', True, 'for QC sheets and panels')
    except Exception:
        row('Pillow', False, 'pip install pillow')
    w = max(len(r[0]) for r in rows)
    for n, s, d in rows:
        print(f'{s:>2}  {n:<{w}}  {d}')
    bad = [r[0] for r in rows if r[1] == 'NO']
    print('\n' + ('All clear.' if not bad else 'Needs attention: ' + ', '.join(bad)))


# ---------------------------------------------------------------- new project
def new(a):
    root = Path(a.root or os.environ.get('FILM_ROOT', 'films')) / a.slug
    if root.exists() and any(root.iterdir()):
        sys.exit(f'{root} already exists and is not empty')
    for d in ('audio/vo', 'audio/sfx', 'frames', 'shots', 'out', 'ref'):
        (root / d).mkdir(parents=True, exist_ok=True)
    t = (SKILL / 'templates' / 'DIRECTOR-PLAN.md').read_text(encoding='utf-8')
    for k, v in {'title': a.title or a.slug, 'project': a.slug, 'date': datetime.date.today().isoformat(), 'aspect': a.aspect, 'lane': a.lane}.items():
        t = t.replace('{' + k + '}', v)
    (root / 'DIRECTOR-PLAN.md').write_text(t, encoding='utf-8')
    shutil.copy2(SKILL / 'templates' / 'cues.csv', root / 'audio' / 'cues.csv')
    (root / 'CREDITS.txt').write_text('', encoding='utf-8')
    print(f'created {root}\n  DIRECTOR-PLAN.md  <- fill this before any pixel\n  audio/cues.csv    <- the SFX cue sheet\n  frames/ shots/ audio/ out/ ref/')


# ---------------------------------------------------------------- music
def pack(folder):
    if not folder:
        sys.exit('No music pack set. Pass --pack <folder> or set FILM_MUSIC_PACK. The folder needs scan.json '
                 '(duration, BPM, first beat, drops per track), moods.json (mood tags + ad licence per track, see '
                 'templates/music-moods.example.json) and a README.md table: | folder | track | source | licence | credit |')
    music = Path(folder).expanduser()
    scan = json.loads((music / 'scan.json').read_text(encoding='utf-8'))
    moods = json.loads((music / 'moods.json').read_text(encoding='utf-8'))
    credit = {}
    readme = music / 'README.md'
    if readme.exists():
        for line in readme.read_text(encoding='utf-8').splitlines():
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            if len(c) >= 5 and c[0] in scan:
                credit[c[0]] = {'track': c[1], 'source': c[2], 'licence': c[3], 'credit': c[4]}
    return scan, {k: v for k, v in moods.items() if not k.startswith('_')}, credit


def music(a):
    scan, moods, credit = pack(a.pack or os.environ.get('FILM_MUSIC_PACK'))
    want = [m.strip().lower() for m in a.mood.split(',') if m.strip()]
    lo, hi = (float(x) for x in a.bpm.split('-')) if a.bpm else (0, 999)
    skip = {x.strip() for x in (a.exclude or '').split(',') if x.strip()}
    cands, untagged = [], []
    for k, s in scan.items():
        m = moods.get(k)
        if m is None:
            untagged.append(k)
            continue
        if k in skip or (m.get('sting') and 'sting' not in want):
            continue
        if a.ad and m['ad'] != 'yes':
            continue
        if a.ad_credit and m['ad'] == 'no':
            continue
        hit = [w for w in want if w in m['moods']]
        if want and not hit:
            continue
        score = len(hit) / max(1, len(want)) * 8
        bpm = s.get('bpm') or 0
        # half and double time count as the same feel
        in_band = any(lo <= b <= hi for b in (bpm, bpm * 2, bpm / 2)) if a.bpm else True
        score += 2 if in_band else -1.5
        score += 1 if s.get('dur', 0) >= a.secs else -2  # shorter tracks need a loop
        score += {'yes': 0.6, 'credit': 0.3, 'no': 0}[m['ad']]
        cands.append((round(score, 2), k, hit, in_band))
    cands.sort(reverse=True)
    if not cands:
        sys.exit('No track in the pack fits. Loosen --mood / --bpm, or add tracks (and their licences) to the pack.')
    best = cands[0][0]
    shortlist = [c for c in cands if c[0] >= best - 1.5][:max(1, a.top)]
    seed = a.seed if a.seed is not None else random.randint(1, 9999)
    rng = random.Random(seed)
    pick = rng.choices(shortlist, weights=[max(0.2, c[0] - (best - 2)) for c in shortlist])[0]
    k = pick[1]
    s, cr = scan[k], credit.get(k, {})
    result = {'pick': k, 'seed': seed, 'wav': s.get('wav'), 'bpm': s.get('bpm'), 'first_beat': s.get('first_beat'), 'dur': s.get('dur'),
              'drops': [d[0] for d in s.get('drops', [])[:3]], 'moods': moods[k]['moods'], 'ad': moods[k]['ad'], **cr,
              'shortlist': [{'track': c[1], 'score': c[0], 'matched': c[2], 'bpm': scan[c[1]].get('bpm'), 'ad': moods[c[1]]['ad']} for c in shortlist]}
    if a.json:
        print(json.dumps(result, indent=1, ensure_ascii=False))
        return
    print(f'Best fits for mood={want or "any"} bpm={a.bpm or "any"} length>={a.secs:g}s' + (' (client-ad safe only)' if a.ad else ''))
    for c in shortlist:
        sc = scan[c[1]]
        print(f'  {"->" if c[1] == k else "  "} {c[1]:<28} score {c[0]:<5} bpm {sc.get("bpm", 0):<6} {sc.get("dur", 0):>5.0f}s  ad:{moods[c[1]]["ad"]:<6} matched {",".join(c[2]) or "-"}')
    print(f'\nPICK (seed {seed}): {k}  -  {cr.get("track", "")}')
    print(f'  file        {s.get("wav")}')
    print(f'  bpm {s.get("bpm")}   first beat {s.get("first_beat")} s   beat = {60 / s["bpm"]:.3f} s   bar = {240 / s["bpm"]:.3f} s' if s.get('bpm') else '  bpm unknown')
    print(f'  drops at    {", ".join(f"{d:.1f}s" for d in result["drops"])}   (land one on the turn)')
    print(f'  licence     {cr.get("licence", "?")}   credit: {cr.get("credit", "?")}   source: {cr.get("source", "?")}')
    if moods[k]['ad'] == 'no':
        print('  note        own organic pages only: not for client ads or boosted posts')
    if s.get('dur', 0) < a.secs:
        print(f'  note        track is {s["dur"]:.0f}s: loop on bar lines to reach {a.secs:g}s')
    print('  Mood tags are judgments, not listening: name this pick in the delivery note so it can be swapped. New seed = a different fit.')
    if untagged:
        print(f'  untagged tracks skipped (add them to moods.json): {", ".join(untagged)}')


# ---------------------------------------------------------------- qc
def qc(a):
    f = Path(a.file)
    if not f.exists():
        sys.exit(f'no such file {f}')
    pr = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(f)]) or '{}')
    v = next((s for s in pr.get('streams', []) if s['codec_type'] == 'video'), None)
    au = next((s for s in pr.get('streams', []) if s['codec_type'] == 'audio'), None)
    dur = float(pr.get('format', {}).get('duration', 0))
    issues, notes = [], []
    print(f'FILE  {f.name}   {f.stat().st_size / 2 ** 20:.1f} MB   {dur:.2f} s')
    if v:
        num, den = (int(x) for x in v.get('avg_frame_rate', '0/1').split('/'))
        fps = num / den if den else 0
        print(f'VIDEO {v["codec_name"]} {v["width"]}x{v["height"]} {fps:.2f} fps {v.get("pix_fmt")}')
        if v.get('pix_fmt') != 'yuv420p':
            issues.append(f'pixel format {v.get("pix_fmt")} (phones want yuv420p)')
        if v['codec_name'] != 'h264':
            notes.append(f'codec {v["codec_name"]} (Instagram is safest with h264)')
    else:
        issues.append('no video stream')
    if a.expect and abs(dur - a.expect) > 0.5:
        issues.append(f'duration {dur:.2f}s, expected {a.expect:g}s')
    if f.stat().st_size > 30 * 2 ** 20:
        notes.append('over 30 MB: make a phone copy before sending it to a phone')
    if au:
        vd = float(v.get('duration', dur)) if v else dur
        ad = float(au.get('duration', dur))
        print(f'AUDIO {au["codec_name"]} {au.get("sample_rate")} Hz {au.get("channels")} ch   {ad:.2f} s')
        if abs(ad - vd) > 0.25:
            issues.append(f'audio ({ad:.2f}s) and video ({vd:.2f}s) lengths differ')
        o = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-vn', '-af', 'ebur128=peak=true,silencedetect=noise=-45dB:d=0.7', '-f', 'null', '-'], 600)
        summ = o[o.rfind('Summary:'):] if 'Summary:' in o else ''
        mi = re.search(r'I:\s+(-?[\d.]+) LUFS', summ); mp = re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ); lra = re.search(r'LRA:\s+([\d.]+) LU', summ)
        if mi:
            lufs = float(mi.group(1))
            print(f'LOUD  {lufs:.1f} LUFS integrated   true peak {mp.group(1) if mp else "?"} dBTP   LRA {lra.group(1) if lra else "?"}')
            if not -15.5 <= lufs <= -12.5:
                issues.append(f'loudness {lufs:.1f} LUFS (target -14)')
            if mp and float(mp.group(1)) > -0.5:
                issues.append(f'true peak {mp.group(1)} dBTP (keep under -1)')
        sil = [(float(s), float(e)) for s, e in zip(re.findall(r'silence_start: (-?[\d.]+)', o), re.findall(r'silence_end: ([\d.]+)', o))]
        tail = re.findall(r'silence_start: (-?[\d.]+)', o)
        if len(tail) > len(sil):
            sil.append((float(tail[-1]), dur))
        if sil:
            print('QUIET ' + '  '.join(f'{s:.1f}-{e:.1f}s' for s, e in sil) + '   (below -45 dB for 0.7 s+: planned silences are fine, a dead tail is not)')
            if sil[-1][1] >= dur - 0.1 and sil[-1][1] - sil[-1][0] > 1.2:
                issues.append(f'the last {sil[-1][1] - sil[-1][0]:.1f}s is silent')
            if sum(e - s for s, e in sil) > dur * 0.25:
                issues.append('more than a quarter of the film is near-silent')
        else:
            print('QUIET none (no stretch below -45 dB for 0.7 s). The plan asks for two real silences: check they are meant to be near-silences.')
    else:
        issues.append('no audio stream')
    if v:
        o = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-an', '-vf', "blackdetect=d=0.2:pix_th=0.08,freezedetect=n=0.002:d=1.5,select='gt(scene,0.28)',showinfo", '-f', 'null', '-'], 900)
        black = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', o)
        fr_s, fr_e = re.findall(r'freeze_start: ([\d.]+)', o), re.findall(r'freeze_end: ([\d.]+)', o)
        cuts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', o)]
        shots = len(cuts) + 1
        print(f'SHOTS about {shots} hard changes ({shots / dur * 30:.1f} per 30 s)' + (f'; longest gap {max(b - c for c, b in zip([0] + cuts, cuts + [dur])):.1f}s' if cuts else ''))
        if dur > 12 and shots / dur * 30 < 6:
            notes.append('few hard cuts: fine if the camera and the animation never stop moving, a slideshow if they do')
        for s, e in black:
            (issues if float(s) > 0.05 else notes).append(f'black frames {float(s):.2f}-{float(e):.2f}s')
        for i, s in enumerate(fr_s):
            e = fr_e[i] if i < len(fr_e) else f'{dur:.2f}'
            issues.append(f'frozen picture {float(s):.2f}-{float(e):.2f}s (nothing moves: add drift, idle motion or cut it)')
        sheet = make_sheet(f, dur, v, a.sheet)
        if sheet:
            print(f'SHEET {sheet.name}   (red = Reels UI zones; keep faces and text out of them) - look at it')
    print()
    for n in notes:
        print(f'note:  {n}')
    for i in issues:
        print(f'FIX:   {i}')
    print('QC passed on what can be measured.' if not issues else f'{len(issues)} thing(s) to fix or explain.')
    print('Not measured: whether a joke lands, whether the music suits the mood, lip-sync feel. Name these for a human.')


def make_sheet(f, dur, v, n):
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return None
    import tempfile
    W, H = v['width'], v['height']
    tw = 270 if H >= W else 480
    th = round(tw * H / W)
    cols = 6 if H >= W else 4
    times = [dur * (i + 0.5) / n for i in range(n)]
    rows = (n + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw, rows * th), (16, 16, 16))
    with tempfile.TemporaryDirectory() as td:
        for i, t in enumerate(times):
            p = Path(td) / f'{i}.jpg'
            run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', str(f), '-frames:v', '1', '-vf', f'scale={tw}:{th}', str(p)])
            if not p.exists():
                continue
            im = Image.open(p).convert('RGB')
            d = ImageDraw.Draw(im, 'RGBA')
            if H > W:  # Reels: top bar, caption + buttons at the bottom, button column on the right
                d.rectangle([0, 0, tw, th * 0.12], outline=(255, 40, 40, 255), width=2)
                d.rectangle([0, th * 0.80, tw, th], outline=(255, 40, 40, 255), width=2)
                d.rectangle([tw * 0.86, th * 0.45, tw, th * 0.80], outline=(255, 40, 40, 255), width=2)
            d.rectangle([0, 0, 62, 18], fill=(0, 0, 0, 170))
            d.text((4, 3), f'{t:.1f}s', fill=(255, 255, 255, 255))
            sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    out = f.with_name(f.stem + '_qc.jpg')
    sheet.save(out, quality=88)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('preflight')
    p = sub.add_parser('new'); p.add_argument('slug'); p.add_argument('--title'); p.add_argument('--aspect', default='9:16')
    p.add_argument('--lane', default='aivideo', choices=['code', 'sprites', 'aivideo', 'footage', '3d', 'hybrid']); p.add_argument('--root')
    p = sub.add_parser('music'); p.add_argument('--mood', default=''); p.add_argument('--secs', type=float, default=30); p.add_argument('--bpm')
    p.add_argument('--ad', action='store_true', help='client ads / boosted: CC0 and public domain only'); p.add_argument('--ad-credit', action='store_true', help='also allow CC BY (credit line must be shown)')
    p.add_argument('--seed', type=int); p.add_argument('--top', type=int, default=5); p.add_argument('--exclude'); p.add_argument('--json', action='store_true')
    p.add_argument('--pack', help='music pack folder (default: FILM_MUSIC_PACK)')
    p = sub.add_parser('qc'); p.add_argument('file'); p.add_argument('--expect', type=float); p.add_argument('--sheet', type=int, default=12)
    a = ap.parse_args()
    {'preflight': preflight, 'new': new, 'music': music, 'qc': qc}[a.cmd](a)


if __name__ == '__main__':
    main()
