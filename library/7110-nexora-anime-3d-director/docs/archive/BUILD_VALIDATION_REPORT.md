# NEXORA v1.6.0 build validation report

## Checks executed in the build environment

- Python syntax compilation for all `scripts/*.py`: passed.
- JavaScript syntax checks for `web/*.js` and `scripts/render_3d.mjs`: passed.
- Bash syntax checks for Linux setup and launch scripts: passed.
- JSON parsing for package metadata, configs and sample plans: passed.
- Root-level Claude Skill structure: `SKILL.md` present; single-Skill ZIP contains no `.claude-plugin` manifest and requires no `.env` for normal local Zero-Asset setup.
- Offline regression test `python scripts/self_test.py --duration 18 --language id-ID`: passed.

## Prompt-only Zero-Asset test

An 18-second Indonesian sword-fight project was generated without uploaded voice, music, character model, or motion clip:

- 6 scenes / 2 characters / 24 authored combat beats.
- Combat motion validation: 0 errors / 0 warnings.
- 3 synthesized dialogue lines using eSpeak guide fallback.
- Original procedural score, ambience, and SFX stems generated.
- Music-to-dialogue RMS ratio: -6.0 dB.
- SFX-to-dialogue RMS ratio: -8.71 dB.
- 41 transcript-derived viseme events generated with the renderer's complete labels (`AA`, `EE`, `EH`, `OH`, `OO`, `MBP`, `FV`, `DENTAL`, `REST`).
- 540 frame-aligned audio/motion controls at 30 FPS; 165 frames had an active speaker assignment.
- Maximum mouth-open control: 0.7081.

## Combat-duration regression tests

The sword-fight motion generator and validator were run at three project durations:

| Duration | Shots | Combat beats | Errors | Warnings |
|---:|---:|---:|---:|---:|
| 18 seconds | 6 | 24 | 0 | 0 |
| 45 seconds | 6 | 25 | 0 | 0 |
| 90 seconds | 6 | 27 | 0 | 0 |

The generator clamps beat timing within each shot and adds a timed defender reaction when an authored attack otherwise has no nearby block, dodge, parry, hit-reaction or knockback event.

## Uploaded media (Hybrid Asset) test

- Imported voiceover was detected as `uploaded-voiceover` and was not time-stretched.
- Uploaded BGM was selected as `uploaded-music`, replacing the generated score.
- Mix report confirmed -6.0 dB music-to-voice ratio.
- Master audio WAV was created and was non-empty.

## Runtime and full-render status

- Node.js 22.16.0, Python 3.13.5, FFmpeg/ffprobe, NumPy, Pillow and eSpeak were available.
- Three.js, Playwright and VRM packages were not installed in the build environment.
- `npm install --no-audit --no-fund` timed out in this environment; therefore the full Three.js/Chromium frame-render and final 3D MP4 pipeline was **not executed or verified here**.
- Runtime setup script is included to install pinned dependencies and Chromium on a network-enabled Node.js 22+ machine. Run `python scripts/doctor.py` after setup to check readiness.

## Important quality boundary

The procedural character factory is a basic anime-inspired 3D preview rig, not a studio-sculpted anime model or motion-capture library. VRM/VRMA assets enable higher-quality character and animation paths when available. Transcript-derived visemes are approximate; phoneme-level lip-sync needs provider timestamps or a suitable aligner and compatible facial blendshapes. eSpeak output is guide speech, not natural Indonesian voice acting. The official upstream Piper voice catalog currently does not list Indonesian; use a supplied recording, an authorized TTS connector, or a separately reviewed Indonesian model for natural Indonesian dialogue.
