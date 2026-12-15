# NEXORA v1.9.0 release audit

Release date: 2026-11-29

## Consolidation and preservation

The active runtime is the consolidated v1.8 production source, promoted as release v1.9.0 after a source and packaging audit. The original v1.0 TypeScript planner/schema/store/CLI and v1.1 TypeScript audio-motion controller + Python animatic renderer are preserved under `archive/legacy-typescript-foundation/`; they are not represented as the active renderer. All nine previously distributed NEXORA ZIP releases are stored byte-for-byte under `archive/historical-releases/`. Available intermediate README/SKILL/preview snapshots are retained under `archive/intermediate-workspaces/` and are clearly marked as partial snapshots, not full source versions.

The eight user-provided reference files are preserved byte-for-byte inside `archive/original-reference-inputs/NEXORA-Reference-Inputs-Original.zip`. Their `PROVENANCE.json` records original filenames, byte sizes and SHA-256 checksums. All eight entries were compared against their original uploaded files and passed size + hash verification. The reference kit/skills are preserved as source material, not copied into NEXORA's active engine or relicensed.

## Checks executed in the build environment

- Release audit script: **15/15 checks passed**.
- Python source compile: 26 scripts passed `compileall`.
- JavaScript/MJS: all `web/*.js` and `scripts/*.mjs` passed `node --check`.
- Shell: setup script, optional installer and launcher passed `bash -n`.
- JSON: all 10 current-source JSON files parsed successfully.
- Historical releases: all nine archived release ZIPs passed `ZipFile.testzip()`.
- Original reference archive: all eight supplied source files matched original byte size and SHA-256.
- `python scripts/self_test.py --duration 18 --language id-ID`: passed. Six scenes, two characters, 24 combat beats, three eSpeak guide-dialogue lines, 41 viseme events, 540 audio/motion frames, 165 active-speaker frames; measured music-to-guide-voice ratio -6 dB.
- Combat motion-plan tests at 18, 45 and 90 seconds: passed in the v1.8 validation report with zero errors/warnings.
- User-provided `motion_plan (1).json` validated against a matching 45-second project: passed, 10 shots, 10 actor entries, zero errors and zero warnings.
- Audio Director generated a 45-second 4-line guide-dialogue track, score and SFX: passed. Music/voice measured -5.99 dB; SFX/voice -8.85 dB.
- DaVinci FCPXML export: succeeded. XML parsed with root element `fcpxml`; references the MP4 and separate voice/music/SFX WAV stems.
- CLI help for project production, Whisper, MediaPipe, Runway, OpenAI Images, DaVinci FCPXML and QC tools: passed.
- Root Skill and nested director Skill contents are byte-identical. ZIP layout and archive integrity were checked before release.

## Not executed in this build environment

- Full browser-based Three.js/VRM/Chromium rendering. The Node runtime dependencies were pinned in `package.json`, but npm registry access timed out and the full runtime was not installed here.
- Whisper ASR, Rhubarb analysis, MediaPipe model inference, Piper neural voice rendering, external Runway/OpenAI API calls and DaVinci Resolve application import.

Their source adapters and setup instructions are included, but availability depends on the target host, model files, network, API credits and credentials. The bundle does not claim those optional integrations were executed here.

## Capability truth labels

- eSpeak: synthetic guide voice, not human/natural Indonesian voice acting.
- Rhubarb: timed mouth-shape cues, not guaranteed phoneme-perfect alignment.
- Whisper: ASR/transcription, not speaker diarization or phoneme alignment.
- MediaPipe Pose: landmarks and approximate retargeting, not a complete professional mocap solve.
- Runway video: generated footage/plate, not automatically a rigged skeletal 3D animation.
- OpenAI Images: image assets, not editable 3D meshes.
- DaVinci: FCPXML handoff, not GUI automation.
- Procedural avatar: preview fallback, not a studio-authored anime character.

## Release editions

- `NEXORA-Claude-Skill-v1.9.0.zip`: compact single-Skill upload package, root `SKILL.md`.
- `NEXORA-Complete-Source-Archive-v1.9.0.zip`: full preservation archive including historical ZIPs, original reference archive, intermediate snapshots and design/demo assets.
- Each archive carries a per-file `RELEASE_FILE_MANIFEST.json`; a sidecar SHA-256 file verifies the complete ZIP itself.
