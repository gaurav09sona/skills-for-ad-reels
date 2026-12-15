"""dark-motivational starter: the shadow's voice. Every bubble marked `v` in film.js reaches events.json as an EV 'line' with
a 'voice' field; this script has Kokoro (offline) read each one, then gives it the character treatment from
scripts/tts/voice_fx.py (preset 'villain': deep and rough). `v: { say, asr, fx, voice, speed, overlap }` overrides what
is read, what Whisper should hear, the preset ('villain' | 'whisper' | 'giant' | 'psst'), the Kokoro voice, the speed,
and lets a line overlap the one before it (a climax pile-up).
Writes voice/lines.json, voice/raw/<id>.wav, voice/vill/<id>.wav and voice/cues.json (read by sound.py).
Run (after node render/events.mjs <project>):  PY voice.py [--no-tts]
Then check every line:  PY $TV/tts/asr_check.py voice/lines.json voice/vill --lang en --model small.en   (until exit 0)"""
import json, os, sys, subprocess
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
TV = os.environ.get('TV') or os.path.join(HERE, '..', '..', 'scripts')
sys.path.insert(0, TV)
from tts import voice_fx as VF

VOICE, PRESET, SPEED = 'am_onyx', 'villain', 1.08     # am_onyx: the deepest Kokoro English voice (median F0 88 Hz)
VO = os.path.join(HERE, 'voice'); RAW = os.path.join(VO, 'raw'); OUT = os.path.join(VO, 'vill')
for d in (RAW, OUT): os.makedirs(d, exist_ok=True)

E = json.load(open(os.path.join(HERE, 'events.json'), encoding='utf-8'))
lines, cues = [], []
for i, e in enumerate(x for x in E['ev'] if x['type'] == 'line' and 'voice' in x):
    v = e['voice']; vid = f'v{i:02d}'; say = v.get('say') or e['text'][0].upper() + e['text'][1:]; fx = v.get('fx', PRESET)
    cues.append({'id': vid, 'bubble': e['t'], 'end': e['t1'], 'text': e['text'], 'say': say, 'fx': fx, 'overlap': bool(v.get('overlap'))})
    if fx != 'psst':
        lines.append({'id': vid, 'text': say, 'voice': v.get('voice', VOICE), 'speed': v.get('speed', SPEED), 'asr': v.get('asr', say)})
json.dump(lines, open(os.path.join(VO, 'lines.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

if lines and '--no-tts' not in sys.argv:
    py = os.path.join(TV, '.venv', 'Scripts', 'python.exe')
    if not os.path.exists(py): py = os.path.join(TV, '.venv', 'bin', 'python')
    subprocess.run([py, os.path.join(TV, 'tts', 'tts.py'), os.path.join(VO, 'lines.json'), RAW], check=True)

for i, c in enumerate(cues):
    if c['fx'] == 'psst': w, d = VF.psst(seed=100 + i)
    else:
        x, sr = sf.read(os.path.join(RAW, c['id'] + '.wav'))
        w, d = VF.process(x, sr, seed=100 + i, **VF.PRESETS[c['fx']])     # seeded per line: stable when others change
    sf.write(os.path.join(OUT, c['id'] + '.wav'), w.astype('float32'), VF.SR); c['dur'] = round(d, 3)
json.dump(cues, open(os.path.join(VO, 'cues.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for c in cues: print(f"{c['id']} bubble {c['bubble']:7.2f}  voice {c['dur']:.2f}s  {c['say']}")
