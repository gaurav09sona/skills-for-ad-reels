#!/usr/bin/env python3
"""Get a long video from YouTube without filling the disk.

A 17-minute 4K upload is 1–2 GB. Shorts only need a few minutes of it, so this tool takes
the metadata, the audio and a small watching copy first, and later only the 4K ranges that
the chosen Shorts actually use.

usage:
  python3 fetch.py info  URL            → work/yt/info.json (title, views, upload date, chapters, description)
  python3 fetch.py audio URL            → src/long.wav   (48 kHz mono, for cuts and transcription)
  python3 fetch.py proxy URL [--h 480]  → work/yt/proxy.webm (watching copy for contact sheets)
  python3 fetch.py clips URL A-B [A-B …] [--fmt auto] [--pad 1.5]
                                        → media/clips/cNNNNN.mkv + media/clips/clips.json
       A-B are source seconds (or m:ss). Each range is cut with stream copy from the best
       video stream (4K VP9 when there is one), padded by --pad seconds on both sides,
       so no quality is lost and nothing is re-encoded. Overlapping ranges are merged.

Needs yt-dlp (Python 3.10+, `python3 -m pip install -U "yt-dlp[default]"`) and Node.js
(yt-dlp uses it to read YouTube's player). Run from the project folder or pass --project.
Only use it on videos you own or have the rights to edit.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys


def ytdlp():
    exe = os.environ.get('YTDLP') or shutil.which('yt-dlp')
    if not exe:
        sys.exit('yt-dlp not found. Install it (Python 3.10+): python3 -m pip install -U "yt-dlp[default]"\n'
                 'or point YTDLP=/path/to/yt-dlp')
    js = ['--js-runtimes', 'node'] if shutil.which('node') else []
    return [exe, *js, '--no-warnings']


def sec(s):
    if ':' in s:
        p = [float(x) for x in s.split(':')]
        return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
    return float(s)


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        sys.exit(f'failed: {" ".join(cmd[:4])} …')
    return r


def best_video_format(url):
    """Highest-resolution video-only format; prefer VP9 HLS (keeps 4K detail), then any."""
    r = subprocess.run(ytdlp() + ['-J', url], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-800:])
    fmts = [f for f in json.loads(r.stdout)['formats'] if f.get('vcodec') not in (None, 'none') and f.get('height')]
    fmts.sort(key=lambda f: (f['height'], f.get('tbr') or 0))
    top = fmts[-1]['height']
    cand = [f for f in fmts if f['height'] == top]
    cand.sort(key=lambda f: ('vp09' in (f.get('vcodec') or '') or 'vp9' in (f.get('vcodec') or ''), f.get('tbr') or 0))
    return cand[-1]['format_id'], top


def keyframe_before(stream, s):
    r = subprocess.run(['ffprobe', '-v', 'error', '-read_intervals', f'{max(0, s - 12):.3f}%{s + 1:.3f}', '-select_streams', 'v:0',
                        '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', stream], capture_output=True, text=True)
    ks = [float(l.split(',')[0]) for l in r.stdout.splitlines() if ',' in l and 'K' in l.split(',')[1] and l.split(',')[0] != 'N/A']
    ks = [k for k in ks if k <= s + 0.0005]
    if not ks:
        sys.exit(f'no keyframe found before {s:.2f} s')
    return max(ks)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['info', 'audio', 'proxy', 'clips'])
    ap.add_argument('url')
    ap.add_argument('ranges', nargs='*')
    ap.add_argument('--project', default='.')
    ap.add_argument('--h', type=int, default=480)
    ap.add_argument('--fmt', default='auto')
    ap.add_argument('--pad', type=float, default=1.5)
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    yt = os.path.join(root, 'work', 'yt')
    os.makedirs(yt, exist_ok=True)

    if a.what == 'info':
        r = subprocess.run(ytdlp() + ['-J', a.url], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(r.stderr[-800:])
        d = json.loads(r.stdout)
        keep = {k: d.get(k) for k in ('id', 'title', 'duration', 'view_count', 'like_count', 'upload_date',
                                     'channel', 'description', 'chapters')}
        json.dump(keep, open(os.path.join(yt, 'info.json'), 'w'), ensure_ascii=False, indent=1)
        print(f"{keep['title']}\n{keep['duration']} s · {keep['view_count']} views · uploaded {keep['upload_date']}")
        for c in keep.get('chapters') or []:
            print(f"  {int(c['start_time'] // 60)}:{int(c['start_time'] % 60):02d}  {c['title']}")
        return

    if a.what == 'audio':
        os.makedirs(os.path.join(root, 'src'), exist_ok=True)
        tmp = os.path.join(yt, 'audio.%(ext)s')
        run(ytdlp() + ['-q', '-f', 'bestaudio', '-o', tmp, a.url])
        src = next(os.path.join(yt, f) for f in os.listdir(yt) if f.startswith('audio.'))
        out = os.path.join(root, 'src', 'long.wav')
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', out])
        print(out)
        return

    if a.what == 'proxy':
        out = os.path.join(yt, 'proxy.%(ext)s')
        run(ytdlp() + ['-q', '-f', f'bv*[height<={a.h}][vcodec^=vp9]/bv*[height<={a.h}]', '-o', out, a.url])
        print(next(os.path.join(yt, f) for f in os.listdir(yt) if f.startswith('proxy.')))
        return

    # clips: stream-copy the needed ranges of the best stream
    fmt, h = (a.fmt, None) if a.fmt != 'auto' else best_video_format(a.url)
    r = subprocess.run(ytdlp() + ['-f', fmt, '-g', a.url], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr[-800:])
    stream = r.stdout.strip().splitlines()[0]
    cdir = os.path.join(root, 'media', 'clips')
    os.makedirs(cdir, exist_ok=True)
    cj = os.path.join(cdir, 'clips.json')
    have = json.load(open(cj)) if os.path.exists(cj) else []
    want = sorted((max(0, sec(x.split('-')[0]) - a.pad), sec(x.split('-')[1]) + a.pad) for x in a.ranges)
    merged = []
    for s, e in want:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    for s, e in merged:
        if any(c['a'] <= s and e <= c['b'] for c in have):
            print(f'have {s:.1f}-{e:.1f}')
            continue
        name = f'c{int(round(s * 10)):05d}-{int(round(e * 10)):05d}.mkv'
        out = os.path.join(cdir, name)
        # With stream copy the file does NOT start at s: it starts at an earlier keyframe or HLS segment boundary
        # (measured: 0 to 5.9 s earlier). Guessing that point is unreliable, and a wrong clip start shifts every
        # frame against the voice (lip sync!). -copyts keeps the source's own timestamps in the file, so its real
        # start is simply read back. Readers seek with -ss (t - a), which ffmpeg counts from the file's start.
        # (-t must be an INPUT option here: with -copyts an output -t is compared with absolute timestamps and
        #  the file comes out empty)
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-t', f'{e - s:.3f}', '-i', stream, '-c', 'copy', '-copyts', out])
        p = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'format=start_time:stream=width,height,nb_read_packets,r_frame_rate',
                            '-of', 'json', out], capture_output=True, text=True)
        info = json.loads(p.stdout)
        if 'format' not in info or not info.get('streams'):
            sys.exit(f'{name}: the cut came out empty')
        s = float(info['format']['start_time'])
        num, den = map(float, info['streams'][0]['r_frame_rate'].split('/'))
        dur = int(info['streams'][0]['nb_read_packets']) / (num / den)
        st = info['streams'][0]
        have.append({'file': name, 'a': round(s, 3), 'b': round(s + dur, 3), 'w': st['width'], 'h': st['height'], 'fmt': fmt})
        print(f'{name}: {s:.1f}-{s + dur:.1f} s · {st["width"]}x{st["height"]} · {os.path.getsize(out) / 1e6:.0f} MB')
    have.sort(key=lambda c: c['a'])
    json.dump(have, open(cj, 'w'), indent=1)


if __name__ == '__main__':
    main()
