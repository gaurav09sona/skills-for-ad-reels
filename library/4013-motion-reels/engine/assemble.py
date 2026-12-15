"""Assemble a reel: silent block videos + optional voice takes + optional music bed -> one MP4 ready to post.
usage: assemble.py <blocks.json> <out.mp4> [--music bed.mp3] [--music-db -18] [--lufs -14] [--tp -1.5]
blocks.json: [{"video": "build/A.mp4", "wav": "takes/A.wav"}, {"video": "build/B.mp4"}, ...]   ("wav" optional per block)
- Each take starts at +0.5 s in its block (the engine's LEAD) and is padded to the block's picture length.
- Music (optional) is looped or trimmed to the reel, fades in 0.5 s and out 1.5 s, and sits --music-db below the voice.
  With no voice at all, the music alone is the soundtrack. Use only music you have the rights to.
- The final mix is normalised in two passes to --lufs (default -14, a common target for phone playback; Meta publishes no
  figure that we know of) with true peak at or below --tp. The script measures the result and prints it.
Output: H.264 (picture copied, not re-encoded), AAC 192k 48 kHz stereo, +faststart."""
import json, subprocess, sys, os, tempfile, shutil, atexit
from pathlib import Path
def opt(name, dflt):
    if name in sys.argv:
        i = sys.argv.index(name); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
    return dflt
MUSIC = opt('--music', None); MDB = float(opt('--music-db', '-18')); LUFS = float(opt('--lufs', '-14')); TP = float(opt('--tp', '-1.5'))
if len(sys.argv) < 3: sys.exit(__doc__)
bj, out = sys.argv[1], sys.argv[2]
base = os.path.dirname(os.path.abspath(bj))
B = json.load(open(bj, encoding='utf-8')); tmp = tempfile.mkdtemp(prefix='reel_assemble_')
atexit.register(shutil.rmtree, tmp, ignore_errors=True)   # temp audio and lists are removed on exit
def clist(paths):
    """ffmpeg concat list: forward slashes, single quotes escaped as '\\''."""
    return ''.join("file '" + Path(p).resolve().as_posix().replace("'", "'\\''") + "'\n" for p in paths)
P = lambda f: f if os.path.isabs(f) else os.path.join(base, f)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode().strip().strip(','))
def run(a): subprocess.run(a, check=True)
def measure(f, af=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', (af + ',' if af else '') + f'loudnorm=I={LUFS}:TP={TP}:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return json.loads(r[r.rfind('{'):r.rfind('}') + 1])
def norm2(src, dst, target):
    m = measure(src)
    af = (f"loudnorm=I={target}:TP={TP}:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', af, '-ac', '2', '-ar', '48000', dst])

# 1) picture: concat the block videos. A stream copy only joins cleanly when every block has the same encoder settings,
#    so compare them first and refuse a mismatch (re-render the odd block with render.py).
def vinfo(f):
    s = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,time_base', '-of', 'json', f]))['streams'][0]
    return tuple(sorted(s.items()))
ref = vinfo(P(B[0]['video']))
for b in B[1:]:
    v = vinfo(P(b['video']))
    if v != ref: sys.exit(f"ERR {b['video']} differs from {B[0]['video']}: {dict(v)} vs {dict(ref)} - re-render it with render.py")
vl = f"{tmp}/v.txt"; open(vl, 'w', encoding='utf-8').write(clist(P(b['video']) for b in B))
pic = f"{tmp}/pic.mp4"; run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', vl, '-c', 'copy', pic])
total = dur(pic)

# 2) voice: each take at +0.5 s, padded to its block; silence where a block has no take
has_voice = any(b.get('wav') for b in B); voice = None
if has_voice:
    parts = []
    for i, b in enumerate(B):
        d = dur(P(b['video'])); o = f"{tmp}/a{i:02d}.wav"
        if b.get('wav'): run(['ffmpeg', '-y', '-loglevel', 'error', '-i', P(b['wav']), '-af', f"aresample=48000,adelay=500|500,apad,atrim=0:{d:.6f}", '-ac', '2', o])
        else: run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=stereo', '-t', f'{d:.6f}', o])
        parts.append(o)
    lst = f"{tmp}/a.txt"; open(lst, 'w', encoding='utf-8').write(clist(parts))
    voice = f"{tmp}/voice.wav"; run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', voice])

# 3) music bed
bed = None
if MUSIC:
    bed = f"{tmp}/bed.wav"
    run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '-1', '-i', MUSIC, '-t', f'{total:.6f}',
         '-af', f"aresample=48000,afade=t=in:d=0.5,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5", '-ac', '2', bed])

# 4) mix and normalise
if voice and bed:
    vn, bn = f"{tmp}/vn.wav", f"{tmp}/bn.wav"; norm2(voice, vn, LUFS); norm2(bed, bn, LUFS + MDB)
    mix = f"{tmp}/mix.wav"; run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vn, '-i', bn, '-filter_complex', 'amix=inputs=2:normalize=0:duration=first', '-ac', '2', mix])
    src = mix
elif voice: src = voice
elif bed: src = bed
else: src = None
if src:
    final_a = f"{tmp}/final.wav"; norm2(src, final_a, LUFS)
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', pic, '-i', final_a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-t', f'{total:.6f}', '-movflags', '+faststart', out])
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    summ = r[r.rfind('Summary:'):]
    I = [l for l in summ.splitlines() if l.strip().startswith('I:')]; Pk = [l for l in summ.splitlines() if l.strip().startswith('Peak:')]
    print('loudness', I[0].strip() if I else '?', '| true peak', Pk[0].strip() if Pk else '?', '| target', LUFS, 'LUFS, TP', TP)
else:
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', pic, '-c', 'copy', '-movflags', '+faststart', out]); print('silent reel (no voice, no music)')
print('out', out, '%.2f s' % total)
