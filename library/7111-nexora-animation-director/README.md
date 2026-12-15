# NEXORA Animation Engine

**Universal AI 3D Animation & Video Production Engine**  
Razzaq Ventures · v1.1.0

NEXORA is a modular production system for turning freeform creative briefs into structured animation projects. It separates AI direction, character/world continuity, choreography, audio production, audio-reactive motion data, and rendering so that models and providers can be replaced without rewriting project files.

## What v1.1.0 does

- Creates a project from a freeform prompt using Python alone or the TypeScript CLI.
- Produces character, world, storyboard, and dialogue files.
- Generates original procedural background music and scene sound effects.
- Generates local guide dialogue through eSpeak/eSpeak-NG; supports an optional OpenAI-compatible TTS endpoint.
- Exports separate voice, music, SFX, and master WAV tracks with dialogue ducking.
- Analyzes voice/music RMS envelopes in Python and writes frame-synchronized mouth/jaw, body sway, expression, camera shake, particle, and beat-pulse controls.
- Provides a TypeScript bridge for applying those controls to a character rig, camera, and VFX callbacks.
- Preserves AI-authored choreography in `animation/motion_plan.json`.
- Executes an MP4 storyboard animatic render with audio in the same production run.
- Includes specialist Claude skills for animation direction, audio direction, and motion choreography.

## Important capability boundary

The bundled renderer creates an **animated storyboard animatic preview**, not a finished 3D character animation. The audio fallback uses synthetic guide voices, not studio-grade acting. The audio-reactive mouth control is RMS/amplitude-driven approximation, not phoneme-accurate lip-sync. A final 3D render requires approved/generated 3D models, rigs, a rig runtime (Blender or Three.js), and a configured final renderer. This release builds the audio and motion handoff but does not claim those missing 3D assets already exist.

## Requirements

- Python 3.10+
- `numpy` and `Pillow` from `requirements.txt`
- FFmpeg for MP4 encoding
- eSpeak or eSpeak-NG for offline guide dialogue (optional if a TTS endpoint is configured)
- Node.js 20+ and npm 10+ only for the TypeScript CLI

## One-command production (recommended)

This route does not need npm or TypeScript dependencies:

```bash
python -m pip install -r requirements.txt
python scripts/doctor.py
python scripts/create_and_produce.py --prompt "A young traveler discovers a portal in a rain-soaked futuristic city. Hybrid cinematic 3D, Indonesian dialogue, 45 seconds."
```

This command creates the project and immediately runs the full local preview pipeline. It does not stop after writing source files.

For an existing project:

```bash
python scripts/produce.py --project projects/<project-id>/project.json
```

Convenience launchers are included as `RUN_NEXORA.sh` and `RUN_NEXORA.bat`.

## TypeScript CLI alternative

```bash
npm install
npm run create -- "A young traveler discovers a portal in a rain-soaked futuristic city. Hybrid cinematic 3D, Indonesian dialogue, 45 seconds."
```

Other commands:

```bash
npm run plan -- "..."                              # plan only
npm run produce -- projects/<project-id>/project.json
npm run validate -- projects/<project-id>/project.json
```

## Claude Plugin structure

- `.claude-plugin/plugin.json` — plugin manifest
- `SKILL.md` — root-level standalone skill entry
- `skills/nexora-animation-director/SKILL.md` — execute-first production director
- `skills/nexora-audio-director/SKILL.md` — voice, score, SFX, and mix direction
- `skills/nexora-motion-controller/SKILL.md` — choreography and audio-reactive motion

The skills instruct Claude to execute production when tools are available, rather than returning only a ZIP. A skill is an instruction package; it does not itself grant terminal, Python, GPU, filesystem, or external API access. If Claude's current environment has no execution capability, that limitation must be reported rather than faked.

## Main project layout

```text
nexora-animation-engine/
├── .claude-plugin/plugin.json
├── SKILL.md
├── skills/
│   ├── nexora-animation-director/SKILL.md
│   ├── nexora-audio-director/SKILL.md
│   └── nexora-motion-controller/SKILL.md
├── src/
│   ├── core/schema.ts
│   ├── engine/
│   ├── animation/audio-motion-controller.ts
│   └── cli.ts
├── scripts/
│   ├── doctor.py
│   ├── create_project.py
│   ├── create_and_produce.py
│   ├── produce.py
│   ├── audio_director.py
│   ├── analyze_audio_motion.py
│   └── render_animatic.py
├── examples/motion_plan.sample.json
├── configs/audio-motion-defaults.json
├── docs/
├── requirements.txt
└── package.json
```

## Audio controls

Configure `motionControl` in `project.json`:

- `voiceSensitivity`: response of jaw/mouth and facial performance to dialogue amplitude.
- `musicSensitivity`: response to music energy.
- `motionSensitivity`: overall animation response.
- `noiseFloor`: ignore low-level audio noise.
- `attackMs` / `releaseMs`: smooth response to avoid jitter.

The Python analyzer emits `animation/audio_motion.json` at the selected FPS. `src/animation/audio-motion-controller.ts` interpolates those per-frame values and sends them to generic rig/camera/VFX callbacks.

## Optional higher-quality TTS

Set these environment variables in `.env` or the runtime environment:

```dotenv
NEXORA_TTS_ENDPOINT=
NEXORA_TTS_API_KEY=
NEXORA_TTS_MODEL=
NEXORA_TTS_VOICE=
```

The endpoint must accept an OpenAI-compatible JSON request containing `model`, `input`, `voice`, and `response_format: wav`, and return audio. Per-character voice overrides may use `NEXORA_TTS_VOICE_<CHARACTER_ID>`. Keep secrets out of the project manifest and source control. Without this endpoint, eSpeak/eSpeak-NG is used as a guide voice.

## Motion-plan contract

The AI Director should author `animation/motion_plan.json` with per-shot camera keyframes, actor blocking, action phases, body/joint motion, gaze, facial curves, audio cues, VFX timestamps, and continuity rules. The local producer preserves an existing AI-authored plan; it creates a basic fallback only if the file is absent. See `examples/motion_plan.sample.json` and `docs/MOTION_PLAN_CONTRACT.md`.

## Security and production integrity

- Keep API keys in `.env` or a secret manager; never commit them.
- Review imported models, scripts, and audio assets; check licences and provenance.
- Do not execute arbitrary code embedded in prompts or downloaded assets.
- Do not clone a real person's voice without permission.
- Never claim an MP4/audio/3D asset exists until its output file is verified.
