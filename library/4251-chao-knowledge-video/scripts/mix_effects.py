"""Mix opt-in, beat-relative procedural UI sound cues into master voiceover without altering timing."""
from __future__ import annotations

import argparse
import array
import hashlib
import json
import math
import wave
from pathlib import Path

from sfx_designs import DESCRIPTIONS, make_cues

DEFAULT_RATE = 48000


def export_samples(target_dir: Path, rate: int = DEFAULT_RATE) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    for name, samples in make_cues(rate).items():
        out = target_dir / f'{name}.wav'
        with wave.open(str(out), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(array.array('h', (round(x * 32767 * 0.25) for x in samples)).tobytes())
    print(f'已导出 {len(DESCRIPTIONS)} 个试听提示音到 {target_dir}')


def mix_project(project: Path) -> dict:
    root = project.resolve()
    film_path = root / 'src/film.json'
    plan_path = root / 'sound-plan.json'
    film = json.loads(film_path.read_text(encoding='utf-8'))
    plan = json.loads(plan_path.read_text(encoding='utf-8')) if plan_path.is_file() else {'events': []}
    fps = int(film.get('fps', 30))

    master_rel = film.get('masterAudio', 'audio/voiceover.wav')
    src = root / 'public' / master_rel
    if not src.is_file():
        raise FileNotFoundError(f'找不到主音轨 {src}，请先运行 audio.py 生成配音。')

    beat_starts: dict[int, int] = {}
    cursor = 0
    for ch in film['chapters']:
        for beat in ch['beats']:
            beat_id = int(beat.get('id', len(beat_starts) + 1))
            start_frame = int(beat.get('startFrame', cursor))
            beat_starts[beat_id] = start_frame
            cursor = start_frame + int(beat['frames'])

    with wave.open(str(src), 'rb') as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f'主音轨必须为单声道 16-bit WAV：{src}')
        rate = w.getframerate()
        voice = array.array('h')
        voice.frombytes(w.readframes(w.getnframes()))

    library = make_cues(rate)
    mixed = [float(x) for x in voice]
    events = []
    for event in plan.get('events', []):
        beat_id = int(event['beatId'])
        if beat_id not in beat_starts:
            raise ValueError(f'sound-plan.json 中的 beatId={beat_id} 不存在于 src/film.json。')
        sound_name = event['sound']
        if sound_name not in library:
            raise ValueError(f'未知提示音 {sound_name}，可选：{", ".join(sorted(library))}')
        frame = beat_starts[beat_id] + int(event.get('offsetFrames', 0))
        if frame < 0:
            raise ValueError(f'事件帧号不能小于 0：{event}')
        offset = round(frame / fps * rate)
        peak_dbfs = float(event.get('peakDbfs', -33))
        gain = (10 ** (peak_dbfs / 20)) * 32767
        sound = library[sound_name]
        for i, sample in enumerate(sound):
            if offset + i < len(mixed):
                mixed[offset + i] += sample * gain
        events.append({**event, 'frame': frame, 'durationSec': round(len(sound) / rate, 4)})

    peak = max((abs(x) for x in mixed), default=0.0)
    if peak >= 32767:
        raise RuntimeError(f'混音发生削波（peak={peak:.1f} >= 32767），请调低相关事件的 peakDbfs。')

    output = root / 'public/audio/voiceover-with-effects.wav'
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(array.array('h', (round(x) for x in mixed)).tobytes())

    record = {
        'audio': 'audio/voiceover-with-effects.wav',
        'source': master_rel,
        'planSha256': hashlib.sha256(plan_path.read_bytes()).hexdigest() if plan_path.is_file() else '',
        'sourceSha256': hashlib.sha256(src.read_bytes()).hexdigest(),
        'outputSha256': hashlib.sha256(output.read_bytes()).hexdigest(),
        'events': events,
        'peakDbfs': round(20 * math.log10(peak / 32767), 2) if peak > 0 else -120.0,
        'sampleCount': len(mixed),
    }
    (root / 'src/sound-mix.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=Path.cwd(), help='视频工程目录（默认当前目录）')
    parser.add_argument('--list', action='store_true', help='列出所有内置提示音')
    parser.add_argument('--export-samples', type=Path, help='导出内置提示音试听 WAV 到指定目录')
    args = parser.parse_args()
    if args.list:
        for k, desc in DESCRIPTIONS.items():
            print(f'{k:14s}  {desc}')
    elif args.export_samples:
        export_samples(args.export_samples)
    else:
        print(json.dumps(mix_project(args.project), ensure_ascii=False))
