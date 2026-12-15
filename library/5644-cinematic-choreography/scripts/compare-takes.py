"""Create synchronized, offline three-column proofs from digest-bound takes."""
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys
import tempfile

manifest = Path(sys.argv[1]).resolve()
root = manifest.parent
data = json.loads(manifest.read_text())


def verified(asset):
    path = (root/asset['file']).resolve()
    if path.parent != root or not path.is_file():
        raise ValueError('Use a sibling media file')
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != asset['sha256']:
            raise ValueError('Changed input '+path.name)
    return path


def stream(path):
    info = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',path])
    return json.loads(info)['streams'][0]


def encode(*args):
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error',*args],check=True)


def row(index, shot, temp):
    blocking, hero, take = [verified(shot[key]) for key in ('blocking','hero','take')]
    fps = int(data['fps'])
    if not 1 <= fps <= 60 or not 0 <= shot['posterFrame'] < shot['frames']:
        raise ValueError('Invalid frame rate or poster frame')
    seconds = shot['frames']/fps
    for path in (blocking,take):
        meta = stream(path)
        if abs(float(meta['duration'])-seconds) > .5/data['fps']:
            raise ValueError('Timing mismatch '+path.name)
    height = 768
    width = 2*round(height*meta['width']/meta['height']/2)
    filters = ''.join(f'[{i}:v]fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,setpts=PTS-STARTPTS[v{i}];' for i in range(3))
    name = f'comparison-{index}.mp4'
    encode('-i',blocking,'-loop','1','-framerate',str(fps),'-i',hero,'-i',take,'-filter_complex',
           filters+'[v0][v1][v2]hstack=inputs=3:shortest=1[out]','-map','[out]','-an','-t',str(seconds),
           '-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',temp/name)
    if abs(float(stream(temp/name)['duration'])-seconds) > .5/fps:
        raise ValueError('Incomplete comparison')
    poster=f'comparison-{index}.jpg'
    encode('-ss',str(shot['posterFrame']/data['fps']),'-i',temp/name,'-frames:v','1','-q:v','2',temp/poster)
    return f"""<section><header><h2>{html.escape(shot['title'])}</h2><a href="{html.escape(take.name,quote=True)}">Generated take ↗</a></header>
    <div class="labels"><span>3D blocking</span><span>Hero frame</span><span>Generated video</span></div>
    <video controls playsinline preload="metadata" poster="{poster}" src="{name}"></video>
    <p>{html.escape(shot['notes'])}</p></section>"""


with tempfile.TemporaryDirectory(dir=root) as folder:
    temp = Path(folder)
    cards = [row(i,shot,temp) for i,shot in enumerate(data['shots'])]
    title = html.escape(data['title'])
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
body{{margin:0;background:#171816;color:#f6f1e6;font:16px/1.5 system-ui}}main{{margin:auto;width:min(94vw,1040px);padding:3vw 0 8vw}}
h1,h2{{font-family:Georgia,serif;font-weight:400;line-height:1.04}}h1{{font-size:clamp(34px,5.1vw,72px);margin:.5em 0}}
h2{{font-size:clamp(25px,3vw,39px);margin:0}}header,.labels{{display:flex;align-items:baseline;justify-content:space-between;gap:6px}}
section{{border-top:1px solid #51524c;padding-top:28px;margin:35px 0 60px}}
.labels{{margin:20px 0 8px;color:#dfc79b;font-size:clamp(11px,1.5vw,15px);font-weight:600}}
span{{flex:1}}video{{width:100%;display:block}}a{{color:#f2c484;font-size:14px}}p{{max-width:75ch;color:#d0cec5}}
</style><main><h1>{title}</h1><p>{html.escape(data['subtitle'])}</p>{''.join(cards)}</main>
<script>for(const video of document.querySelectorAll('video')) video.onplay=()=>{{for(const other of document.querySelectorAll('video')) if(other!==video)other.pause()}}</script></html>"""
    for file in temp.iterdir():
        file.replace(root/file.name)
    (temp/'index.html').write_text(page)
    (temp/'index.html').replace(root/'index.html')
