"""Cut the screen recording into per-scene JPEG frame folders (assets/clips/<id>/00001.jpg) + src/clips.js."""
import json, subprocess, shutil, pathlib
c = json.load(open('clips.json')); out = pathlib.Path('assets/clips'); meta = {}
for k, v in c['clips'].items():
    d = out / k; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(v['start']), '-to', str(v['end']), '-i', v['source'],
                    '-vf', f"crop={c['crop']},fps={c['fps']},scale=1280:-2", '-q:v', '3', str(d / '%05d.jpg')], check=True)
    meta[k] = len(list(d.glob('*.jpg')))
open('src/clips.js', 'w').write('export const CLIPFPS=%d;export const CLIPFRAMES=%s;\n' % (c['fps'], json.dumps(meta)))
print(meta)
