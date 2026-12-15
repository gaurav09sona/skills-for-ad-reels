# Anime 3D performance and accuracy contract (v1.6.0)

## Character quality tiers

1. **VRM anime avatar**: preferred. MToon materials, humanoid bones, standard expressions and spring bones are loaded through `@pixiv/three-vrm`.
2. **Rigged GLB/GLTF**: usable when the asset contains a compatible skeleton and animation clips; facial controls depend on its morph targets.
3. **Procedural preview rig**: only a placeholder to check timing/staging. It is not production anime character art.

For close-to-anime fight quality, use authored VRMA clips or rigged fight animation assets for core moves (guard, walk, punch, kick, dodge, block, hit reaction, fall, get-up), then blend motion-plan procedural offsets for shot-specific direction and timing. Pure procedural bone curves are useful but not equivalent to manually animated key poses or motion capture.

## Dialogue and lip-sync accuracy tiers

- **A: phoneme/viseme timestamp source** from a TTS provider or language-matched forced aligner. Preferred for strict word/phoneme timing.
- **B: Rhubarb timed mouth cues**. Practical automatic mouth-shape cues from audio; use `phonetic` for non-English with optional transcript. Not guaranteed phoneme-perfect.
- **C: transcript phrase timing + grapheme visemes**. Approximation; phrase timing can be shifted if words are evenly distributed.
- **D: RMS jaw movement**. Only audio-reactive mouth opening; not lip-sync.

The user-provided voice file is the master time base. NEXORA must never speed up or slow down that track to fit the video. Instead, retime scene/shot durations and render frames to the voice duration.

## Fight choreography

Do not author a single long attack. Build small beats with a distinct wind-up, strike, impact, recoil, follow-through and recovery. The defender must respond with block, parry, dodge or hit reaction. Impacts need a camera impulse and optional VFX/SFX. Preserve screen direction and foot placement.

## Runtime

- Three.js: deterministic frame sampling and scene rendering.
- `@pixiv/three-vrm`: VRM loading, humanoid bones and expressions.
- `@pixiv/three-vrm-animation`: VRMA loader plugin and clip conversion.
- Rhubarb Lip Sync: optional timed mouth cues from dialogue audio.
- FFmpeg/ffprobe: muxing and technical QA.

Source documentation:
- https://pixiv.github.io/three-vrm/docs/
- https://pixiv.github.io/three-vrm/docs/modules/three-vrm-animation.html
- https://github.com/DanielSWolf/rhubarb-lip-sync
