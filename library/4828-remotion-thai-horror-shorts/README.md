# remotion-thai-horror-shorts

An Agent Skill for producing cost-optimized Thai **2D Flat Vector vertical (`9:16`) rules-horror shorts and serialized episodes** using **Remotion**, **1.25x Google Gemini TTS**, **~50% recycled scene artwork**, and **zero-cost offline procedural horror BGM/SFX**.

## What's Inside

- [`SKILL.md`](./SKILL.md) — End-to-end production runbook, rate-limit safe TTS workflow (`--workers 1`), 50/50 hybrid image reuse rules, and mandatory MP4 verification gates.
- [`scripts/mix_episode_audio.py`](./scripts/mix_episode_audio.py) — Reusable Python helper to trim TTS silence, apply `1.25x` pacing, synthesize offline horror ambient BGM/SFX (\$0 API cost), mix master stereo WAV, and output Remotion `timeline.json`.
- [`references/remotion-patterns.md`](./references/remotion-patterns.md) — Reusable Remotion component patterns (`MotionArt`, `CctvHud`, diegetic LINE/Facebook phone overlays, `SubtitleBar` with Thai tone-mark-safe typography) and macOS Chrome render command.

## Install as a Global Skill

```sh
git clone https://github.com/kittipongkp/remotion-thai-horror-shorts.git \
  ~/.agents/skills/remotion-thai-horror-shorts
```

## Key Cost-Optimization Highlights

- **TTS only for voice:** Google Gemini TTS (`gemini-3.8-flash-tts`, `th-TH`), `--workers 1` (stays under 10 RPM), grouped into 7–9 cues per episode, `1.25x` playback speed.
- **Hybrid 50/50 visuals:** Recycle ~50% of establishing/returning scenes across episodes; generate only 3–4 new climax frames with `-i` style/character anchoring.
- **\$0 BGM & SFX:** Offline procedural dark horror ambient drone and SFX in Python (no external music generation API needed).
- **Remotion 1080×1920 @ 30fps:** Smooth Ken Burns motion, flickering emergency lights, live ticking CCTV timestamps, spring-animated LINE/Facebook UI, and crisp Thai subtitles.
