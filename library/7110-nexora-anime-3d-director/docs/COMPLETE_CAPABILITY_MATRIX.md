# Complete capability matrix — NEXORA v1.9.0

| Feature | Bundled implementation | Runtime/dependency | Status boundary |
|---|---|---|---|
| Prompt-to-project | `scripts/create_project.py` | Python, NumPy, Pillow | Offline tested |
| Story/character/world/shot plans | project JSON + sample plans | none beyond core Python | Bundled |
| Combat planner/validator | `scripts/create_project.py`, `scripts/validate_motion_plan.py` | Python | 18/45/90s tests passed |
| Dialogue script and emotion | `scripts/emotional_voice_direction.py` | Python; expressive TTS optional | Direction metadata implemented |
| Guide voice | `scripts/audio_director.py` | eSpeak/Piper/system TTS | eSpeak tested; guide-only |
| Neural TTS | Piper and remote TTS adapter | model/connector/credentials | Optional, not guaranteed per language |
| Uploaded dialogue timing | audio schedule + Whisper | ffmpeg; Whisper optional | Whisper not installed in build host |
| ASR | `scripts/transcribe_whisper.py` | `openai-whisper`, model weights | Optional; no diarization |
| Lip cues | `scripts/lipsync_from_audio.py`, `scripts/generate_visemes.py` | Rhubarb optional; transcript fallback | Fallback tested; Rhubarb not installed |
| Viseme mapping | `web/phoneme-viseme.js` | VRM morph expressions | Mapping code bundled; asset dependent |
| Audio motion controls | `scripts/analyze_audio_motion.py` | NumPy | Offline tested |
| Music/SFX/mix | `scripts/audio_director.py`, `scripts/mix.py` | NumPy, FFmpeg | Offline tested |
| 3D scene rendering | `web/main.js`, `scripts/render_3d.mjs` | Three, Playwright, Chromium | Code bundled; full run not verified here |
| VRM model loading | Three-VRM loader path | `@pixiv/three-vrm` | Asset/dependency dependent |
| VRMA action clips | VRM Animation loader path | `@pixiv/three-vrm-animation` | Asset/dependency dependent |
| Procedural avatar/world | `web/main.js` | Three.js runtime | Preview fallback, not studio quality |
| Cinematic camera | `web/cinematic-camera.js` | Three.js | Code/syntax checked |
| Motion capture | `scripts/mocap_extract.py`, `scripts/mocap_retarget.py` | MediaPipe + model | Optional; approximate retarget |
| AI image generation | `scripts/providers/openai_image.py` | OpenAI API credential/credits | Adapter only; not called in audit |
| AI video generation | `scripts/providers/runway_client.py` | Runway API credential/credits | Adapter only; not called in audit |
| DaVinci timeline | `scripts/davinci_fcpxml.py` | FCPXML import in Resolve | Export + XML parse tested; Resolve app not tested |
| Standard QA | `scripts/quality_check.py` | FFmpeg/ffprobe | Code bundled |
| Automatic QA | `scripts/automatic_quality_control.py` | FFmpeg/ffprobe/OpenCV | Moving-video QC tested in v1.8 report |
| Contact sheet | `scripts/contact_sheet.py` | Pillow/FFmpeg | Bundled |
| Reference archives | `archive/` in Full Source edition | none | Preserved separately |
| Legacy TS planner/controller | `archive/legacy-typescript-foundation/` | historical code | Preserved, not active runtime |

## Important distinction

A bundled adapter is not the same as a connected service. A renderer source file is not proof that the complete renderer ran. Model loaders do not include licensed character models. Report each capability according to the `doctor.py` output and the artifacts actually produced.
