"""Create frame-accurate contact sheets and cue windows from a reviewed export."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def extract(*args):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-nostdin', '-y', '-i', str(video), *map(str, args)], check=True)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', type=Path)
args = parser.parse_args()
root = args.output
manifest = json.loads((root/'review.json').read_text())
video = root/'film.mp4'
with video.open('rb') as stream:
    if hashlib.file_digest(stream, 'sha256').hexdigest() != manifest['exportSha256']:
        raise ValueError('Export changed. Inspect the matching revision.')
film = manifest['film']
fps = film['fps']
proof = root/'evidence'/manifest['exportSha256']
proof.mkdir(parents=True, exist_ok=True)
observations = []
for i, entry in enumerate(manifest['entries']):
    shot = entry['shot']
    start = entry['startFrame']
    duration = shot['frames']
    frames = {start, start+duration//2, start+duration-1}
    frames.update(start+c['frame'] for c in shot['cues'])
    if start:
        frames.add(start-1)
    selected = sorted(frames)
    expr = '+'.join(f'eq(n,{n})' for n in selected)
    sheet = f'{i:03}-keys.png'
    extract('-vf', f"select='{expr}',scale=240:-2,tile={len(frames)}x1", '-frames:v', 1, proof/sheet)
    # Keep both sides of the seam, including audio from adjacent shots.
    window = f'{i:03}-context.mp4'
    begin = max(0, start/fps-.5)
    extract('-ss', begin, '-t', (start+duration)/fps+.5-begin, '-c:v', 'libx264', '-crf', 16,
            '-c:a', 'aac', '-movflags', '+faststart', proof/window)
    observations.append(dict(shot=shot['id'], frames=selected, sheet=sheet, context=window,
        startSeconds=begin, cues=[dict(c, seconds=(start+c['frame'])/fps) for c in shot['cues']]))
(proof/'evidence.json').write_text(json.dumps(dict(revision=film['revision'], exportSha256=manifest['exportSha256'],
    audio=manifest['audio'], observations=observations), indent=2))
print(proof)
