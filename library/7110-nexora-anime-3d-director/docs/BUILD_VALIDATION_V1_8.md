# NEXORA v1.8.0 build and integration validation

## Validation environment

- Python 3.13.5
- Node.js 22.16.0 / npm 10.9.2
- FFmpeg 7.1.5 / ffprobe 7.1.5
- Chromium 144
- NumPy and Pillow available

## Checks passed

- Python compileall for the production scripts.
- JavaScript syntax checks for `web/main.js`, `web/cinematic-camera.js`, `web/phoneme-viseme.js`, `web/motion.js`, `scripts/render_3d.mjs` and `scripts/render_args.mjs`.
- Shell syntax checks for the Linux runtime setup, optional-tool installer and launcher.
- CLI help checks for the Whisper, MediaPipe, DaVinci FCPXML, Runway and OpenAI image adapters.
- NEXORA self-test: 18-second zero-asset sword-fight project, 6 shots, 2 characters, 24 combat beats, 3 dialogue lines, 41 viseme events and 540 audio/motion frames.
- Combat validation at 18, 45 and 90 seconds: passed with zero errors and zero warnings.
- Speaker-ownership unit checks: explicit speaker, non-speaker, unknown-speaker sentinel, active-speaker frames, single-character fallback and designated-speaker fallback all passed.
- FCPXML export: XML parses successfully and references separate dialogue, music and SFX stems.
- Automatic QC on a moving test video: passed with zero issues and zero warnings.
- Standard media QA: passed; one expected warning identified eSpeak as guide speech, not natural production voice.
- ZIP integrity and single-Skill layout: root `SKILL.md` present, no `.claude-plugin/plugin.json`, no `.env`, no model weights, no `node_modules`, no generated renders.

## Runtime capability status in this build environment

`python scripts/doctor.py` reports:

- Available: Node 22, npm, Chromium, FFmpeg/ffprobe, NumPy, Pillow, OpenCV, eSpeak.
- Not installed in this environment: Three.js packages, Playwright package, VRM packages, Whisper, Rhubarb, MediaPipe, Piper voice models and DaVinci Resolve.
- No Runway or OpenAI API credentials were configured.

Therefore the complete Three.js/VRM/Chromium render, Whisper transcription, Rhubarb analysis, MediaPipe motion capture, external image/video generation and Resolve application import were **not executed in this build environment**. Their adapters, setup instructions and capability checks are included, but each must be installed/connected before use. The FCPXML file export itself was executed and validated.

## Important limitations

- Whisper is speech recognition; it does not identify dialogue speakers by itself and it is not a phoneme-level aligner.
- Rhubarb returns mouth-shape cues, not guaranteed phoneme-perfect lip-sync.
- MediaPipe Pose Landmarker provides body landmarks, not a production-grade full-body motion-capture solve.
- Runway-generated video is footage/plate, not a rigged skeletal 3D animation clip.
- OpenAI image generation returns images, not editable 3D models.
- DaVinci support exports an FCPXML handoff. It does not automate Resolve's GUI or confirm project import on this machine.
- The procedural character rig is a preview fallback. High-quality anime output requires suitable VRM/GLB models, expressions, rigging and authored VRMA/motion assets.

## v1.8.0 automation additions

- Uploaded voiceover without captions now triggers an on-demand local Whisper install attempt before ASR. If installation is blocked, the pipeline reports the failure and does not invent transcript/speaker information.
- Supplying `--reference-video` triggers on-demand MediaPipe dependency/model setup (Linux/macOS path) and pose extraction. Repeat `--mocap-character` in detected pose order to map the first/second bodies. The lightweight retargeter is approximate; it is not a marker-based mocap system.
- Each retargeted character receives a separate mocap report, and final production metadata references available transcript and mocap artifacts.
- Updated the OpenAI image adapter default to the documented `gpt-image-2.6-flare` model. This provider path remains optional and account-billed.
- The FCPXML exporter bug found during tests was fixed: the dialogue, music and SFX asset tuples are now handled correctly.

The optional Whisper and MediaPipe auto-install paths were syntax/CLI checked but were not installed or exercised in this build environment. They require network access and local package/model downloads.

## Final regression run

- `python -m compileall -q scripts`: passed.
- `node --check` for the browser runtime/camera/viseme modules and renderer CLI: passed.
- `bash -n` for runtime setup, optional installers and launcher: passed.
- CLI help checks for production, Whisper, motion capture, Runway, OpenAI Images, FCPXML and QC adapters: passed.
- Zero-Asset regression: passed (18 seconds, 6 shots, 2 characters, 24 combat beats, 3 eSpeak guide dialogue lines, 41 viseme events, 540 frame controls).
- Combat timing: 18/45/90-second projects each passed with zero motion-plan errors and zero warnings.
- Multi-speaker ownership checks: passed; an unknown speaker ID is not counted as a mapped character and is not broadcast to all avatars.
- FCPXML export with video + dialogue/music/SFX: passed; 3 separate audio stems present and XML parses.
- Automatic QC on a moving test video: passed with zero issues and zero warnings.
- Standard QC: passed with one expected warning that eSpeak is guide speech, not natural voice acting.

The current build environment still lacks Three.js, Playwright, VRM packages, Whisper, Rhubarb, MediaPipe, Piper voice models, DaVinci Resolve and provider API credentials. The actual browser-based 3D render and external provider calls were not executed here.
