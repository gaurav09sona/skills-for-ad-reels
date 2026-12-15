# NEXORA roadmap

## v1.9.0 — Consolidated complete source release (current)
- [x] Consolidate all active production modules, skill instructions, reference contracts and examples into one source tree.
- [x] Preserve legacy TypeScript foundation and historical releases in clearly separated archive paths.
- [x] Preserve user's original reference upload archive unchanged in the Full Source Archive edition.
- [x] Add feature matrix, dependency verification, release audit and SHA-256 file inventory.
- [x] Re-run offline tests, user motion-plan validation and FCPXML parsing.

## Production capabilities included
- [x] Whisper ASR adapter (optional; no speaker diarization)
- [x] Rhubarb lip-sync adapter and phoneme-to-viseme map
- [x] Emotional Voice Direction metadata and provider-neutral SSML
- [x] MediaPipe Pose Landmarker extraction and approximate retargeting
- [x] VRM/VRMA loading path and procedural preview fallback
- [x] Runway image/text-to-video/image-to-video adapter
- [x] OpenAI Images API adapter
- [x] Cinematic Camera Engine and motion curves
- [x] DaVinci Resolve FCPXML handoff with separate audio stems
- [x] Automatic media QC for streams, duration, black, freeze, silence and audio levels
- [x] Multi-speaker ownership and frame-aligned speaker cues
- [x] FCPXML export exercised and XML parsing verified

## Still requires external runtime/assets or further production work
- [ ] Full Three.js/VRM/Chromium renderer integration test on a fully provisioned host
- [ ] High-quality Indonesian neural TTS and expressive voice connector
- [ ] Dedicated multi-speaker diarization and language-matched phoneme forced alignment
- [ ] Studio-quality character meshes, facial blendshapes and authored VRMA library
- [ ] Full-body IK, foot locking, hand/finger/face capture and physics cleanup
- [ ] Production contact/weapon collision and fight staging QA
- [ ] GPU render queue and resumable render farm
- [ ] Direct DaVinci Resolve GUI/script automation where supported
