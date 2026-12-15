# XRPMan Animation Engine

Procedural 2.5D animation and video composition engine built with Python
(`Pillow`, `NumPy`, `OpenCV`, `SciPy`, `MoviePy`, `FFmpeg`).

Instead of relying on generative video services, this engine renders
deterministic, reproducible animated videos from canonical comic-book
character and environment art — drawn by Michael Nappier — using dual-foot
inverse kinematics, layered 2.5D composition, procedural particle/shader
effects, and cinematic camera movement.

The master method lives in [SKILL.md](SKILL.md) (also published for all
agents in the public
[agent-skills](https://github.com/REDCANDLEKILLER1/agent-skills) repo).
This repo is the engine itself: code, assets, and test renders.

## Layout

- `SKILL.md` — the master engine skill (v2.0)
- `tests/` — one script per roadmap test, in order
- `assets/characters/` — canonical character art, transparent cutouts, sprite sheets
- `assets/environments/` — backgrounds and separated scene layers
- `assets/fx/` — effect sprites and overlays
- `renders/` — rendered outputs (videos are gitignored; keep the repo light)
- `tools/slice_front_render.py` — slices one clean front render (flat
  background or transparent) into the aligned 1080×1920 body/head layers
  with pivots measured from the pixels into `rig.json`, plus a verify
  sheet. Proven 2026-12-13 on a synthetic stand-in figure (seam found at
  the neck, feet/chest/neck pivots measured); awaiting GPT's clean front
  render for the real run. It does not fabricate the eyes-closed layer —
  that stays an art edit.

## Roadmap

- [x] **Test 01:** Basic MP4 rendering pipeline *(done in GPT's sandbox, 2026-12-13 — pipeline proven; the magnetic-boots walk is the experiment that defined Test 05)*
- [x] **Test 02:** Animated holograms, volumetric beams & particle systems — *PROVEN (2026-12-13): canonical chamber + canonical XRPMan, waveform inside the pedestal screen, beam shimmer, particles, floor reflection — `tests/test_02_full.py`, ffprobe-clean*
- [x] **Test 03:** Natural breathing, blinking & micro-motion — *PROVEN on canonical art (2026-12-13): chest-pivot breathing, blink swap verified mid-blink on the real sliced layers, subtle head tilt, measured rig*
- [x] **Test 04:** Articulated arm gestures (FK) — mechanics proven 2026-12-13; elbow split is the next cut
- [ ] **Test 05:** Dual-foot Inverse Kinematics (IK) walk cycle
- [ ] **Test 06:** Multiple interacting characters
- [ ] **Test 07:** Cinematic combat sequences
- [ ] **Test 08:** Audio-reactive music-synchronized videos
- [ ] **Test 09:** Full animated comic book episodes

A test is only checked off with a rendered, quality-gated artifact as
evidence (FFprobe audit + 6-frame contact sheet, per SKILL.md §9).
