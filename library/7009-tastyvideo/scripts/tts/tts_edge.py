"""Online neural voices (Microsoft edge-tts): python tts/tts_edge.py lines.json out_dir [--voice en-US-AndrewNeural] [--rate +0%] [--pitch +0Hz]
lines.json = [{"id":..., "text":..., "voice"?, "rate"?, "pitch"?, "say"?}, ...]   ("say" = what is spoken when it differs from the subtitle text)
Same outputs as tts.py: out_dir/<id>.wav (24 kHz mono, leading/trailing silence trimmed) and out_dir/dur.json.
Needs a network connection. Good for Chinese, Japanese and many other languages (python -m edge_tts --list-voices).
Results are cached in out_dir/.cache/ by text + voice + rate + pitch. Exit 2 when the service is unreachable.
"""
import argparse, asyncio, hashlib, json, os, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument('lines'); ap.add_argument('out')
ap.add_argument('--voice', default='en-US-AndrewNeural'); ap.add_argument('--rate', default='+0%'); ap.add_argument('--pitch', default='+0Hz')
a = ap.parse_args()
try: import edge_tts
except ImportError: sys.exit('tts_edge.py: edge-tts is missing: install the voice tier: sh scripts/setup.sh voice')
import numpy as np, soundfile as sf
lines = json.load(open(a.lines, encoding='utf-8'))
os.makedirs(os.path.join(a.out, '.cache'), exist_ok=True)

async def one(L):
    v, r, p = L.get('voice', a.voice), L.get('rate', a.rate), L.get('pitch', a.pitch); text = L.get('say', L['text'])
    key = hashlib.sha1(json.dumps([text, v, r, p]).encode()).hexdigest()[:16]
    mp3 = os.path.join(a.out, '.cache', key + '.mp3')
    if not os.path.exists(mp3):
        await edge_tts.Communicate(text, v, rate=r, pitch=p).save(mp3 + '.part'); os.replace(mp3 + '.part', mp3)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); sr = 24000
    nz = np.where(np.abs(x) > (np.abs(x).max() if len(x) else 0) * .02)[0]
    if len(nz): x = x[max(0, nz[0] - int(.03 * sr)): nz[-1] + int(.08 * sr)]
    sf.write(os.path.join(a.out, L['id'] + '.wav'), x, sr)
    return L['id'], round(len(x) / sr, 3)

async def main():
    dur = {}
    for L in lines:
        try: k, d = await one(L)
        except Exception as e:
            if 'Cannot connect' in str(e) or 'ClientConnector' in type(e).__name__: sys.exit(2)
            raise
        dur[k] = d; print(k, d, L['text'])
    json.dump(dur, open(os.path.join(a.out, 'dur.json'), 'w', encoding='utf-8'), indent=1)
asyncio.run(main())
