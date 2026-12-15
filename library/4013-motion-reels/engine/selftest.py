"""Self-test: proves the install works and the checks still catch what they should. About 2-3 minutes (--quick: 1).
usage: python motion-reels/engine/selftest.py [--quick]
1. beats.py builds both example timelines (English demo, Arabic sample).
2. The layout check PASSES on both.
3. Negative tests - each must FAIL: a headline moved into the top UI zone (safe zone), a cue for a word that is not in the
   timeline (English and Arabic), a cue with no letters at all.
4. Arabic captions split on the Arabic comma and do not show it.
5. Full pipeline (skipped with --quick): a 3 s block is rendered to video (fresh capture) in a folder whose name has a
   space and an apostrophe, fault-scanned, and assembled with a test tone; the result must be 1080x1920 at -14 LUFS (+/- 0.5).
Exit 0 = all good."""
import subprocess, sys, os, shutil, tempfile, json, re
from pathlib import Path
E = Path(__file__).resolve().parent; X = E.parent / 'examples'; PY = sys.executable
ok = True
def run(args, cwd):
    return subprocess.run([PY, *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
def expect(name, r, want_ok, needle=''):
    global ok
    good = (r.returncode == 0) == want_ok and needle in (r.stdout + r.stderr)
    print(('PASS ' if good else 'FAIL ') + name)
    if not good: ok = False; print((r.stdout + r.stderr)[-800:])
demo, ar = X / 'demo', X / 'arabic'
if not (demo / 'photos' / 'after.jpg').exists(): run([demo / 'make_placeholders.py'], demo)
tmp = Path(tempfile.mkdtemp())
for d, beats, blk in [(demo, 'beats.txt', 'demo.js'), (ar, 'beats_ar.txt', 'ar.js')]:
    w = tmp / (blk + '.words.json')
    expect(f'timeline {beats}', run([E / 'beats.py', beats, w], d), True)
    expect(f'check {blk} passes', run([E / 'render.py', blk, w, 'check', tmp / (blk + '.json')], d), True, 'check PASS')
def neg(name, d, blk, words, old, new, needle):
    src = (d / blk).read_text(encoding='utf-8'); assert old in src, old
    f = d / ('_neg_' + blk); f.write_text(src.replace(old, new, 1), encoding='utf-8')
    try: expect(name, run([E / 'render.py', f.name, words, 'check', tmp / 'neg.json'], d), False, needle)
    finally: f.unlink()
neg('safe zone: headline in the top UI zone fails', demo, 'demo.js', tmp / 'demo.js.words.json', 'top:360px;width:900px;font-size:104px', 'top:120px;width:900px;font-size:104px', 'SAFE-ZONE')
neg('cue for a missing English word fails', demo, 'demo.js', tmp / 'demo.js.words.json', "cue('Walls')", "cue('Ceiling')", 'cue not found')
neg('cue for a missing Arabic word fails', ar, 'ar.js', tmp / 'ar.js.words.json', "cue('خشب')", "cue('رخام')", 'cue not found')
neg('cue with no letters fails', ar, 'ar.js', tmp / 'ar.js.words.json', "cue('الكتان')", "cue('،')", 'no letters')
# 4) Arabic captions: group ends at the Arabic comma, and the comma is not displayed
cap = ar / '_cap_test.js'
cap.write_text("""boot(()=>{ rtl(); captions(1100,3);
  const g0=CAP.G[0].map(w=>w.w).join(' '); if(g0!=='غرفة صغيرة،') throw new Error('caption split wrong: '+g0);
  capRender(CAP.G[0][1].s+0.1); if(/\u060C/.test(CAP.el.textContent)) throw new Error('Arabic comma shown in caption');
});""", encoding='utf-8')
try: expect('Arabic captions split on the Arabic comma', run([E / 'render.py', cap.name, tmp / 'ar.js.words.json', 'check', tmp / 'cap.json'], ar), True, 'check PASS')
finally: cap.unlink()

# 5) full pipeline on a tiny block
if '--quick' not in sys.argv:
    w = tmp / "it's a test"; w.mkdir()
    (w / 'beats.txt').write_text('Warm oak.\nSoft linen. [+0.5]\n', encoding='utf-8')
    (w / 't.js').write_text("""boot(()=>{ $('world').insertAdjacentHTML('beforeend','<div id="h" class="abs serif" style="left:90px;top:400px;width:900px;font-size:96px"></div>');
  hl('h','Warm oak. Soft *linen.*',cue('Warm'));
  swatch({name:'Oak', color:'#B08A62', x:90, y:700, size:270, a:cue('oak')});
  swatch({name:'Linen', color:'#E3DACB', x:405, y:700, size:270, a:cue('linen')}); });""", encoding='utf-8')
    expect('pipeline: timeline', run([E / 'beats.py', 'beats.txt', 'words.json'], w), True)
    expect('pipeline: check', run([E / 'render.py', 't.js', 'words.json', 'check', 'build/t.check.json'], w), True, 'check PASS')
    r = run([E / 'render.py', 't.js', 'words.json', 'video', 'build/t.mp4', '--workers', '2'], w); expect('pipeline: render video', r, True, 'done')
    if r.returncode == 0:
        info = json.load(open(w / 'build' / 't.mp4.render.json'))
        good = info.get('capture') == 'fresh'; print(('PASS ' if good else 'FAIL ') + 'pipeline: render.json says capture fresh'); ok = ok and good
        expect('pipeline: fault scan clean', run([E / 'faultscan.py', 'build/t.mp4'], w), True, 'flashes 0')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=220:d=5', '-ac', '2', str(w / 'tone.wav')], check=True)
        (w / 'blocks.json').write_text('[{"video": "build/t.mp4"}, {"video": "build/t.mp4"}]', encoding='utf-8')
        r = run([E / 'assemble.py', 'blocks.json', 'out.mp4', '--music', 'tone.wav'], w); expect('pipeline: assemble (path with apostrophe)', r, True, 'loudness')
        m = re.search(r'I:\s*(-?[\d.]+) LUFS', r.stdout)
        good = bool(m) and abs(float(m.group(1)) + 14) <= 0.5
        print(('PASS ' if good else 'FAIL ') + 'pipeline: loudness -14 LUFS +/- 0.5 (' + (m.group(1) if m else '?') + ')'); ok = ok and good
        if (w / 'out.mp4').exists():
            # some ffprobe builds (Windows 8.0.1) print a trailing comma: compare the first two fields only
            wh = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(w / 'out.mp4')]).decode().strip()
            good = [x for x in wh.split(',') if x][:2] == ['1080', '1920']; print(('PASS ' if good else 'FAIL ') + 'pipeline: output 1080x1920 (' + wh + ')'); ok = ok and good

shutil.rmtree(tmp, ignore_errors=True)
print('SELFTEST', 'OK' if ok else 'FAILED'); sys.exit(0 if ok else 1)
