# Changelog: video-director

One line per change: date, who gave the feedback, what changed. Newest first.

- 2026-12-02 · owner · Blender render route: kit in `blender/` (studio, motion with one gravity + soft-floor squash + events.json for the sound, resumable render_all, check_frames, side_check) and `references/blender-render.md`, merged from mg-styles-15 04-3d-render; Khronos PBR Neutral replaces AgX for pastels; atomic frame writes ("bukannya kita udh ada skill blender di video director knp masi sama saja", "Ya, buat kitnya").
- 2026-11-30 · owner · Sound: 3–5 story moments only, transitions silent ("too much sfx, bukan yang penting ada sfx, tapi sfx yang penting"). Audit every film frame by frame at 0.4 s before sending ("visual juga masi banyak bug"): sprites/quads through the AO pass, SpotLight shadow acne, nested transmission, props floating off surfaces.
- 2026-11-30 · owner · Replaced "impact on each keyword" with diegetic sound from real samples + low-gain transition whooshes ("SFX jga gitu2 trus bikin pusing"); new rule: never below the last approved film (textures, context, secondary motion, Vinco subtitles) ("ANIMASINYA FLAT... KNP DOWNGRADE?"); glass shell never transmission around a transmissive liquid.
- 2026-11-28 · owner · SFX: `tools/sfxlib.py` now takes `earshot` (sounds rendered in code, offline, MIT), `want`, `openverse` (CC0, credits to assets/sfx/CREDITS.md) or `file` + `--lib`; template ships an earshot `sfxmap.json`. Library SFX files never go into anything sent to other people ("yg akan dikirim gapakai sfx di local").
- 2026-11-28 · owner · Camera moves ease out / ease in by default (`ease.glide` in `camPath`), holds creep instead of parking ("jangan kaku", "bikin pergerakannya ease in").
- 2026-11-28 · owner · Caption `plate` (tight card behind text) replaces full-width haze bands ("kebanyakan kabut putih").
- 2026-11-28 · owner · Metaphors drawn as the thing they name, in detail ("kenapa jadi rak?"); props literal to the sentence; new assets every film; moderate zoom; real detailed assets; storyboard gate before the full render; deliver in-session.
- 2026-11-27 · owner · Merged the motion-video-director handbook; 3D-led films, no hard cuts.

## 2026-12-01
- Six companion skills added (Blender modelling, materials, animation and export; animation principles; GSAP; motion doctrine and seam craft; sound design). Blender is updated to 5.3.
- Film 1 rebuilt (v5). Hero props are now Blender GLBs, there are three seam moves (push, pull, whip), anticipation and overshoot are added to actions, and sound is layered: room tone per world plus story sounds.
- Found that GTAO makes morphing and double-sided meshes look see-through; switch off `ao` on that stage.
- 2026-12-01 (user): blender skills must be invoked for every 3D prop; rigged-hand recipe and three GLB export lessons added under Companion skills.
- 2026-12-02 (user): check contact from side/top debug cameras; IK for feet on stairs.
- 2026-12-02 (user): sent 3 sound-design videos (Skymography, Jacob Nordin, Herman Huang) as the standard for the sound phase. Added references/sound-design.md, replaced the 'few sounds' rule (no beds / no transition sounds / no ticks) with the layered method, added pitch/reverse/lowpass/highpass/reverb/pan to tools/sfxlib.py.

## 2026-12-02
- Added the toon25d style (2.5D cartoon cards in a 3D room) as the third render style; references/toon25d.md.
- 2026-12-02 (user): a flat HTML thumbnail was called slop; thumbnails now go through the Blender render route (hero built in detail, real data as physical objects, low camera, headline laid over). Rule added above 'Frame one is the thumbnail'.

## 2026-12-03
- 2026-12-03 (user): a still-only storyboard of a footage film read as slow and as screenshots. Added the hybrid/fast footage rule, engine/video.js (frame-accurate real video via film.preload), render.mjs --stills, and the animatic-as-storyboard step for footage films.
- 2026-12-03 (user): sound called flat when only the synthesised kit was used. The skill now names the SFX library (the user's Sonniss GDC 2026) as the source for every film, a new sound family per film (never copy another film's sfxmap), real footage sound as ambience; render.mjs mixes hundreds of cues via a filter script (one input per file + asplit).
- 2026-12-03 (user): SFX on one film called goofy (bubbles, squeaks, sparkles, pitched-up clicks, ~100 cues). Added the no-cartoon-sounds rule under Sound.
- 2026-12-04 (user): 3D and Three.js renders default to hyper-realistic, cinematic lighting and shadows; pastel studio only on request.
