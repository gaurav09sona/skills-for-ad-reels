#!/usr/bin/env python3
"""Word-level transcript of a video or audio file.

    python3 transcribe.py MEDIA OUT.json [--language en] [--model NAME]

Writes [{"w": " word", "s": start, "e": end}, ...] in seconds. Uses mlx_whisper (Apple Silicon) when it
is on PATH, otherwise the faster-whisper Python package.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile


def audio16k(src, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '16000', dst], check=True)


def with_mlx(wav, lang, model):
    out = tempfile.mkdtemp()
    cmd = ['mlx_whisper', wav, '--model', model or 'mlx-community/whisper-large-v3-turbo', '--word-timestamps', 'True',
           '--output-format', 'json', '--output-dir', out]
    if lang:
        cmd += ['--language', lang]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    d = json.load(open(os.path.join(out, os.path.splitext(os.path.basename(wav))[0] + '.json')))
    shutil.rmtree(out, ignore_errors=True)
    return [{'w': w['word'], 's': w['start'], 'e': w['end']} for s in d['segments'] for w in s.get('words', [])]


def with_faster_whisper(wav, lang, model):
    from faster_whisper import WhisperModel
    m = WhisperModel(model or 'medium', compute_type='int8')
    segs, _ = m.transcribe(wav, language=lang, word_timestamps=True, vad_filter=False)
    return [{'w': w.word, 's': w.start, 'e': w.end} for s in segs for w in (s.words or [])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('media'); ap.add_argument('out')
    ap.add_argument('--language', default='en'); ap.add_argument('--model')
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, 'audio16k.wav')
    audio16k(a.media, wav)
    if shutil.which('mlx_whisper'):
        words = with_mlx(wav, a.language, a.model)
    else:
        try:
            words = with_faster_whisper(wav, a.language, a.model)
        except ImportError:
            sys.exit('Need mlx_whisper on PATH or `pip install faster-whisper`.')
    shutil.rmtree(tmp, ignore_errors=True)
    words = [{'w': w['w'], 's': round(w['s'], 3), 'e': round(max(w['e'], w['s'] + 0.02), 3)} for w in words if w['w'].strip()]
    json.dump(words, open(a.out, 'w'), indent=0)
    print(f'{len(words)} words -> {a.out}')


if __name__ == '__main__':
    main()
