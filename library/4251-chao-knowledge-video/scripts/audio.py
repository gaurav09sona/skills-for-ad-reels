"""Align a project's beats to supplied recordings or BYOK Volcengine TTS, and build a frame-exact master WAV."""
from __future__ import annotations

import argparse
import array
import base64
import hashlib
import json
import math
import os
import shutil
import subprocess
import urllib.request
import uuid
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

SAMPLE_RATE = 48000
DEFAULT_FPS = 30
AUDIO_EXTS = ('.wav', '.mp3', '.m4a', '.aiff', '.flac')


def volc_tts(text: str, target: Path, speaker: str, resource: str, model: str, speech_rate: int = 0) -> None:
    key = os.environ.get('VOLC_TTS_API_KEY')
    if not key:
        raise ValueError('未检测到环境变量 VOLC_TTS_API_KEY，请先配置自己的火山语音 API Key。')
    if not speaker or not resource or not model:
        raise ValueError('火山 TTS 需要同时提供 --volc-speaker、--volc-resource 与 --volc-model。')
    body = {
        'user': {'uid': 'chao-knowledge-video'},
        'event': 100,
        'namespace': 'BidirectionalTTS',
        'req_params': {
            'text': text,
            'speaker': speaker,
            'model': model,
            'audio_params': {
                'format': 'mp3',
                'sample_rate': 24000,
                'speech_rate': speech_rate,
            },
        },
    }
    req = urllib.request.Request(
        'https://openspeech.bytedance.com/api/v3/tts/unidirectional/sse',
        data=json.dumps(body).encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            'X-Api-Key': key,
            'X-Api-Resource-Id': resource,
            'X-Api-Connect-Id': str(uuid.uuid4()),
        },
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=90) as response, target.open('wb') as output:
        for line in response:
            if line.startswith(b'data:'):
                chunk = json.loads(line[5:])
                if chunk.get('code', 0) not in (0, 20000000):
                    raise RuntimeError(f"火山语音服务返回错误码 {chunk['code']}：{chunk.get('message', '')}")
                if isinstance(chunk.get('data'), str):
                    output.write(base64.b64decode(chunk['data']))
    if not target.stat().st_size:
        raise ValueError('火山语音服务未返回音频数据。')


def ensure_beat_ids(film: dict) -> list[dict]:
    beats = []
    next_id = 1
    for ch in film['chapters']:
        for beat in ch['beats']:
            if 'id' not in beat:
                beat['id'] = next_id
            next_id = max(next_id + 1, int(beat['id']) + 1)
            beats.append(beat)
    return beats


def read_pcm16_mono(wav_path: Path) -> array.array:
    with wave.open(str(wav_path), 'rb') as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() != SAMPLE_RATE:
            raise ValueError(f'音频格式不符合 48kHz 单声道 16-bit PCM：{wav_path}')
        pcm = array.array('h')
        pcm.frombytes(w.readframes(w.getnframes()))
        return pcm


def run(
    project: Path,
    recordings: Path | None,
    speaker: str | None,
    resource: str | None,
    model: str | None,
    speech_rate: int,
    only: set[int] | None,
) -> None:
    project = Path(project).resolve()
    timeline = project / 'src/film.json'
    film = json.loads(timeline.read_text(encoding='utf-8'))
    fps = int(film.get('fps', DEFAULT_FPS))
    film['fps'] = fps
    beats = ensure_beat_ids(film)

    for cmd in ('ffmpeg', 'ffprobe'):
        if not shutil.which(cmd):
            raise SystemExit(f'找不到 {cmd}，请先安装 FFmpeg。')

    media = project / 'public/audio'
    media.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=media) as tmp:
        temp = Path(tmp)
        pending_files: list[tuple[Path, Path]] = []
        master_samples = array.array('h')
        samples_per_frame = SAMPLE_RATE // fps
        cursor = 0

        for idx, beat in enumerate(beats, 1):
            beat_id = int(beat['id'])
            stem = f'{beat_id:03d}'
            should_process = (only is None) or (beat_id in only)

            if should_process:
                spoken = (beat.get('ttsText') or beat['text']).strip()
                if speaker:
                    src = temp / f'{stem}.mp3'
                    volc_tts(spoken, src, speaker, resource or '', model or '', speech_rate)
                else:
                    assert recordings is not None
                    matches = [p for p in Path(recordings).glob(stem + '.*') if p.suffix.lower() in AUDIO_EXTS]
                    if len(matches) != 1:
                        raise ValueError(f'目录 {recordings} 中序号 {stem} 需要且只需要一份音频文件。')
                    src = matches[0]
                wave_path = temp / f'{stem}-voice.wav'
                subprocess.run(
                    ['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vn', '-ac', '1', '-ar', str(SAMPLE_RATE), str(wave_path)],
                    check=True,
                )
                secs = float(
                    subprocess.check_output(
                        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(wave_path)],
                        text=True,
                    ).strip()
                )
                digest = hashlib.sha256(wave_path.read_bytes()).hexdigest()[:12]
                name = f'{stem}-{digest}.wav'
                final_temp = temp / name
                wave_path.rename(final_temp)
                pending_files.append((final_temp, media / name))
                frames = max(1, math.ceil(secs * fps))
                beat['audio'] = f'audio/{name}'
                beat['frames'] = frames
                pcm = read_pcm16_mono(final_temp)
            else:
                existing_rel = beat.get('audio')
                if not existing_rel or not (project / 'public' / existing_rel).is_file():
                    raise ValueError(f'Beat {beat_id} 缺少已有音频，无法使用 --only 跳过。')
                pcm = read_pcm16_mono(project / 'public' / existing_rel)
                frames = max(1, int(beat['frames']))

            target_samples = frames * samples_per_frame
            if len(pcm) < target_samples:
                pcm.extend([0] * (target_samples - len(pcm)))
            else:
                pcm = pcm[:target_samples]
            master_samples.extend(pcm)

            beat['startFrame'] = cursor
            cursor += frames
            beat['endFrame'] = cursor

        master_temp = temp / 'voiceover.wav'
        with wave.open(str(master_temp), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            w.writeframes(master_samples.tobytes())

        master_sha = hashlib.sha256(master_temp.read_bytes()).hexdigest()
        film['masterAudio'] = 'audio/voiceover.wav'
        film['masterAudioSha256'] = master_sha

        new_plan = temp / 'film.json'
        new_plan.write_text(json.dumps(film, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

        for src_file, dst_file in pending_files:
            src_file.replace(dst_file)
        master_temp.replace(media / 'voiceover.wav')
        new_plan.replace(timeline)

    print(
        json.dumps(
            {
                'beats': len(beats),
                'totalFrames': cursor,
                'durationSec': round(cursor / fps, 3),
                'masterAudio': 'public/audio/voiceover.wav',
                'masterAudioSha256': master_sha[:12],
            },
            ensure_ascii=False,
        )
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=Path.cwd(), help='视频工程目录（默认当前目录）')
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument('--recordings', type=Path, help='逐句录音目录（按 001.wav / 002.mp3 命名）')
    options.add_argument('--volc-speaker', help='火山 TTS 音色 ID（需自行配置 VOLC_TTS_API_KEY）')
    parser.add_argument('--volc-resource', default=os.environ.get('VOLC_TTS_RESOURCE'), help='火山 TTS 资源 ID')
    parser.add_argument('--volc-model', default=os.environ.get('VOLC_TTS_MODEL'), help='火山 TTS 模型名')
    parser.add_argument('--speech-rate', type=int, default=0, help='火山 TTS 语速参数（默认 0）')
    parser.add_argument('--only', type=int, nargs='+', help='只重合成指定 beat ID，其余复用已有音频')
    args = parser.parse_args()
    run(
        args.project,
        args.recordings,
        args.volc_speaker,
        args.volc_resource,
        args.volc_model,
        args.speech_rate,
        set(args.only) if args.only else None,
    )
