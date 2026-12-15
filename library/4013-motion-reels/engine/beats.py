"""Beat sheet -> words.json, for a reel with no voice. The engine cues everything from word times, so a text-only
reel gets word times from a steady reading pace instead of a voice take.
usage: beats.py <beats.txt> <words.json> [--wps 2.6] [--gap 0.7]
beats.txt: one beat per line, in screen order. Blank lines are ignored. Extra hold after a beat: end the line with
"[+1.5]" (seconds). A line "[pause 2]" holds 2 s with nothing new. Lines starting with # are comments.
Pace: --wps words per second (default 2.6, a calm on-screen reading pace); --gap seconds after each beat (default 0.7).
The text of each beat should match the headline the block shows, so cue('phrase') finds it."""
import json, re, sys
def opt(name, dflt):
    if name in sys.argv:
        i = sys.argv.index(name); v = float(sys.argv[i + 1]); del sys.argv[i:i + 2]; return v
    return dflt
WPS, GAP = opt('--wps', 2.6), opt('--gap', 0.7)
src, out = sys.argv[1], sys.argv[2]
t = 0.0; words = []
for line in open(src, encoding='utf-8'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    m = re.fullmatch(r'\[pause\s+([\d.]+)\]', line)
    if m: t += float(m.group(1)); continue
    hold = 0.0; m = re.search(r'\[\+([\d.]+)\]\s*$', line)
    if m: hold = float(m.group(1)); line = line[:m.start()].strip()
    for w in line.replace('*', '').split():
        words.append({'w': w, 's': round(t, 3), 'e': round(t + 1 / WPS * 0.9, 3)}); t += 1 / WPS
    t += GAP + hold; words[-1]['e'] = round(t - 0.05, 3)
json.dump(words, open(out, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print('words', len(words), 'duration %.2f s' % words[-1]['e'])
