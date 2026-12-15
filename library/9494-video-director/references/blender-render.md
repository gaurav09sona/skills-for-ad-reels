# Blender render route

Use this route when a film should look like a 3D render: soft shadows, contact shadows, light bounce,
refraction, true motion blur, toy-like pastel studio. Blender draws the picture; film.js lays only type,
seams and sound over the frames. (A GLB loaded in three.js keeps only the shape: three.js redraws the light,
so the film still looks like three.js.)

Kit: `blender/` in this skill. Its look and physics come from
mg-styles-15 `demos/04-3d-render` (MIT); the HDRIs are Poly Haven (CC0). Before writing any Blender code,
invoke blender-modeling, blender-materials and blender-animation with the Skill tool, every film.

| File | Runs in | What it does |
|---|---|---|
| `scene_template.py` | Blender | Copy to `<film>/tools/scene.py`. `build`, `stills <dir> w:t ...`, `render <world>`. |
| `studio.py` | Blender | Render settings, studio world, cove, light rig, reflection cards, materials, haze + bloom, camera, frame driver, atomic frame writer. |
| `motion.py` | anywhere | Easing, `drop()` with a soft floor and squash, projectiles, stagger, `events_json()` for the sound. |
| `render_all.py` | system Python | Every world, one Blender process each, resumable, then the frame check. |
| `check_frames.py` | Blender | Missing, unreadable, black, flat or leftover-temp frames; `--fix` deletes them for the resume. |

## Steps for one film

1. Voice first, then `assets/beats.json` = `{"C": [cut times]}` from the word times (one world per cut).
2. `tools/scene.py` from the template. Each world sits at `x = world × 120` with its own cove and light rig.
   Each world renders `renders/wNN/` with 0.5 s handles before and after, for the seam blur.
3. Motion is a function of time (`pose(world, T)`), never keyframes, so a new voice only means new beats.
   Anything that falls, lands or is hit uses `motion.drop()` / `projectile()` with the one gravity `G`.
   `build` writes `assets/events.json`. In film.js, put the impact sfx on each contact time with
   `gain_for(speed)`, so hits sound on the exact frame.
4. Squash scales about the object's centre. Lift the object by `radius × scale_z` so its bottom stays on the
   floor.
5. Storyboard: `stills` at 50 % for every panel. This is the gate. Do not render the full film before the
   board is approved.
6. **Check contact from a side camera** before the full render: render the landing and resting moments
   with a long lens at floor height (`blender/side_check.py`) and confirm nothing floats or sinks.
7. `python render_all.py <film>`. Then `check_frames.py <film>/renders --fix` and run `render_all.py` again
   until the check prints 0 bad.
8. film.js: `film.preload(t)` loads the frame each world needs.
   The engine's player awaits it before drawing.

## Look rules (what made 04-3d-render read as premium)

- **Default look is hyper-realistic and cinematic** (user, 2026-12-04: "3D render yang realistis dan sinematik ... dari segi bayangan, lighting"): Cycles on the GPU with denoise, AgX with a contrast look, one motivated key light with real shadows, low fill, a rim light, contact shadows, real PBR/SSS materials, shallow depth of field. The pastel EEVEE studio and the Khronos PBR Neutral note below apply only when a brief asks for a pastel toy look.
- **View transform Khronos PBR Neutral, exposure -0.5** (the `setup_render` default). AgX pulls pastels
  toward grey. Tested side by side on the kit scene on 2026-12-02.
- One limited pastel palette per film: the cove, plus one accent colour for the thing that matters.
- One material family per object kind, all toy-like: `gummy` (subsurface), `plastic`/`pill` (clear coat + AO),
  `satin`, `chrome`, `glass`, `liquid`, `frosted`, `glow`. Metallic is 0 or 1, never between.
- The cove has no horizon or corner, glows a little so the back never goes grey, and keeps AO so contact
  shadows land on it. Its floor is built from many short rows: one long face bends the smooth shading into
  a visible band.
- Light rig: warm key high camera-left, cool fill low camera-right (about 1.5 stops under), pink rim behind,
  and a wash on the wall. Chrome needs `card()`s: a dark one gives it darks, a bright strip gives a highlight.
- One hero per shot, an uncluttered frame, and a slow camera with a long-tail ease (`motion.path`).
- `finish()` adds depth haze into the cove colour and a light bloom. It is subtle by design.

## Speed and failure modes

- EEVEE at 16 TAA samples, 1080×1920: about 0.8 s a frame for a simple world, 2.5–8 s for heavy ones
  (refraction, many objects). Cycles (`setup_render('CYCLES', samples=24)`) is cleaner on glass and chrome
  but several times slower. This PC has no NVIDIA card; Cycles falls back to HIP or CPU.
- Frames are written to `NNNN.png.tmp.png` and renamed when complete. Writing the final name directly is
  what left the 30 black frames in film 4.
- Blender resolves relative output paths against the drive root (a render once landed in `C:\out`). The
  kit makes every path absolute; keep it that way in new code.
- A camera or object change means re-rendering that world. Type, seams and sound live in film.js and cost
  nothing to change.
