# NEXORA Anime 3D Production Engine v1.8.0

**Claude Skill + modular local production runtime**  
Razzaq Ventures

NEXORA is a prompt-directed anime/3D production workflow. Claude handles creative direction, story structure, character acting, dialogue intent, combat choreography and camera intent. Bundled scripts handle repeatable work: transcription, voice direction metadata, audio production/mixing, lip-sync analysis, motion capture extraction, rendering, external-media task calls and post-production handoff.

## v1.8.0 additions

- Whisper ASR integration for uploaded dialogue; transcript/TXT/SRT plus optional word timing. Whisper is not speaker diarization.
- Rhubarb cue workflow and a central phoneme-to-VRM-viseme mapping layer.
- Emotional Voice Direction Engine with per-line emotion, rate/pitch intent, emphasis, breath and pause metadata.
- MediaPipe Pose Landmarker video extraction and approximate retargeting to NEXORA joint keyframes.
- Runway task adapter for image, text-to-video and image-to-video generation.
- OpenAI Images API adapter using current GPT Image model default `gpt-image-2.6-flare`.
- Cinematic Camera Engine with deterministic eased keyframes, spline sampling and camera shake events.
- FCPXML export for DaVinci Resolve, with separate dialogue/music/SFX stems.
- Automatic QC for streams, duration, black frames, freeze spans, silence spans and stem levels.
- Optional integrations are not forced into the default install; large models and API secrets are never bundled into the Skill ZIP.

## Claude Skill upload

Upload the single Skill archive. `SKILL.md` is at the archive root. The ZIP does not include `.env`, provider tokens, neural model weights, `node_modules`, or DaVinci Resolve. In Claude, prefer connected MCP/provider tools; in a local runtime, provider adapters can receive secrets through a secure process environment or secret manager.

## Local runtime requirements

- Python 3.10+
- Node.js 22+
- FFmpeg and ffprobe
- Three.js 0.187, `@pixiv/three-vrm` 3.6, `@pixiv/three-vrm-animation` 3.6, Playwright 1.65.1
- Chromium installed for Playwright

Base setup:

```bash
bash scripts/setup_runtime.sh
python scripts/doctor.py
```

Optional tools:

```bash
bash scripts/install_optional_tools.sh whisper
bash scripts/install_optional_tools.sh mocap
python scripts/install_rhubarb.py
```

Whisper model weights download on first transcription. MediaPipe Pose Landmarker downloads its `.task` model during optional setup or when `--reference-video` triggers on-demand setup. Rhubarb installs from its official release when the platform binary is supported.

## Main workflows

### Zero-Asset

```bash
python scripts/create_and_produce.py --prompt "Create a 45-second hybrid anime 3D adventure with two characters, Indonesian dialogue, a cinematic score and a portal reveal." --quality preview
```

NEXORA creates story, characters, procedural world, dialogue plan, music/SFX, motion plan and render output using the available local runtime. If an unavailable provider or asset is needed, the pipeline identifies the missing capability rather than pretending it exists.

### Hybrid Asset

```bash
python scripts/create_and_produce.py \
  --prompt "Direct the uploaded voiceover as a fantasy anime scene" \
  --voiceover ./input/dialogue.wav \
  --music-file ./input/music.wav \
  --transcript ./input/dialogue.srt \
  --quality preview
```

SRT/VTT can contain speaker labels matching project character names. If there is no transcript, NEXORA attempts to install Whisper on demand and transcribe the uploaded dialogue (use `--skip-whisper` or `--no-auto-whisper-install` to opt out). Whisper does not identify speakers; multi-character dialogue needs labelled captions or an explicit speaker map. When no speaker map exists, NEXORA does not fabricate which character is speaking.

### Motion capture

Pass one reference clip to the one-command producer; map detected body order to characters with repeated `--mocap-character` flags. If MediaPipe/model files are missing, NEXORA attempts to install/download them on demand:

```bash
python scripts/create_and_produce.py --prompt "Retarget the supplied action reference to the protagonist" --reference-video ./input/mocap-reference.mp4 --mocap-character char-protagonist --mocap-character char-rival --quality preview
```

For manual control, use the lower-level tools:

```bash
python scripts/mocap_extract.py --video reference.mp4 --model models/mocap/pose_landmarker_full.task --output mocap/pose.json --sample-fps 30
python scripts/mocap_retarget.py --input mocap/pose.json --project projects/<id>/project.json --character-id char-protagonist
```

MediaPipe produces pose landmarks, not a complete professional motion-capture solve. Foot locking, hands/fingers, face and contact physics require additional solving/cleanup.

### External image/video generation

Runway adapter:

```bash
python scripts/providers/runway_client.py image --prompt "Anime fantasy forest at dawn" --output assets/forest.png --ratio 16:9
python scripts/providers/runway_client.py text-to-video --prompt "Anime warrior walks through a rainy neon street" --output assets/shot.mp4 --duration 5 --ratio 16:9
```

OpenAI Images adapter:

```bash
python scripts/providers/openai_image.py --prompt "Original anime character turnaround sheet" --output assets/character.png --model gpt-image-2.6-flare
```

These adapters require API access and may incur charges. Generated clips are footage/plates, not automatically rigged 3D skeletal animations. Save local copies because provider output URLs can expire.

### DaVinci Resolve

The production pipeline exports a FCPXML timeline with separate audio stems under `postproduction/`. Import that file into DaVinci Resolve and verify media relinking/track layout. Direct GUI control is not included.

## Honesty and quality gates

- A successful API task, a generated image/video, a local 3D render, and an exported FCPXML are distinct deliverables; report each accurately.
- Do not call eSpeak guide speech natural voice acting.
- Do not call Rhubarb mouth cues phoneme-perfect.
- Do not call MediaPipe pose extraction a finished mocap solve.
- Do not call AI-generated video a retargetable skeletal 3D clip without a conversion stage.
- Do not report final production until FFprobe verifies video and audio streams and QA finds no hard failures.

## Security

Do not place API keys, user data, private voice recordings, or restricted assets in a Skill ZIP or source-controlled project. Use secure connected providers, process environment injection or a secret manager. Preserve licensing and provenance for imported models, audio and references.
