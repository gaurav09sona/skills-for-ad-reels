"""events.json -> cues.json for the .srt. Lines overlap on screen (a bubble under a narrator line), and an .srt player
shows one cue at a time, so the film is cut wherever the set of visible lines changes and each cue lists every line
visible in it. Pieces shorter than MIN seconds are merged into their neighbour so nothing flashes."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, 'events.json'), encoding='utf-8'))
L = sorted([(round(e['t'], 3), round(e['t1'], 3), e['text']) for e in E['ev'] if e['type'] == 'line'], key=lambda x: x[0])
cuts = sorted({t for a, b, _ in L for t in (a, b)})
segs = []
for a, b in zip(cuts, cuts[1:]):
    vis = [txt for t0, t1, txt in L if t0 <= a + 1e-6 and t1 >= b - 1e-6]
    if not vis: continue
    if segs and abs(segs[-1]['t1'] - a) < 1e-6 and segs[-1]['lines'] == vis: segs[-1]['t1'] = b; continue
    segs.append({'t0': a, 't1': b, 'lines': vis})
# fold slivers (< MIN s, where one line ends just as another starts) into a touching neighbour, but only into one
# that already shows all of the sliver's lines, so a cue never reveals a line before it is on screen
MIN = 0.35
out = [dict(x) for x in segs]
i = 0
while i < len(out):
    s = out[i]
    if s['t1'] - s['t0'] < MIN:
        prv = out[i - 1] if i > 0 and abs(out[i - 1]['t1'] - s['t0']) < 1e-6 else None
        nxt = out[i + 1] if i + 1 < len(out) and abs(out[i + 1]['t0'] - s['t1']) < 1e-6 else None
        if prv and set(s['lines']) <= set(prv['lines']): prv['t1'] = s['t1']; out.pop(i); continue
        if nxt and set(s['lines']) <= set(nxt['lines']): nxt['t0'] = s['t0']; out.pop(i); continue
        if prv: prv['t1'] = s['t1']; out.pop(i); continue      # a line leaving a moment late is harmless
    i += 1
cues = [{'t0': round(s['t0'], 3), 't1': round(s['t1'], 3), 'text': '\n'.join(s['lines'])} for s in out]
json.dump(cues, open(os.path.join(HERE, 'cues.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(cues), 'cues, shortest %.2f s' % min(c['t1'] - c['t0'] for c in cues))
