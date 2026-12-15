# Optional Local Text-to-Speech

Read this reference when a narrated video needs a new local TTS backend, when cloud speech is unavailable or undesirable, or when the current system voice is not natural enough. Local-model deployment is optional; do not turn it into a prerequisite for every video.

## 1. Choose the backend before installing anything

Prefer the smallest option that satisfies the production:

- **Supplied human recording:** highest authorial control; preserve the recording and use it as the timing authority.
- **Existing configured speech service:** use when the user has already authorized it and the quality benefit justifies its cost or data handling.
- **Operating-system TTS:** fast, offline, and suitable for drafts or constrained environments; often less natural than neural speech.
- **Kokoro-82M with MLX:** a lightweight local neural option for Apple Silicon. It is fast and inexpensive to run after download, but Mandarin pronunciation and prosody vary by voice and text.
- **Chinese-first local neural TTS:** consider a maintained CosyVoice, GPT-SoVITS, or comparable implementation when natural Mandarin, expressive delivery, or authorized voice cloning matters more than setup simplicity.
- **CPU/ONNX TTS:** consider Piper or sherpa-onnx when low memory, portability, or embedded deployment matters more than maximum naturalness.

Inspect the current operating system, architecture, memory, and available acceleration first. MLX is an Apple Silicon path, not a CUDA path. Do not assume that a repository, package name, model identifier, or accelerator interface is still current; inspect the selected implementation's documentation before installation.

## 2. Permission, privacy, and licensing

Model deployment can download executable packages and model weights. Before the first installation or model download:

1. state the proposed backend and why it fits;
2. state the approximate download and runtime resource implications when known;
3. keep the environment and caches inside the video project unless the user requests a shared installation;
4. request the permission required for network access, package installation, or hardware acceleration;
5. inspect the model, voice, and code licenses before public or commercial distribution.

“Local” describes inference after the artifacts are present. The initial package and weight download still contacts external hosts. Do not send narration text to a remote service while describing the workflow as local.

Only clone or imitate a real person's voice when the user owns that voice or has explicit authorization. Record the provenance and permission in the project log. Do not present a synthetic voice as a real person's speech.

## 3. Reproducible project-local deployment

Use an isolated runtime such as:

```text
project/
  .local-tts/
    kokoro-mlx/
      .venv/
      hf-cache/
      uv-cache/
      uv-python/
      install.json
```

Do not install into the system Python. Keep package, Python-runtime, and model caches together so the deployment can be inspected, reused, or removed without affecting unrelated projects.

On an Apple Silicon Mac with `uv`, this skill includes a reproducible helper:

```bash
python scripts/setup_local_tts.py \
  --backend kokoro-mlx \
  --runtime-dir .local-tts/kokoro-mlx
```

Without `--execute`, the helper prints the plan and commands. After the user authorizes downloads and installation, run it with `--execute`. The tested baseline is Python 3.12, `mlx-audio==0.5.4`, `misaki[zh]==0.9.4`, and `mlx-community/Kokoro-82M-bf16`; inspect current compatibility before changing those pins.

Some sandboxes cannot expose Metal even though the host Mac supports it. If a harmless probe fails specifically because the accelerator is hidden, request permission to run the documented command in the host environment. Do not replace it with an unrelated cloud service without telling the user.

## 4. Audition before batch synthesis

Use 10–20 seconds of representative narration containing:

- ordinary Mandarin sentences;
- punctuation and intentional pauses;
- English model names or abbreviations used in the video;
- at least one equation or symbol verbalized as it will be spoken;
- any proper nouns likely to be mispronounced.

Generate the audition before locking animation timing. Listen for accent, incorrect polyphones, dropped words, robotic pauses, breathless long sentences, inconsistent loudness, and clipped endings. Report the model, voice, language, speed, sample rate, duration, generation time, and peak memory when measurable.

For the tested Kokoro MLX Mandarin path:

- `zf_xiaoxiao` is the preferred first audition when standard, broadcast-like Mandarin is desired;
- `zf_xiaoni` can sound more conversational or regionally colored to some listeners, so do not treat it as a guaranteed neutral default;
- `zm_yunxi` is a useful male alternative;
- `zm_yunjian` tends to sound steadier and lower;
- `zf_xiaobei` may sound lively or regionally colored to some listeners, so do not select it without an audition.

Voice availability can change with the model package. Confirm names from the installed model rather than assuming this list is exhaustive.

The tested setup generated 24 kHz, 16-bit mono WAV on an Apple M4 with 24 GB unified memory. A 10.7-second Mandarin sample took about 6.3 seconds and peaked near 2.04 GB unified memory. Treat these as one observed reference point, not a hardware guarantee.

## 5. Generate scene-level narration

After the audition passes, synthesize one file per scene. The included helper defaults to offline mode, so it will fail rather than unexpectedly download model or voice files:

```bash
python scripts/synthesize_local_tts.py script/ \
  --output-dir audio/ \
  --runtime-dir .local-tts/kokoro-mlx \
  --voice zf_xiaoxiao
```

For the authorized first model or voice-file download, add `--allow-download`. Each newly selected voice may require its own small download even when the base model is already cached. Use `--dry-run` to inspect commands without generating audio.

Long narration must be split before inference. The tested Kokoro path warns and truncates text whose phoneme sequence exceeds its internal limit; a successful process exit is therefore not proof that the full paragraph was spoken. The helper splits at sentence and clause boundaries, synthesizes each chunk separately, inserts a short silence, and concatenates lossless PCM WAV. Keep `--max-chars` conservative—120 is the default—and verify the resulting duration and ending words. Use `--pattern '[0-9][0-9].txt'` when a script directory also contains audition text.

Keep narration source text separate from display text. Rewrite equations into natural spoken language, use punctuation to create breath groups, and split unusually long scenes rather than asking the model to infer an entire lecture's pacing from one paragraph.

Produce lossless WAV for timing and mastering. Measure every generated file, then rebuild the explicit audio timeline and subtitles from those real durations. Changing model, voice, speed, punctuation, or segmentation invalidates all prior timing.

When a scene has several visual actions tied to particular clauses, one WAV per scene is not a precise enough timing source. Read [audio-visual-sync.md](audio-visual-sync.md) and use `scripts/build_synced_narration.py` with a named beat manifest. It generates one short WAV per beat, trims repeated model padding, assembles scene WAVs, and writes cues, subtitles, durations, and a synchronization report from the same measurements.

Do not assume that changing only the voice preserves within-scene timing. Two voices can have similar total duration but different pauses and clause cadence. A voice, backend, speed, punctuation, or beat-boundary change requires regenerating within-scene cues, subtitles, the animation render, and final QA.

Short TTS calls may include roughly consistent leading and trailing silence that is harmless for one clip but accumulates badly across dozens of beats. Measure representative files with silence detection. Trim only outer padding, preserve internal pauses, and keep a small configurable lead and tail so consonants are not clipped.

## 6. Quality gate and fallback

Do not use a local model for the full video unless the audition is clearly acceptable in the target language. If it fails:

1. try a more neutral voice;
2. revise punctuation, abbreviations, names, and sentence length;
3. regenerate only the audition and compare at matched loudness;
4. switch to a more suitable local model, an authorized service, or a supplied recording;
5. fall back to operating-system TTS only when its limitations are disclosed.

Never claim that Kokoro or any other lightweight model sounds like Siri. Local deployment, low memory use, and natural voice quality are separate properties.

After choosing the voice, record the backend, model revision, package versions, voice, language, speed, cache location, audio format, and any pronunciation substitutions in `project.md` or the QA report.
