#!/usr/bin/env python3
"""Probe and fully decode an MP4; technical evidence, not perceptual review."""
import argparse
import array
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path


def run(command):
    return subprocess.run(command, check=True, capture_output=True, text=True)


def ratio(value):
    try:
        n, d = str(value).split('/')
        return float(n) / float(d)
    except (ValueError, ZeroDivisionError):
        return 0.0


def caption_checks(path, duration):
    """Inspect final-timeline cues; language and translation still need review."""
    payload = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(payload, dict) or payload.get('timebase') != 'timeline':
        raise ValueError('captions timebase must be timeline; map source timestamps before verification')
    if 'duration' in payload:
        declared = payload['duration']
        if (isinstance(declared, bool) or not isinstance(declared, (int, float))
                or not math.isfinite(declared) or abs(declared - duration) > .1):
            raise ValueError('caption duration differs from the actual export by more than 0.1 seconds')
    cues = payload.get('cues') if isinstance(payload, dict) else None
    if not isinstance(cues, list) or not cues:
        raise ValueError('captions must be an object with a nonempty cues array')
    errors, previous_end = [], 0.0
    for index, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            errors.append({'cue': index, 'reason': 'cue must be an object'})
            continue
        start, end, text = cue.get('start'), cue.get('end'), cue.get('text')
        valid = all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in (start, end))
        if not valid or not (0 <= start < end <= duration + .001):
            errors.append({'cue': index, 'reason': 'invalid or out-of-range final-timeline seconds'})
            continue
        if start < previous_end - .000001:
            errors.append({'cue': index, 'reason': 'overlapping or unsorted cues'})
        if not isinstance(text, str) or not text.strip():
            errors.append({'cue': index, 'reason': 'empty text'})
        previous_end = end
    return {'name': 'caption_timing', 'passed': not errors, 'cue_count': len(cues),
            'errors': errors, 'file': str(path),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'scope': 'final timeline, seconds; excludes wording, translation, readability and burned-in duplicates'}


def seek_checks(path, duration, fps, requested):
    times = requested if requested is not None else [0.0, duration / 2, max(0.0, duration - 1 / max(fps, 1))]
    checks = []
    for at in dict.fromkeys(times):
        if not math.isfinite(at) or at < 0 or at >= duration:
            checks.append({'time': at, 'passed': False, 'error': 'seek must be within video duration'})
            continue
        proc = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(at), '-i', str(path),
                               '-map', '0:v:0', '-frames:v', '1', '-an', '-f', 'image2pipe',
                               '-c:v', 'png', 'pipe:1'], capture_output=True)
        passed = proc.returncode == 0 and proc.stdout.startswith(b'\x89PNG\r\n\x1a\n') and not proc.stderr.strip()
        checks.append({'time': at, 'passed': passed, 'frame_bytes': len(proc.stdout),
                       'frame_sha256': hashlib.sha256(proc.stdout).hexdigest() if proc.stdout else None,
                       'error': proc.stderr.decode(errors='replace')[-1000:]})
    return {'name': 'seek_decode', 'passed': all(c['passed'] for c in checks), 'positions': checks,
            'scope': 'independent seek/frame decoding; excludes visual review and player replay'}


def audio_signal(path):
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:a:0',
                             '-vn', '-ar', '48000', '-ac', '2', '-f', 'f32le', '-'],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    peak, clips, nonfinite, samples, leftover = 0.0, 0, 0, 0, b''
    while True:
        chunk = proc.stdout.read(262144)
        if not chunk:
            break
        chunk = leftover + chunk
        size = len(chunk) // 4 * 4
        leftover = chunk[size:]
        values = array.array('f')
        values.frombytes(chunk[:size])
        if sys.byteorder != 'little':
            values.byteswap()
        for value in values:
            if not math.isfinite(value):
                nonfinite += 1
                continue
            absolute = abs(value)
            peak = max(peak, absolute)
            clips += absolute >= 1.0
        samples += len(values)
    error = proc.stderr.read().decode(errors='replace')
    code = proc.wait()
    if code or leftover:
        raise RuntimeError('audio decode failed: ' + error[-1000:])
    return {'peak_dbfs': 20 * math.log10(peak) if peak else None,
            'clipped_samples': clips, 'nonfinite_samples': nonfinite,
            'decoded_scalar_samples': samples, 'analysis_rate': 48000, 'channels': 2, 'analyzed_audio_stream': 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file', type=Path)
    ap.add_argument('--expect-width', type=int)
    ap.add_argument('--expect-height', type=int)
    ap.add_argument('--expect-fps', type=float)
    ap.add_argument('--expect-duration', type=float)
    ap.add_argument('--expect-audio-duration', type=float,
                    help='expected decoded audio length; defaults to the video length when audio is required')
    ap.add_argument('--audio', choices=['required', 'optional'], default='required')
    ap.add_argument('--captions', type=Path, help='normalized JSON with timebase=timeline and cues [{start,end,text}] in seconds')
    ap.add_argument('--seek-times', type=float, nargs='+', help='seconds to independently decode; defaults to start/middle/end')
    ap.add_argument('--report', type=Path)
    args = ap.parse_args()
    for key in ['expect_fps', 'expect_duration', 'expect_audio_duration', 'expect_width', 'expect_height']:
        value = getattr(args, key)
        if value is not None and (not math.isfinite(value) or value <= 0):
            ap.error(f'{key} must be a finite positive value')
    path = args.file.expanduser().resolve()
    if not path.is_file():
        ap.error('media file does not exist')
    if args.captions:
        args.captions = args.captions.expanduser().resolve()
        if not args.captions.is_file():
            ap.error('captions file does not exist')
    if args.seek_times and any(not math.isfinite(t) or t < 0 for t in args.seek_times):
        ap.error('seek times must be finite nonnegative seconds')
    if args.report and (args.report.exists() or args.report.is_symlink()):
        ap.error('report exists; preserve the previous evidence and choose a new path')
    if args.report:
        for parent in [args.report.resolve().parent, *args.report.resolve().parents]:
            if (parent / 'motion-project.json').exists() or (parent.name == 'projects' and parent.parent.name.lower() == 'opendesign'):
                ap.error('write the report outside the managed engine project')
    report = {'file': str(path), 'scope': 'technical', 'status': 'failed', 'checks': [],
              'visual_review': 'not_run', 'caption_semantics': 'not_run',
              'playback_review': 'not_run', 'subjective_listening': 'not_run'}
    try:
        probe = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)]).stdout)
        videos = [s for s in probe['streams'] if s['codec_type'] == 'video']
        audios = [s for s in probe['streams'] if s['codec_type'] == 'audio']
        if not videos:
            raise RuntimeError('no video stream')
        video = videos[0]
        duration = float(video.get('duration') or probe['format']['duration'])
        fps = ratio(video.get('avg_frame_rate', '0/1'))
        report['media'] = {'width': video['width'], 'height': video['height'], 'fps': fps,
                           'duration': duration, 'video_codec': video.get('codec_name'),
                           'audio_codecs': [s.get('codec_name') for s in audios]}
        for key, actual, expected, tolerance in [('width', video['width'], args.expect_width, 0),
                ('height', video['height'], args.expect_height, 0), ('fps', fps, args.expect_fps, .02),
                ('duration', duration, args.expect_duration, .1)]:
            if expected is not None:
                report['checks'].append({'name': key, 'passed': math.isfinite(expected) and abs(actual - expected) <= tolerance,
                                         'actual': actual, 'expected': expected})
        report['checks'].append({'name': 'audio_present', 'passed': bool(audios) or args.audio == 'optional'})
        decode = run(['ffmpeg', '-v', 'error', '-nostats', '-progress', 'pipe:1', '-i', str(path),
                      '-map', '0:v:0', '-map', '0:a?', '-f', 'null', '-'])
        frames = [int(line.split('=', 1)[1]) for line in decode.stdout.splitlines() if line.startswith('frame=')]
        report['decoded_frames'] = frames[-1] if frames else None
        report['checks'].append({'name': 'full_decode', 'passed': not bool(decode.stderr.strip()),
                                 'details': decode.stderr[-1000:]})
        report['checks'].append(seek_checks(path, duration, fps, args.seek_times))
        if args.captions:
            report['checks'].append(caption_checks(args.captions, duration))
        if args.expect_duration is not None and args.expect_fps is not None and math.isfinite(args.expect_duration * args.expect_fps):
            expected_frames = round(args.expect_duration * args.expect_fps)
            report['checks'].append({'name': 'frame_count', 'passed': report['decoded_frames'] == expected_frames,
                                     'actual': report['decoded_frames'], 'expected': expected_frames})
        if audios:
            signal = audio_signal(path)
            signal['decoded_duration'] = signal['decoded_scalar_samples'] / signal['channels'] / signal['analysis_rate']
            report['audio_signal'] = signal
            report['checks'].append({'name': 'unclipped_finite_audio',
                                     'passed': signal['clipped_samples'] == 0 and signal['nonfinite_samples'] == 0})
            expected_audio_duration = args.expect_audio_duration
            if expected_audio_duration is None and args.audio == 'required':
                expected_audio_duration = args.expect_duration or duration
            if expected_audio_duration is not None:
                report['checks'].append({'name': 'audio_duration',
                                         'passed': abs(signal['decoded_duration'] - expected_audio_duration) <= .15,
                                         'actual': signal['decoded_duration'], 'expected': expected_audio_duration,
                                         'tolerance': .15})
            try:
                audio_start = float(audios[0].get('start_time') or 0)
            except ValueError:
                audio_start = None
            if expected_audio_duration is not None:
                report['checks'].append({'name': 'audio_start', 'passed': audio_start is not None and abs(audio_start) <= .15,
                                         'actual': audio_start, 'expected': 0, 'tolerance': .15})
        elif args.expect_audio_duration is not None:
            report['checks'].append({'name': 'audio_duration', 'passed': False, 'actual': 0,
                                     'expected': args.expect_audio_duration})
        digest = hashlib.sha256()
        with path.open('rb') as handle:
            for chunk in iter(lambda: handle.read(1048576), b''):
                digest.update(chunk)
        report['sha256'] = digest.hexdigest()
        report['status'] = 'passed' if all(c['passed'] for c in report['checks']) else 'failed'
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as exc:
        report['error'] = str(exc)
    serialized = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        with args.report.open('x') as handle:
            handle.write(serialized + '\n')
    print(serialized)
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    sys.exit(main())
