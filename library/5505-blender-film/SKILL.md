---
name: blender-film
description: Make short cinematic or fun animated video clips (5-30 s) entirely from Python in headless Blender, then encode an MP4 with ffmpeg. Use when the user asks for a 3D animated clip, short film, toy commercial, holiday card, product turntable or "make a video in Blender".
allowed-tools: Bash(blender:*), Bash(ffmpeg:*), Bash(ffprobe:*), Bash(bash:*), Read, Write, Edit
---

# blender-film

Build every frame from code: one `film.py` per film rebuilds the whole scene from an empty factory
file each run, renders PNG frames headless, and `mux.sh` turns them into an MP4. Inspired by
vargHQ/skills `blender-code-film` (MIT); adapted to this repo's layout and to Blender 5.x.

Requirements: Blender 4.2+ on PATH (`brew install --cask blender`; tested 5.3.0, Apple M2), ffmpeg.

## Layout

```
.claude/skills/blender-film/scripts/
  filmkit.py   shared helpers: args, reset, materials, prims, star/text/curve, lights, cameras, keys, render
  mux.sh       frames -> mp4 (optional audio bed, fade + loudnorm)
  sheet.sh     contact sheet of every Nth frame with frame numbers
films/<name>/
  film.py      the film: LOOK palette, SHOTS table, build_* functions
  render/{stills,draft,final}/   output (film.blend saved alongside frames for inspection)
  <name>.mp4
```

## Workflow

1. **Brief.** If the user hasn't said: look (toon/storybook low-poly vs photoreal Cycles), length
   (default ~10 s @ 24 fps), aspect (16:9 / 9:16 / 1:1), sound. Pick sensible defaults when the
   request is already clear — don't stall.
2. **Beat sheet first.** One line per shot: frame range, framing, what happens, the joke/payoff.
   Comedy needs anticipation → action → reaction: squash/stretch, a hold before the gag, a snap zoom.
3. **Write `film.py`** as data + builders: `LOOK` palette (linear RGB), `SHOTS` list
   (`name, start, end, key`), `build_world / build_set / build_cast / animate / build_cameras`.
   Rebuild from `fk.reset()` every run — never hand-patch a saved .blend.
4. **Stills first** (seconds each): `--stills --draft`, then look at the PNGs yourself.
   Fix framing, exposure, intersections. Then full-size `--stills`.
5. **Draft animation** at 25 %, then `sheet.sh render/draft 8` and read the sheet: popping,
   objects through walls, subject leaving frame, exposure jumps across cuts, motion-blur smear on cuts.
6. **Critic pass** (worth it for anything non-trivial): a fresh subagent that sees only the beat sheet
   and the images, answers yes/no + at most five ranked problems each with a *numeric* fix
   ("camera 0.3 m lower", "key 30 % dimmer"). The builder doesn't grade its own work.
7. **Final** full render (`--shot NAME` re-renders one shot in place), then `mux.sh`.
8. **Sound** (optional): write `films/<name>/sound.py` that synthesizes a WAV with numpy, timing every
   hit from the film's frame numbers (`t = (frame - 1) / fps`), then pass it to `mux.sh`. See below.

## Sound: code-synthesized score + SFX

- System python3 may lack numpy; Blender's bundled Python has it:
  `/Applications/Blender.app/Contents/Resources/*/python/bin/python3.* sound.py soundtrack.wav`
- Reusable building blocks live in `.claude/skills/blender-film-making/scripts/synth.py` (strings, horn,
  clarinet, bell, pluck, thump, noise swells, wind, chirps, reverb + WAV master) and in the `sound.py` of
  each film under `examples/`. Copy and re-score per film.
- Cartoon scoring rule: a musical phrase per shot, a sound on every visual gag (pop = boing, zoom = whoosh +
  low "dun-dun", leap = slide whistle up, fall = slide whistle down, impact = woodblock/crash), and
  land the melody's resolution on the title card.
- Only use public-domain melodies (e.g. Jingle Bells 1857) or original ones.
- Verify sync without listening: `ffmpeg -i soundtrack.wav -filter_complex showwavespic=s=1600x240 -frames:v 1 wave.png`
  and check the transients sit at the expected x = t / length × width. mux.sh loudnorms to -14 LUFS with a 0.4 s fade.

## Commands (run from the film folder; paths are cwd-relative)

```bash
blender -b --factory-startup -P film.py -- --stills --draft --out render/stills   # 1 frame/shot, 25%
blender -b --factory-startup -P film.py -- --frames 40,96,170 --out render/stills # specific frames
blender -b --factory-startup -P film.py -- --draft --out render/draft             # whole film, 25%
blender -b --factory-startup -P film.py -- --out render/final                     # final 1080p
blender -b --factory-startup -P film.py -- --shot pounce --out render/final       # redo one shot
../../.claude/skills/blender-film/scripts/sheet.sh render/draft 8
../../.claude/skills/blender-film/scripts/mux.sh render/final cat.mp4 [music.mp3]
```

Flags: `--percent N`, `--samples N`, `--engine eevee|cycles`, `--no-mblur`, `--seed N`.
`--factory-startup` keeps user prefs/add-ons out of the picture. Run long renders in the background.

Measured (M2, Eevee, 64 samples, cat_christmas set, motion blur on): 1080p final ~6.8 s/frame → 10 s film in 27 min; 25% draft ~0.3 s/frame (72 s total). Drop to --percent 50 or --samples 32 for faster finals.
Cycles is 3-10x slower; use it only when photoreal is asked for.

## filmkit cheatsheet

```python
fk.material("fur", (0.8,0.35,0.08), rough=0.6)            # emit=(r,g,b), strength=, coat=
fk.prim("sphere", "head", loc, rot_deg, scale, mat, parent, r=0.2)   # sphere|ico|cube|cyl|cone|torus|plane
fk.empty("rig", loc, parent=...)                           # pivots: animate the empty, parent the parts
fk.instance(src, "tree.012", loc)                          # shared mesh data
fk.star_mesh / fk.curve_tube(points, bevel) / fk.text("t", "Hello!", size=.3, mat=m)
fk.light("AREA"|"POINT"|"SUN"|"SPOT", name, loc, watts, color, rot_deg, size)
fk.key(obj, "location", 48, (x,y,z)); fk.keys(obj, "scale", [(f, v), ...])
fk.key(fk.emission_socket(mat), "default_value", f, 30)     # blink lights by keying a socket
fk.wobble(obj, "rotation_euler", f0, f1, amp_rad, period=6, axis=1)   # decaying shake
fk.interp(obj, "LINEAR" | "CONSTANT" | "BOUNCE", path="location")      # after keying
fk.shot_camera(shot, lens, cam0, cam1, aim0, aim1, fstop, lens1)       # eased dolly + aim (+ zoom)
fk.bind_shots(SHOTS); fk.setup_render(args); fk.bloom(); fk.render(SHOTS, args)
```

Parenting uses an identity parent-inverse, so a child's `location` is in the parent's space —
build characters as a tree of empties (root → body, head → ears/eyes, tail pivot) and animate the empties.

## Look rules

- One palette, one warm key, one cool fill, practicals (bulbs, windows, fire) for the rest.
- Albedo between ~0.05 and 0.8; near-black goes dead, pure white blows out under AgX Punchy.
- Emissive bulbs: strength 5-30 plus `fk.bloom()`; put a real point light nearby for actual spill.
- Toon characters read better with big eyes (white + pupil + emissive highlight), chunky
  proportions (head ≈ 0.6 × body), and contact with the ground (no floating).
- Keep the camera ≥ 0.5 m from props in small sets; check every shot's first and last frame.

## Blender 5.x traps (all hit in practice)

- Eevee engine id is `BLENDER_EEVEE` in 5.x, `BLENDER_EEVEE_NEXT` in 4.2-4.x — read the enum.
- `action.fcurves` is gone (layered actions): use `fk.interp` / `anim_utils.action_get_channelbag_for_slot`.
- Compositor: `scene.node_tree` is gone; use `scene.compositing_node_group` with a
  `CompositorNodeTree` group + `NodeGroupOutput`. Glare options are node *inputs* in 5.x.
- A world volume blacks out Eevee; use a bounded volume cube for haze.
- A light inside a glowing mesh lights nothing → `fk.no_shadow(mesh)`.
- Principled emission input is `"Emission Color"` (4.0+), `"Emission"` before.
- Default keys are Bezier (eased). For a hard cut-on-a-key, key frame N-1 and N, or `interp(..., "CONSTANT")`.
- Key the *last* frame explicitly, or the value holds from the previous key.
- Motion blur samples the frames around a cut → can smear across camera changes; check cut frames.
