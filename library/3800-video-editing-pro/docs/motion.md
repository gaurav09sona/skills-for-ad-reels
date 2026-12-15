# Motion graphics: effects, FX transitions, animated text, end screens

`scripts/motion.py` is the After-Effects-like layer of the toolkit, built only from ffmpeg filters and libass
(standard library, no per-frame Python, no paid software). Everything is declared in the job JSON.
`python scripts/vep.py motion list` prints every name below; `python scripts/vep.py motion demo demo.json`
writes a job that shows each effect and text animation on a synthetic clip.

## Job style

A top-level `"style"` sets defaults that must match the kind of edit:

| style | end-screen variant | beat-fx preset | gameplay faster than 1x |
|---|---|---|---|
| `gaming`, `pvp`, `montage` | `aggressive` | `montage` / `pvp` | warned (opt-in per event with `"allowFast": true`) |
| `trailer` | `cinematic` | `trailer` | allowed |
| `kinetic`, `lyric` | `neon` | `kinetic` | allowed |
| `corporate`, `tutorial`, `vlog` | `clean` | `subtle` | allowed |

Montage styles also drop `progress` title items unless they carry `"enabled": true`.

## Effects track (adjustment layer)

```jsonc
{ "type": "effects", "name": "FX", "items": [
  { "fx": "flash", "start": 3.0, "length": 0.15, "intensity": 0.9 },
  { "fx": "zoom", "start": 3.0, "length": 0.35, "from": 1.25, "to": 1.0, "ease": "out" },
  { "fx": "shake", "start": 3.0, "length": 0.5, "amp": 28, "freq": 13, "decay": 6 },
  { "fx": "rgb-split", "times": [4.1, 5.0, 5.9], "length": 0.16, "amount": 10 },   // repeated at each time
  { "auto": "music.beatmap.json", "preset": "pvp", "from": 2.9, "to": 30 }          // generated from the music
]}
```

The track affects everything listed **below** it (tracks are top first). It is drawn after the look by default
(flashes stay white, tints are not re-graded); `"aboveLook": false` puts it under the grade. Titles and captions
listed above it are not affected.

| fx | keys (defaults) | use |
|---|---|---|
| `flash` | `color` #FFFFFF, `intensity` 0.9 | drops, impacts, cuts (1-4 frames full, then decay) |
| `shake` | `amp` 24 px at 1080p, `freq` 14, `decay` 5, `rotation` 0.6° | hits; irregular, edges covered automatically |
| `zoom` | `from` 1.25, `to` 1.0, `ease` out/in/inout/linear/back, `rotate` [d0, d1], `focus` [x, y], `blur` | punch-ins, pushes, drift |
| `spin` | `rotate` [-20, 0], `from`/`to` zoom, `blur` true | spin transitions |
| `zoom-blur` | `from` 1.0, `to` 1.5 | fast zoom with blur only inside the window |
| `rgb-split` | `amount` 12 px, `decay` true, `attack` | chromatic aberration on snares / cuts |
| `glitch` | `amount` 16, `slices` 4, `hold` 2 frames, `seed` | digital glitch (RGB + displaced slices) |
| `blur` | `from` 18, `to` 0 sigma | blur in / out of a section |
| `exposure` | `from` 1.5, `to` 0 stops | burn-in hits |
| `strobe` | `rate` 12 Hz, `amount` 0.6 | rare: photosensitivity risk |
| `invert`, `bw` (`amount`) | | 1-2 frame negative; desaturated freeze moments |
| `grade` | `saturation` -1..1, `contrast` 0..0.3, `gain` | grade change for a section (after a kill, on a drop) |
| `tint` | `color`, `amount` 0.6 | duotone section grade (changes on drops) |
| `hue-cycle` | `speed` turns/s, `saturation` | selective-colour cycling look |
| `vignette` | `amount` 0.6 | darken corners for a window |
| `letterbox` | `aspect` 2.39, `in`/`out` s | bars that slide in and out |
| `edge-blur` | `amount` 1, `inner` 0.35 | sharp centre, blurred edges: speed without smearing the subject or the HUD centre |
| `card` | `scale` 0.72, `tilt` [14, -6], `border`, `dim` | the shot floats in a tilted card over a blurred copy |
| `whip-pan` | `direction`, `distance` 0.6, `mode` out/in | camera whip with directional blur (camera-style move, not a shake) |
| `handheld` | `amp` 7, `freq` 0.9 | slow drift without decay: life on held shots |
| `dolly` | `from` 1.0, `to` 1.08, `rotate` [0, 1.2] | slow push-in with a slight roll |
| `sat-pop` | `amount` 0.7 | saturation jumps on a hit and settles back to neutral within the window |
| `outline` | `colors` ["#RRGGBB"], `tolerance` 110, `width` 4, `glow` 3, `color`, `hits`, `hitColors` | glowing stroke around a subject picked by colour (armour, skin, team colour); the stroke changes colour on each `hits` time. A colour key, not segmentation: pick colours only the subject has, use it on short selected moments and check it |

**How it works (and why it is cheap):** each effect is a filter *inline* on the composite with
`enable='between(t,a,b)'`, so it is skipped outside its window; animated values come from per-frame `sendcmd`
curves or frame-number expressions; flashes, vignettes and masks are separate generated layers. Never split the
composite and trim one branch: overlay then queues every frame before the window (that exhausts RAM).

## FX transitions

On a hard cut, `transitionIn.plugin` can be one of the native transitions (`Dissolve`, `Whip`, `Zoom`, `Flash`,
`Dip`) or an FX transition, which becomes effect windows around the cut:
`glitch`, `rgb`, `shake`, `punch` (zoom 1.25 -> 1 + short flash), `spin`, `blur`, `burn`, `strobe`, `zoom-blur`.
Keys: `length` (default 0.3 s), `intensity` (1.0). Use one per cut at most, and not on every cut.
Camera-style transitions: `whip-blur` (whip out of the old shot, into the new one; `direction`) and `spin360`.

Vertical frames: zoom/spin amounts of effects are scaled to 60 % on 9:16 (`"absolute": true` keeps them) and event
`punches` to 50 % (`punchScale`): a 9:16 crop is already ~2x magnified and a full punch blows nametags and HUD text
out of the frame. Zooms go towards the event `focus` (the action), never towards the frame centre by accident.
Effects never touch text, `.ass` overlays or graphics tracks (they are applied before them, `"affectText": true` to
opt in).

## Video event keys for gaming and vertical

| key | meaning |
|---|---|
| `hud` | `"keep"` / `"drop"` or `{mode, region: [x,y,w,h] fractions or preset (minecraft, minecraft-gui4, bottom-center), center, y, width}`. **drop** crops the source above the HUD (`center: true` also crops the top so the crosshair stays centred). **keep** crops the same way and lays the HUD region as a steady band (default 62 % of the width at y 0.72 on 9:16) that punches, zooms and shakes never move. `vep.py hud clip.mp4 --preview p.png` finds the region |
| `crop` | `[x, y, w, h]` fractions of the source, applied before everything else |
| `backdrop` | `true` or `{blur, dim, zoom, saturation}`: the same shot, filling the frame, blurred and dimmed behind a letterboxed event (16:9 inside 9:16 without black bars) |
| `punches` | `[{t, amount 1.18, decay 0.3}]` or `[t, ...]`: instant zoom on a hit inside the shot that relaxes; event-level, so a kept HUD band stays still |
| `sync` | `{src, at}`: the source time `src` lands exactly at timeline time `at` (kill frame on a beat); the offset is solved through rate / speedRamp |
| `velocity` | `{hit, slow 0.5, fast 1.0, ramp 0.3, hold, after}` -> a speedRamp: real slow motion on the hit (high-fps captures) |
| `freeze` | `true`: hold the frame at `offset` for the event length (final hit under an end card) |
| `motionBlur` | `N` or `{frames 2-5, strength 0..1, when: "fast" | "always", threshold 1.5}`: frame blending **only where the clip runs faster than the threshold** (speed-ups of a ramp); ignored with a warning at 1x |
| `allowFast` | `true`: accept > 1x speed on this event in a montage-style edit (B-roll, transitions) |

High-frame-rate captures (120/240 fps): never add `motionBlur` or `interpolate`; slow motion comes from
`speedRamp`/`velocity` with rates down to capture fps / project fps.

## Animated text (titles track)

```jsonc
{ "type": "titles", "accent": "#7CFF3A", "items": [
  { "style": "text", "text": "1 vs 4", "start": 0.3, "length": 1.4, "in": "slam", "out": "glitch", "glow": true,
    "font": "Anton", "size": 0.17, "anchor": "upper-third", "highlight": "vs", "rotate": -4 },
  { "style": "kinetic", "text": "we never stop GO", "start": 5, "length": 3, "emphasis": ["GO"] },
  { "style": "big-word", "text": "ACE", "start": 14.6, "length": 0.9, "color": "#FFD400" },
  { "style": "end-screen", "text": "GG", "sub": "part 2 on friday", "start": 16.5, "length": 4.5 } ] }
```

`text` keys: `font` (Anton, Bebas Neue, Poppins ExtraBold/Bold/Medium/Light - bundled), `width` (fraction of the frame
width the text fills, clamped to the symmetric safe zone - the easy way to get the same impact on 16:9 and 9:16; capped
at `maxSize` 0.6 of the short side) or `size` (fraction of the short side), `anchor` or `y`/`x` (0..1), `color`, `accent`, `highlight`, `stroke`, `strokeColor`, `shadow`, `glow`
(true or a colour; `glowSize`), `rotate`, `tracking`, `case` (`upper` default / `none`), `sub` (+ `subSize`,
`subFont`, `subColor`), `in`, `out`, `inDur`, `outDur`, `per` (`word`/`char`), `stagger`.

In-animations: `fade`, `pop`, `slam`, `zoom-out`, `zoom-in`, `slide-up/down/left/right`, `drop`, `blur`, `tracking`,
`wipe`, `spin`, `flicker`, `glitch`, `typewriter`, `stagger`, `rise`. Out: `fade`, `pop`, `zoom-in`,
`slide-*`, `blur`, `glitch`, `wipe`, `flicker`, `none`.

`kinetic`: a lyric line builds word by word (`words: [{w, s}]` for exact times, else spread over the item);
words listed in `emphasis` take the frame alone, huge. `big-word`: one word filling 40-60 % of the width.

## Intros and structure

Three ways to open a music-driven edit - choose in the brief:

| structure | when | how |
|---|---|---|
| **hook-first** | short-form (TikTok/Shorts/Reels): the best moment in the first second | best kill / reveal at 0 s, a 1-2 word slam, then the edit; no title card |
| **cold open** | YouTube montage: a short teaser of action, then the title on the drop | 2-6 s of action, `intro` title over its last bar, the drop starts the edit |
| **titled intro** | trailers, creator montages with an audience | an `intro` sequence over the song's intro/build, hitting into the content on the drop |

```jsonc
{ "style": "intro", "preset": "gaming", "start": 0, "length": 5.9,      // start + length = the drop
  "lines": ["YOUR NAME", "PRESENTS", "THE TITLE"], "beatmap": "song.beatmap.json", "offset": 0, "accent": "#7CFF3A" }
```

Presets (default from the job `style`): `gaming` (lines slam/glitch in on beats with glow and RGB pulses, fade from
black, slight blur over the build, the title on the last bar, flash on the drop), `trailer` (tracked lines that blur
in/out, letterbox bars, vignette, the title zooms out big), `tutorial` (a <= 2.5 s clean title + sub pop and a
gentle push). Lines land on the beat map's downbeats (beats when there are more than 4 lines) inside the intro, or
on `"beats": [...]`; without either they are spread evenly. Keep the intro inside the song's intro/build and make the
first content shot start exactly on the drop.

## Colour rule

The base grade stays neutral and consistent (a `look`). Washes and tints (`tint`, `hue-cycle`, `grade`) are short,
motivated accents - a bar on a drop, a kill, a flashback - that return to the base grade. A tint left on for the
rest of a video reads as a mistake; QC warns on strong colour casts lasting >= 6 s (`colour cast`).

## Neon text

`{"style": "neon", "text": "game on", "start": 4.6, "length": 2.2, "color": "#FF2DAA", "width": 0.6}`: thin
letters (Poppins Light) with a white core and a tight + wide colour glow; the letters flicker on one by one (seeded),
an occasional buzz, then flicker off. `onTimes: [s, ...]` puts each letter on an accent of the music.

## Typed text with key clicks

`"in": "typewriter"` (or `rise`, or a `neon` item) + `"sfx": "keys"` emits one key-click SFX per letter on the frame
where the letter appears (`"ding": true` adds a bell when the line completes). The clicks go to an automatic audio
track that mixes (never crossfades).

## Intros on black and outros

- `{"style": "intro", "preset": "black", "start": 0, "length": 4, "lines": ["tres rondas", "una leyenda"]}`: black
  screen, lines typed letter by letter with key clicks over a quiet tape bed, a tape stop, a short silence, then
  PUM + flash + punch at `start + length` - **start the music event there, on its drop**, with the gameplay.
- `{"style": "outro", "preset": "win-darken", "start": 18, "length": 1.6}`: after the victory moment the picture
  darkens and desaturates (exposure down, vignette) under the coming end card.
- `{"style": "outro", "preset": "hard-cut", "start": 18, "length": 0.5, "tapeStop": true}`: cut to black for a beat
  of silence (end the music event at `start`), optionally with a tape stop into it; then the end card.

## End screens

`style: "end-screen"` with `variant` (default from the job style):

| variant | design |
|---|---|
| `slam` (gaming / pvp / montage default) | slanted slams in the caption family (Poppins ExtraBold, black stroke, accent glow, RGB ghosts on entry, glitch out), CTA words in the job `language` (`es`: SUSCRÍBETE / Y SÍGUEME), a website line and socials (self-drawn YouTube, TikTok, X, Twitch, Discord, Instagram, Kick icons + handles) popping in one by one; adds flash + shake on the picture. Keep it 4-6 s (warned when shorter). Keys: `text`, `sub`, `cta`, `cta2`, `website`, `socials`, `accent` (`"auto"` = taken from the footage under the card), `fill`, `dim`, `language` |
| `aggressive` | huge condensed caps slam in with heavy accent glow, shake + RGB ghosts, skewed accent bar "SUBSCRIBE", glitch out; also adds flash + shake + RGB split + desaturation + glitch on the picture. Put a `freeze` event of the final hit under it |
| `cinematic` | big tracked title that keeps moving (scale 112 % -> 96 %), `sub` + `date` lines, fade; adds letterbox bars and a slow blur |
| `neon` | short glow text (`"LIKE\n&\nSUB"`) on near-black, colour cycling (`colors`), gentle sway |
| `clean` | dim, title + accent rules, subscribe pill that gets pressed, `slots: 2` empty frames for YouTube end-screen elements (16:9) |

Never a small grey box: the end card matches the energy, fonts and effects of the edit.

## Raw .ass overlays

`{"type": "ass", "file": "card.ass", "offset": 0}` (per format with `byFormat`) draws a hand-written ASS file;
segmented renders shift it correctly.
