#!/usr/bin/env python3
"""script.txt  ->  voice + timeline + director plan (story.json) for src/videos/auto.

usage:  python3 tools/make_video.py script.txt [--fake]      (run from the `code/` folder)
  --fake   no internet / no TTS: silent voice, word timings estimated (for tests)

script.txt = ONLY the narration (any language). Optional header lines at the top:
    voice: en-US-GuyNeural        (Hindi: hi-IN-MadhurNeural / hi-IN-SwaraNeural)
    rate: +0%                     (speech speed, e.g. +10%)
    sign: CAREER | DEVELOPMENT ROOM   (text on the office door)
    day: 18                       (number on the wall calendar)
    hero: worker | lady           (main character; default guessed from the script)
Optional inline tags in the narration:  [night] [day] switch the light from that word on.
If public/auto/voice.mp3 already exists and you pass --own-voice, your own recording is used (timings estimated)."""
import asyncio, difflib, json, math, os, random, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, 'src', 'videos', 'auto')
PUB = os.path.join(ROOT, 'public', 'auto')
os.makedirs(PUB, exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
FAKE, OWN = '--fake' in sys.argv, '--own-voice' in sys.argv
raw = open(args[0] if args else os.path.join(ROOT, 'script.txt'), encoding='utf-8').read()

# ---------------- header + narration ----------------
hdr, body = {}, []
for line in raw.splitlines():
    m = re.match(r'^\s*(voice|rate|sign|day|hero)\s*:\s*(.+)$', line, re.I)
    if m and not body: hdr[m.group(1).lower()] = m.group(2).strip()
    elif line.strip(): body.append(line.strip())
text = ' '.join(body)
assert text.strip(), 'script.txt is empty'
tokens, night_from = [], {}          # tag [night]/[day] applies from the next word
mood_now = None
for t in text.split():
    m = re.fullmatch(r'\[(night|day)\]', t, re.I)
    if m: mood_now = 1 if m.group(1).lower() == 'night' else 0; continue
    if mood_now is not None: night_from[len(tokens)] = mood_now; mood_now = None
    tokens.append(t)
clean = ' '.join(tokens)
deva = bool(re.search(r'[\u0900-\u097F]', clean))
voice = hdr.get('voice') or ('hi-IN-MadhurNeural' if deva else 'en-US-GuyNeural')
rate = hdr.get('rate', '+0%')

# ---------------- voice + word timings ----------------
def dur_of(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())
raw_mp3 = os.path.join(PUB, 'voice_raw.mp3'); out_mp3 = os.path.join(PUB, 'voice.mp3')
words = None
if FAKE:
    n = max(1, len(tokens)); d = n / 3.3 + 0.6
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', f'{d:.2f}', '-q:a', '9', out_mp3])
elif OWN and os.path.exists(out_mp3):
    pass
else:
    import edge_tts
    async def tts():
        ws = []
        com = edge_tts.Communicate(clean, voice, rate=rate, boundary='WordBoundary') if 'boundary' in edge_tts.Communicate.__init__.__code__.co_varnames else edge_tts.Communicate(clean, voice, rate=rate)
        with open(raw_mp3, 'wb') as fh:
            async for ch in com.stream():
                if ch['type'] == 'audio': fh.write(ch['data'])
                elif ch['type'] == 'WordBoundary': ws.append((ch['text'], ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7))
        return ws
    try:
        words = asyncio.run(tts())
        assert os.path.getsize(raw_mp3) > 2000 and words
    except Exception as e:      # Microsoft voice blocked on this machine -> Google voice (timings estimated)
        print('edge-tts failed (%s) -> trying gTTS' % e)
        from gtts import gTTS
        gTTS(clean, lang='hi' if deva else 'en').save(raw_mp3); words = None
    # normalise to -14 LUFS (reference loudness), mono->stereo, 44.1k
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw_mp3, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7,apad=pad_dur=0.3', '-ar', '44100', '-ac', '2', out_mp3])
dur = dur_of(out_mp3)

norm = lambda s: re.sub(r'[\W_]+', '', s.lower())
if not words:   # estimate: time proportional to characters (+ pause after punctuation)
    wts = [len(norm(t)) + 2 + (4 if re.search(r'[,;:]$', t) else 8 if re.search(r'[.!?।]$', t) else 0) for t in tokens]
    tot, t0, words = sum(wts), 0.15, []
    span = max(0.5, dur - 0.5 - t0)
    for t, w in zip(tokens, wts):
        a = t0; t0 += span * w / tot; words.append((t, a, t0 - span * (w - (len(norm(t)) + 2)) / tot * 0.9))
else:           # give the TTS words the script's punctuation (alignment on normalised text)
    a, b = [norm(t) for t in tokens], [norm(w[0]) for w in words]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False); mp = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): mp[blk.b + k] = blk.a + k
    words = [(tokens[mp[i]] if i in mp else w[0], w[1], w[2]) for i, w in enumerate(words)]
    idx_of = {v: k for k, v in mp.items()}
    if len(words) != len(tokens): night_from = {min(len(words) - 1, idx_of.get(k, k)): v for k, v in night_from.items()}
words = [(w, round(s, 3), round(max(e, s + 0.08), 3)) for w, s, e in words]
END = round(dur, 2)

# ---------------- shots: one per phrase ----------------
chunks, cur = [], []
for i, (w, s, e) in enumerate(words):
    cur.append(i)
    d = e - words[cur[0]][1]
    end_p = bool(re.search(r'[.!?।,;:]$', w))
    if (end_p and d >= 1.5 and len(cur) >= 3) or d >= 3.3 or len(cur) >= 11: chunks.append(cur); cur = []
if cur:
    if chunks and (words[cur[-1]][2] - words[cur[0]][1] < 1.0): chunks[-1] += cur
    else: chunks.append(cur)

# ---------------- director ----------------
KW = {
 'happy': r'happy|great|love|win|won|smile|laugh|amazing|best|free|good|fine|enjoy|joy|party|खुश|हंस|हँस|मज़ा|मजा|बढ़िया|शानदार|जीत',
 'shock': r'shock|sudden|suddenly|fired|lost|wrong|scared|fear|impossible|never|dead|gone|stunned|अचानक|डर|हैरान|चौंक|निकाल|नामुमकिन',
 'angry': r'angry|furious|mad|hate|yell|shout|screamed|गुस्सा|चिल्ला|नफरत',
 'sad': r'sad|cry|alone|lonely|miserable|tired|hard|broke|sorry|दुखी|रो|अकेला|थक|उदास|परेशान',
 'smug': r'secret|trick|plan|genius|clever|smart|trap|idea|राज़|राज|चालाक|तरकीब|प्लान|आइडिया',
 'night': r'night|midnight|dark|late|evening|alone|रात|अंधेरा|शाम|देर',
 'clock': r'clock|hour|hours|minute|minutes|time|o\'clock|ticking|deadline|घड़ी|घंटा|घंटे|मिनट|समय|वक्त|टाइम',
 'calendar': r'day|days|week|weeks|month|months|year|years|date|monday|friday|calendar|दिन|हफ्ते|महीने|साल|तारीख|कैलेंडर',
 'door': r'door|room|office|enter|entered|opened|locked|दरवाज़ा|दरवाजा|कमरा|ऑफिस|ऑफ़िस',
 'window': r'window|city|building|outside|view|खिड़की|शहर|बाहर',
 'shelf': r'book|books|file|files|paper|report|folder|किताब|फाइल|रिपोर्ट',
 'boss': r'boss|manager|ceo|sir|employer|director|बॉस|मैनेजर|मालिक|साहब|सर',
 'crowd': r'everyone|everybody|coworkers|colleagues|team|people|staff|crowd|सब|सभी|लोग|साथी|टीम',
 'talk': r'said|says|told|asked|replied|called|बोला|बोली|कहा|कहती|पूछा|बताया',
 'sit': r'sit|sat|sitting|desk|chair|sleep|work|working|bored|बैठ|डेस्क|कुर्सी|काम',
 'walk': r'walk|walked|came|went|entered|arrived|left|चला|चल|आया|पहुंच',
 'num': r'\d+|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|एक|दो|तीन|चार|पांच|छह|सौ|हज़ार|लाख',
}
has = lambda k, s: re.search(r'(?<![\w])(?:' + KW[k] + r')(?![\w])', s, re.I) is not None
fem = len(re.findall(r'\b(she|her|hers|woman|girl|wife|mother|lady|madam)\b|वह लड़की|औरत|महिला|लड़की|मैडम', clean, re.I))
mal = len(re.findall(r'\b(he|him|his|man|boy|husband|father|guy)\b|आदमी|लड़का|पति', clean, re.I))
hero = hdr.get('hero') or ('lady' if fem > mal else 'worker')
friend = 'lady2' if hero == 'lady' else 'worker2'
rng = random.Random(len(clean))
EXPR = [('shock', 'surprised'), ('angry', 'angry'), ('sad', 'sad'), ('happy', 'happy'), ('smug', 'smug')]
ACT = {'surprised': ('talk', 'shrug'), 'angry': ('point', 'talk'), 'sad': ('slump', 'tired'), 'happy': ('cheer', 'talk'), 'smug': ('present', 'proud'), 'neutral': ('talk', 'point')}
SINGLE = [('MCU', -14, 3, 40), ('CU', 12, 2, 38), ('MS', -20, 6, 42), ('MCU', 22, -2, 40), ('CU', -8, 4, 36), ('MS', 16, 8, 42)]
PAIR = [('MCU', -12, 4, 40), ('MS', 16, 3, 38), ('MS', -10, 6, 40)]
GROUP = [('FS', -14, 8, 46), ('FS', 16, 10, 48)]
PROPCAM = {'clock': [('MCU', 0, 0, 36), ('MCU', 8, -4, 36)], 'calendar': [('MCU', -6, 0, 36)], 'door': [('MS', 0, 2, 40), ('MS', -10, 4, 40)], 'window': [('MS', -30, 4, 42)], 'shelf': [('MS', 10, 3, 42)]}
shots, night, n_since_prop, ci = [], 0, 2, 0
tag_night = {k: v for k, v in night_from.items()}
for si, ch in enumerate(chunks):
    t0 = 0.0 if si == 0 else words[ch[0]][1]
    ph = ' '.join(words[i][0] for i in ch)
    for i in ch:
        if i in tag_night: night = tag_night[i]
    nt = night if tag_night else (1 if (has('night', ph) and not has('day', ph) and si > 1) else 0)
    if not tag_night: night = nt
    mood = 1 if night else 0
    ex = next((e for k, e in EXPR if has(k, ph)), 'neutral')
    a1, a2 = ACT[ex]
    name = f's{si + 1:02d}'
    cast, cam, why = [], [], ''
    prop = next((k for k in ('clock', 'calendar', 'door', 'window', 'shelf') if has(k, ph)), None)
    pos_h = (0.0, -1.3) if mood else (0.0, -1.2)
    if si > 0 and prop and n_since_prop >= 2 and si < len(chunks) - 1:      # insert shot on a set prop
        n_since_prop = 0; v = PROPCAM[prop]; sz, az, el, fov = v[ci % len(v)]
        cast = [dict(who=hero, x=3.9, z=-1.6, act='idle', expr=ex if ex != 'neutral' else 'happy', bg=True)] if False else []
        cam = [dict(sub=['prop:' + prop], size=sz, az=az, el=el, fov=fov, push=1.1)]; why = 'insert on ' + prop
    else:
        n_since_prop += 1
        boss = has('boss', ph) or (si == 0 and False); crowd = has('crowd', ph); sit = has('sit', ph) and not has('walk', ph) and not mood and not crowd and not boss
        talkp = has('talk', ph)
        hx, hz, hexpr = pos_h[0], pos_h[1], ex
        H = dict(who=hero, x=hx, z=hz, act=a1, expr=hexpr, act2=a2, expr2=hexpr if ex != 'neutral' else 'happy', at=0.55, gaze='cam')
        if has('walk', ph) and not sit and not crowd:
            H.update(act='walk', act2=None, x=-3.2, z=-1.2, to=[-0.4, -1.2], gaze=None); why = 'walk in'
        if sit:
            H.update(x=2.6, z=-3.45, sit=True, act='idle', act2='talk', expr='happy' if ex == 'neutral' else ex); why = 'at the desk'
        cast = [H]
        if boss:   # boss + hero
            cast = [dict(H, x=-0.75, z=-1.2), dict(who='boss', x=0.8, z=-1.4, act='talk', expr='angry' if ex in ('angry', 'neutral') else ex, act2='point', at=0.5)]
        elif crowd:
            cast = [dict(H, x=-0.4, z=-1.0), dict(who='boss', x=1.0, z=-1.6, act='idle', expr='smug'), dict(who=friend, x=-1.8, z=-1.6, act='talk', expr='happy'),
                    dict(who='worker3', x=2.4, z=-1.8, act='idle', expr='happy')]
        elif talkp and not sit:
            cast = [dict(H, x=-0.75, z=-1.2), dict(who=friend, x=0.8, z=-1.3, act='talk', expr='happy', act2='idle', at=0.5)]
        who_all = [c['who'] for c in cast]
        if len(cast) >= 3 or (si == 0 and len(cast) == 1):
            sz, az, el, fov = GROUP[ci % 2] if len(cast) >= 3 else ('FS', -14, 9, 46)
            if si == 0 and len(cast) < 3: sz, az, el, fov = 'MCU', -10, 3, 40
            cam = [dict(sub=who_all if len(cast) >= 3 else [hero], size=sz, az=az, el=el, fov=fov, push=1.08)]
        elif len(cast) == 2:
            sz, az, el, fov = PAIR[ci % 3]; cam = [dict(sub=who_all, size=sz, az=az, el=el, fov=fov, push=1.06)]
        else:
            sz, az, el, fov = SINGLE[ci % len(SINGLE)]
            if sit: sz, az, el, fov = ('MS', -12, 6, 42)
            if 'to' in H: sz, az, el, fov = ('FS', 10, 6, 44)
            cam = [dict(sub=[hero], size=sz, az=az, el=el, fov=fov, push=1.07)]
            if words[ch[-1]][2] - t0 > 2.4 and 'to' not in H:
                sz2, az2, el2, fov2 = SINGLE[(ci + 2) % len(SINGLE)]; cam.append(dict(sub=['arms:' + hero] if sz2 in ('MCU', 'MS') and a1 in ('present', 'cheer', 'point') else [hero], size=sz2 if sz2 != 'CU' else 'MCU', az=-az2, el=el2, fov=fov2, push=1.06, at=0.5, move='arc'))
    ci += 1
    for c in cast:
        for k in [k for k, v in c.items() if v is None]: del c[k]
    shots.append(dict(name=name, t=round(t0, 3), mood=mood, cast=cast, cam=cam, why=why or ph[:40]))

sign = [s.strip().upper() for s in hdr.get('sign', 'OFFICE').split('|')][:3]
day = int(re.sub(r'\D', '', hdr.get('day', '18')) or 18)
json.dump(dict(sign=sign, day=day, hero=hero, voice=voice, shots=shots), open(os.path.join(VID, 'story.json'), 'w'), ensure_ascii=False, indent=1)

# ---------------- timeline.ts ----------------
caps, i = [], 0
while i < len(words):
    j = i
    while j + 1 < len(words) and j - i < 2 and not re.search(r'[,.?!;:।]$', words[j][0]) and words[j + 1][1] - words[j][2] <= 0.25: j += 1
    caps.append([i, j]); i = j + 1
J = lambda o: json.dumps(o, ensure_ascii=False)
ss = {s['name']: round(s['t'], 3) for s in shots}
open(os.path.join(VID, 'timeline.ts'), 'w', encoding='utf-8').write(f'''// GENERATED by tools/make_video.py (identity timeline: staging clock = voice clock)
export const FPS = 30;
export const OLD_TOTAL = {round(END * 30)};
export const WORDS: [string, number, number][] = {J([list(w) for w in words])};
export const CAPS: [number, number][] = {J(caps)};
export const SHOT_START: Record<string, number> = {J({k: round(v * 30) for k, v in ss.items()})};
export const SHOT_REAL: Record<string, number> = {J(ss)};
export const WORDS_REAL: [string, number, number][] = WORDS;
export const END_REAL = {END};
export const VOICE_END = {END};
export const WARP: [number, number][] = [[0, 0], [{END}, {END}]];
export const warp = (t: number) => t;
''')
print(f'voice={voice} hero={hero} words={len(words)} shots={len(shots)} duration={END}s night_shots={sum(s["mood"] for s in shots)}')
json.dump(dict(frames=math.ceil(END * 30)), open(os.path.join(ROOT, 'frames.json'), 'w'))
