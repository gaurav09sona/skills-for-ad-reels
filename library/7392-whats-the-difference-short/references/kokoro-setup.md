# Kokoro setup

Use Python 3.10-3.12. Keep Kokoro in a project-local virtual environment.

## macOS and Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-kokoro.txt
```

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements-kokoro.txt
```

## Generate narration

```bash
python scripts/generate_voiceover.py \
  --input public/videos/<video-id>/narration.txt \
  --output public/videos/<video-id>/audio/voiceover.wav \
  --voice af_bella --lang a --speed 1.08 --pause-ms 90
```

The script writes a peak-normalized 24 kHz WAV, `voiceover.json` timing metadata, and `captions.json` in Remotion Caption format. The first execution downloads `hexgrad/Kokoro-82M` to the normal Hugging Face cache.

Keep one narration chunk per line. The timeline synchronizer expects the number of chunks to equal the number of scenes.
