"""Render a compiled film, cache reusable shots, and publish a local review board."""
import argparse
import hashlib
import html
import json
import math
from pathlib import Path
import subprocess
import tempfile
import wave
from array import array


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run(*args):
    subprocess.run([str(x) for x in args], check=True)


def ffmpeg(*args):
    run('ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *args)


def checked(binding):
    path = (source.parent / binding['file']).resolve(strict=True)
    if path.parent != source.parent or digest(path) != binding['sha256']:
        raise ValueError('Unverified media: ' + binding['file'])
    return path


def verify_video(path, frames):
    metadata = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-count_frames', '-show_entries', 'stream=nb_read_frames,width,height', '-of', 'json', path])
    video = json.loads(metadata)['streams'][0]
    if (int(video['nb_read_frames']), video['width'], video['height']) != (frames, width, height):
        raise ValueError(f'Invalid duration or dimensions for {path}')


def bell_track(path, total, times):
    rate = 48000
    samples = array('h', [0]) * round(total*rate/fps)
    for i, frame in enumerate(times):
        start = round(frame*rate/fps)
        for j in range(min(rate, len(samples)-start)):
            t = j/rate
            freq = [523, 659, 784, 659, 523][i % 5]
            value = math.sin(2*math.pi*freq*t) + .3*math.sin(4.01*math.pi*freq*t)
            samples[start+j] = round(6000*value*min(1, t*80)*math.exp(-5*t))
    with wave.open(str(path), 'wb') as wav:
        wav.setparams((1, 2, rate, 0, 'NONE', ''))
        wav.writeframes(samples.tobytes())


def render_shot(index, shot):
    for actor in shot['actors']:
        if 'model' in actor:
            checked(actor['model'])
    media = checked(shot['media']) if 'media' in shot else None
    recipe = [{k:v for k,v in shot.items() if k != 'renderedSha256'}, film.get('environment'), fps, width, height, args.look, digest(stage), digest(stage.with_name('camera_path.py'))]
    fingerprint = hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()
    folder = root / f'{index:03}'
    clip = folder / 'clip.mp4'
    receipt = folder / 'receipt.json'
    if receipt.exists() and clip.exists():
        saved = json.loads(receipt.read_text())
        if (saved['fingerprint'] == fingerprint and saved['sha256'] == digest(clip)
                and (media or (folder/'source.blend').exists())):
            return clip
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        work = Path(temp)
        if media:
            inputs = ['-i', media, '-vf', f'fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1']
        else:
            run(args.blender, '-b', '-t', 6, '--factory-startup', '--disable-autoexec', '--python-exit-code', 1,
                '--python', stage, '--', source, work, args.look, width, shot['id'])
            frames = work / f'{index:03}'
            inputs = ['-framerate', fps, '-start_number', 1, '-i', frames/'frame-%04d.png']
        ffmpeg(*inputs, '-an', '-frames:v', shot['frames'], '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
               '-crf', 16, '-movflags', '+faststart', work/'clip.mp4')
        verify_video(work/'clip.mp4', shot['frames'])
        if not media:
            (frames/'source.blend').replace(folder/'source.blend')
        (work/'clip.mp4').replace(clip)
        (work/'receipt.json').write_text(json.dumps(dict(fingerprint=fingerprint, sha256=digest(clip))))
        (work/'receipt.json').replace(receipt)
    return clip


def board(entries, playback):
    cards = []
    for entry in entries:
        shot = entry['shot']
        label = html.escape(shot['id'])
        info = html.escape(shot['intent'])
        controls = ' '.join(f'<button data-time="{cue["frame"]/fps}">{html.escape(cue["action"])}</button>'
                            for cue in shot['cues'])
        cards.append(f'<section><h2>{label}</h2><video controls playsinline preload="metadata" src="{entry["clip"]}"></video><p>{info}</p>{controls}</section>')
    title = html.escape(film['id']) + ' · r' + str(film['revision'])
    main = '<video controls playsinline src="film.mp4"></video>' if playback else ''
    return f'''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{title}</title><style>body{{background:#151619;color:#ececee;font:16px system-ui;margin:4vw}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:20px}}
video{{width:100%;max-height:64vh;background:black}}button{{font:inherit;color:inherit;border:1px solid #777;background:none;border-radius:6px;padding:8px;cursor:pointer}}h2{{font-size:18px}}</style>
<h1>{title} · {args.look}</h1>{main}<main>{''.join(cards)}</main>
<script>for(const b of document.querySelectorAll("button")) b.onclick=()=>{{
const v=b.parentElement.querySelector("video");v.pause();v.currentTime=Number(b.dataset.time);}}</script>'''


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('film', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--blender', default='blender')
parser.add_argument('--look', choices=['studio', 'natural', 'ink'], required=True)
parser.add_argument('--width', type=int, default=360)
parser.add_argument('--inspect',action='store_true',help='Generate local motion evidence for a full film')
parser.add_argument('--shot', help='Render a motion proof of just this ID')
parser.add_argument('--cue-tones', action='store_true', help='Audition cue timing with synthetic bells')
args = parser.parse_args()
source = args.film.resolve(strict=True)
film = json.loads(source.read_text())
stage = Path(__file__).with_name('stage.py')
root = args.output.resolve() / 'proof' if args.shot else args.output.resolve()
root.mkdir(parents=True, exist_ok=True)
fps, width = film['fps'], args.width
x, y = map(int, film['aspect'].split(':'))
height = 2*round(width*y/x/2)
if width % 2 or width < 64 or film['version'] != 1:
    parser.error('Use an even width >=64 and a compiled v1 film')
if args.shot and not any(s['id'] == args.shot for s in film['shots']):
    parser.error('Unknown shot')
if args.cue_tones and film.get('soundtrack'):
    parser.error('The original soundtrack takes priority')
audio = checked(film['soundtrack']) if film.get('soundtrack') else None
entries, marks = [], []
start = 0
for index, shot in enumerate(film['shots']):
    if not args.shot or args.shot == shot['id']:
        clip = render_shot(index, shot)
        if shot.get('route','staged') == 'staged':
            rendered = digest(clip)
            if shot.get('renderedSha256', rendered) != rendered:
                raise ValueError('Staged render changed. Advance the revision and remove the stale renderedSha256.')
            shot['renderedSha256'] = rendered
        entries.append(dict(shot=shot, startFrame=start, clip=str(clip.relative_to(root)), sha256=digest(clip)))
        marks.extend(start+cue['frame'] for cue in shot['cues'])
    start += shot['frames']
manifest = dict(film=film, treatment=args.look, entries=entries, sourceSha256=digest(source))
if not args.shot:
    with tempfile.TemporaryDirectory(dir=root) as temp:
        work = Path(temp)
        if args.cue_tones:
            audio = work/'timing.wav'
            bell_track(audio, start, marks)
        if audio:
            if args.cue_tones or audio.suffix.lower() == '.wav':
                if audio != work/'timing.wav':
                    (work/'timing.wav').write_bytes(audio.read_bytes())
            else:
                ffmpeg('-i', audio, '-vn', '-c:a', 'pcm_s16le', work/'timing.wav')
            manifest['audioSha256'] = digest(work/'timing.wav')
            audio = work/'timing.wav'
        listing = work/'clips.txt'
        listing.write_text(''.join("file '../"+e['clip']+"'\n" for e in entries))
        sound = ['-i', audio, '-map', '0:v', '-map', '1:a:0', '-c:a', 'aac', '-t', start/fps] if audio else []
        ffmpeg('-f', 'concat', '-safe', 0, '-i', listing, *sound, '-c:v', 'copy', '-movflags', '+faststart', work/'film.mp4')
        verify_video(work/'film.mp4', start)
        manifest.update(exportSha256=digest(work/'film.mp4'), audio='cue-tones' if args.cue_tones else 'original' if audio else 'silent')
        if audio:
            audio.replace(root/'soundtrack.wav')
        (work/'film.mp4').replace(root/'film.mp4')
prefix = 'proof' if args.shot else 'review'
(root/(prefix+'.json')).write_text(json.dumps(manifest, indent=2))
(root/(prefix+'.html')).write_text(board(entries, not args.shot))
print(root/(prefix+'.html'))

if args.inspect and not args.shot:
    evidence=root/'inspection'/manifest['exportSha256']
    if not (evidence/'inspection.json').exists():
        run('uv','run',Path(__file__).with_name('inspect-picture.py'),root/'film.mp4',evidence,'--film',root/'review.json')
    print(evidence/'index.html')
