# Friend reference files: review and adaptation record

The uploaded reference assets are treated as untrusted, user-supplied source material. The originals are preserved byte-for-byte in a separate provenance archive; this document describes architectural ideas adopted, not wholesale copying.

## `cartoon-short-kit.zip`

- `engine/main.js`: Three.js scene, toon/world rendering and frame-driven scene update concept. NEXORA implements a separate renderer/runtime with its own procedural 3D rig.
- `engine/motion.js`: easing, smooth camera movement, walk/idle/blink and secondary motion concepts. NEXORA uses its own action-phase, camera-keyframe, gait and motion functions.
- `engine/roman.js`: reusable 2D illustrated character/pose card system. Not imported into NEXORA's procedural 3D rig.
- `engine/paint.js`: procedural painted texture helpers. Kept as reference; not merged.
- `example/soldier/story.js`: pure time-based scene plan and frame timeline concept. NEXORA consumes absolute-time `motion_plan.json`.
- `example/soldier/audio.py`: creates music/SFX stems for a supplied narration. It expects an existing voiceover; it is not a natural-language TTS engine.
- `tools/render.mjs`: Playwright/Chromium frame capture approach. NEXORA adapts this general approach in its own `render_3d.mjs`.
- `tools/timing.py`: voiceover-to-phrase timing and silence segmentation concept. NEXORA keeps an approximate transcript alignment workflow; it does not claim forced phoneme alignment.
- `tools/finish.sh`: final encoding and QA concept. NEXORA uses its own FFmpeg and ffprobe validation.
- `tools/setup.sh`: dependency/bootstrap idea. NEXORA has its own runtime setup script.

## `cartoon-audio-short` skill

Uses clean recorded voiceover as master timing, aligns the picture to it, and fixes music/SFX below voice. It asks for a voiceover file; it does not itself synthesize natural human speech. NEXORA adopts the voice-first timing and measured mix policy, but adds optional TTS adapters.

## `buat-video-ai` skill and zip

Provides a general workflow for brief, script, storyboard, visual/motion prompts, voice/music/SFX planning and export QA. It explicitly distinguishes a production pack from a rendered video and warns that a video skill does not itself generate live footage or human voice. NEXORA adopts that capability honesty and production checklist approach.

## Attribution and licensing

The supplied cartoon kit README attributes its toon source lineage to an MIT-licensed upstream project. This NEXORA implementation does not copy the uploaded reference archive wholesale or include the original friend ZIP in the Claude plugin. The original uploads, names, byte sizes and SHA-256 hashes are included unchanged in the separate `NEXORA-Reference-Inputs-Original.zip` archive. Check upstream license notices before redistributing any upstream-derived code or assets.

## v1.5.0 update

The uploaded cartoon kit's frame-driven rendering, camera motion and voice-as-master workflow informed the current pipeline. Its README describes illustrated 2D character cards in a painted 3D world, not a full humanoid 3D rig; NEXORA therefore uses VRM humanoid characters and VRMA clips for the separate full-3D path. Original reference ZIPs remain separately archived with hashes.

## v1.6.0 update

- Added Zero-Asset generation so a prompt can define characters, dialogue, world, score, SFX and the complete storyboard without user-uploaded assets.
- Added Hybrid and Full Asset precedence rules: supplied dialogue remains the picture timing master; supplied BGM replaces the procedural score; VRM/VRMA and timestamped viseme files take priority when supplied.
- Added speaker-isolated viseme control and fixed the generated-viseme label serialization so the complete canonical labels reach the renderer.
- Added deterministic pose reset for frame-by-frame rendering, shot-bounded combat timing and automatic target reactions for attacks without a nearby defensive/reaction beat.
- Added an offline regression suite. The separate reference archive still holds the user's uploaded originals unchanged.
