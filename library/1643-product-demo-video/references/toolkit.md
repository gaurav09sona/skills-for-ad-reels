# Maxx toolkit: five outside libraries, used on purpose

Maxx only. Every library enters through the plan written in `DIRECTION.md` (M2), with a step it
belongs to, a budget and a check. How much of the toolkit a film uses is set by the **finish** the user
chose (maxx.md M0): `premium` (Apple-style minimal) starts from the engine and adds a library only where
the engine lacks something; `expressive` (go nuts) plans every library in and drops one only with a reason.
All five are reached through one command:

```bash
TK=~/.claude/skills/product-demo-video/toolkit/toolkit.mjs
node $TK setup <shotcraft|librosa|lygia|vhs>   # once per machine; cached in ~/.cache/product-demo-video
```

| Library | What it gives the film | Step |
|---|---|---|
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) (Apache-2.0) | 124 shot recipes distilled from launch films: timing, easing, choreography | M1 references → M3 build |
| [librosa](https://github.com/librosa/librosa) (ISC) | the beat grid; what the score actually sounds like at each cut | M4 check; M1 if there is reference audio |
| [LYGIA](https://github.com/patriciogonzalezvivo/lygia) (Prosperity / Patron) | shader functions (noise, colour, SDF, light) for living brand grounds and a light pass | M3 |
| [vhs-productions](https://github.com/dmitrykurash/vhs-productions) (MIT) | 39 analogue looks (tape, tube, lens, signal) as a post pass | M3 |
| [Lots of Sounds](https://github.com/lotsofsounds/free-sound-effects-api) (CC0 samples) | recorded UI sounds in place of the synth's | M3 |

**Budgets by finish** (storytelling.md §11–12). post.mjs (vhs), toolkit.mjs (sound roles) and lint
(cues) read the finish from brand.js and warn past theirs; the plan keeps the rest.

| Library | `premium`: Apple-style minimal | `expressive`: go nuts |
|---|---|---|
| shotcraft | ≤1 card per beat, ≤4 per film, ≤1 high-energy card (the differentiator's) | ≤2 cards per beat, ≤8 per film, ≤3 high-energy cards (the strongest on the differentiator) |
| librosa | `check` after every edit pass | the same, plus `grid` on any reference audio |
| LYGIA | ≤1 ground (a living void within a few % of `BRAND.void`) and ≤1 post frag (a light sweep on the logo); only with a licence answer | ≤3 grounds in the brand's full colours, moving, and ≤2 post frags (a bloom on the payoff, a sweep on the logo); without a licence, the same frags in plain GLSL |
| vhs | off unless the user asks: ≤1 look, ≤3.5 s | the direction may choose: ≤2 looks, ≤7 s in all, on cards or between beats |
| Lots of Sounds | ≤3 roles: a soft `click`, the `ding`, the signature (no `whoosh`: glide cuts are silent) | every role: `click`, `whoosh`, `ding`, `pop`, `boing`, `run`, `tick`, `sweep` |
| Sound cues (lint) | ≤3 | ≤6 |

`lively` (normal mode's colourful look) keeps the premium budgets, with 4 sound roles and whooshes.

Order matters: plan first (M2), fetch second. Don't set up a library the plan doesn't use.

## The plan (in DIRECTION.md, M2)

Add a **Toolkit plan** table: one row per use, nothing else.

| Beat | Need (what the engine lacks here) | Library · item | Settings | Check |
|---|---|---|---|---|
| differentiator | a "look at this!" punch on the result | shotcraft · `crash-zoom-punch` (rebound) | 6f push 1→1.6, 4% overshoot | `stills --scene` |
| hook | the brand feels like a late-night TV ad | vhs · `#A02+A13?A13.track=0.2` | mix 0.6, fade 0.3 | `stills --scene hook` |

Rules for the plan, by finish:
- **Premium** (storytelling.md §11, the default): one effect per frame, no glow. Grounds stay void-dark
  and near-still. vhs only when the user asks. Sounds ≤3 roles (no whoosh: glide cuts are silent).
  - Every row names the gap. "It would look cool" is not a gap. If the built-in camera, wipes, grounds
    or synth already do it, drop the row.
  - One idea per beat. A shotcraft move and a vhs look on the same beat compete; pick one.
- **Expressive** (storytelling.md §12, the user's "go nuts"): start with a row for every library, then
  drop one only with a one-line reason ("vhs: none, the brand is clean glass, a tape look would be
  off-brand"). Every row says what it adds to its beat and where the beat sits on the energy curve.
  - Layers are fine, but one leads per beat: name the star in the row, and list the supporting rows
    under it (a crash zoom leads, a bloom frag and a whoosh support it).
  - Plan the curve first: mark each beat low, mid or peak. The peak is the differentiator. A row that
    lifts a low beat to peak level flattens the curve, so cut it or move it.
- Both: the differentiator gets the strongest row. A post pass never covers a payoff (over a clip scene,
  mix ≤0.5). Everything comes from the brand's own colours, font and art.
- Ask the user once about anything with a licence choice (LYGIA) before relying on it.

## video-shotcraft: shot recipes (M1, M3)

It replaces outside reference films. The cards are written in Chinese, with numbers in frames at
**30 fps** (divide by 30 for seconds). Read them and carry the numbers across; don't translate whole cards into the plan.

```bash
node $TK shots                          # categories and counts (one line)
node $TK shots --cat camera             # one line per card: name · duration · energy | summary
node $TK shots --cat interaction toast  # filter by words
node $TK card crash-zoom-punch          # the one card you chose, in full
```
- List one category per planned beat (opening, camera, interaction, data, transition, typography,
  ui-entrance, effects, rhythm, outro). Don't list everything.
- Read in full only the cards you will build (premium ≤4, expressive ≤8). Take: timing, easing, parameter table, known
  pitfalls. Don't take: the Remotion code, their footage, music or brand assets.
- Build each one in `timeline.js` (camera keys, `off`/`speed`, wipes) or as a pure function of `t` in
  `demo.html` (grep for the section, as maxx.md M3 says). Remotion is never added.
- Cards marked as tuned on placeholders ("非实战定稿") are starting points: check them in stills.

## librosa: the beat (M4, and M1 with reference audio)

```bash
node render.mjs --score                                  # score.wav + timeline.json, no frames (seconds)
node $TK beats check score.wav timeline.json             # every cut/cue vs the beat, and what is heard there
node $TK beats grid reference.m4a --out ref-grid.json    # someone else's audio: tempo, bars, sections
```
- `check` uses the score's exact grid (from its BPM) and measures the audio for the "heard" line:
  a cut whose strongest sound is >3 frames off. Fix in `timeline.js` (snap `at` to the printed time) or
  the cue, then re-run. The differentiator (`lift: true`) should land on a downbeat.
- `grid` is for audio we didn't make: a reference film the user gives (for tempo → `music.bpmFixed`
  ±8, and section lengths → scene lengths), never as a replacement for the score. Above ±15 ms fit the
  tempo drifts: trust the sections, not the BPM.
- Text only, no images: run `check` after every timing edit.

## LYGIA: living grounds (M3)

**Licence first.** LYGIA is free for noncommercial use; commercial use gets a 30-day trial, then
needs the Patron licence (sponsors and contributors get one). A launch film is usually commercial.
Ask once: "Is this film commercial, and do you have a LYGIA licence?" → `--licence noncommercial|patron|trial`.
No answer, or commercial with none → write the frag without LYGIA includes (plain GLSL is fine).

Write `fx/<name>.frag` in GLSL ES 1.0 (body only; uniforms are declared for you):
```glsl
// colors: #0b1020 #2b5cff #ff7a59        ← brand colours → u_c0 u_c1 u_c2 (else marker, paper, ink, muted)
#include "lygia/generative/fbm.glsl"
#include "lygia/color/mixOklab.glsl"
void main() {
  vec2 uv = v_uv * vec2(u_resolution.x / u_resolution.y, 1.0);
  float n = fbm(vec3(uv * 1.6, u_time * 0.12)) * 0.5 + 0.5;   // u_time: seconds into the scene
  gl_FragColor = vec4(mixOklab(u_c0, mixOklab(u_c1, u_c2, smoothstep(.35, .8, n)), smoothstep(.1, .6, n)), 1.);
}
```
```bash
node $TK glsl <film> --licence <answer>   # resolves includes → fx/frags.js, records it in toolkit.lock.json
```
- **Grounds**: in brand.js `backgrounds: ['frag:ground', …]`, or a hook/end card's `ground: 'frag:ground'`.
  It's drawn at half resolution, which is right for soft fields.
- **Post frag**: a pass in `post.json` (below) with `"frag": "sweep"`, reading the frame as `u_tex`
  (a light sweep across the logo, a bloom on the payoff).
- Premium: slow and quiet, `u_time` × 0.05–0.2 behind UI; a "living void", within a few % of
  `BRAND.void` in brightness, the brand hue a breath at most. A ground must never be busier than the product.
- Expressive: the brand's full colours, `u_time` × 0.15–0.5 on cards and × ≤0.25 behind a clip, so the
  ground moves but the UI still leads. Good uses: the hook's ground (`backgrounds[0]`), the differentiator's
  ground (`[1]`), a bloom on the payoff, a light sweep across the logo.
  Good finds: `generative/` (fbm, snoise, curl), `color/` (mixOklab, palette), `sdf/` (brand shapes),
  `lighting/`. Browse with `ls ~/.cache/product-demo-video/lygia/<dir>`, and read only the header of a file you use.

## vhs-productions: one analogue look (M3)

Premium: only when the user asks for one. Expressive: whenever the direction finds the brand has that
energy (retro, tape, broadcast, gaming, noir, a creator tool with grit), or as a beat between scenes.
Never for "precise" fintech or "calm" reading products unless the user asks.

```bash
node $TK setup vhs && node $TK looks tape        # usable looks (shader filters only)
node $TK vhs <film>                              # fx/vhs.js into the film
```
`post.json` in the film folder (stills.mjs and render.mjs apply it to the frames in range):
```json
{ "passes": [ { "from": 0, "to": 2.3, "look": "#A02+A13?A13.track=0.2", "mix": 0.6, "fade": 0.3, "why": "hook as a tape" } ] }
```
- Premium and lively: ≤1 look, ≤3.5 s in all. Expressive: ≤2 looks, ≤7 s in all (post.mjs warns past
  these). Put them on the hook, the end card or a beat between scenes. Over a clip scene, keep `mix` ≤0.5
  so the UI still reads (post.mjs warns otherwise).
- A look is an address: settings come from `docs/filters.md` in the cache (grep the id). Offer the user
  2–3 addresses as `https://www.vhs.productions/#…` links to try before you choose.
- Not available: transitions (group D) and the browser filters (they need the library's own footage
  or Remotion). Our wipes stay.

## Lots of Sounds: recorded UI sounds (M3)

The music bed stays synthesized. Recorded samples replace the synth's sounds role by role, in this order:
`click` (every press), `whoosh` (every cut), `ding` (payoff, end card), then one signature role on the
differentiator (`pop`, `boing` or `run`). Other roles: `tick`, `sweep`. Premium (sparse sound) skips
`whoosh` and stays at ≤3 roles: a soft `click`, the `ding` and the signature. Lively: ≤4 roles.
Expressive: every role, so the hook pops, cut whooshes, end-card boing and sweeps are all recorded;
keep them dry and in one family (same source or texture) so they sound like one film.

```bash
node $TK setup librosa                          # it trims and levels the samples
node $TK sfx find click                         # free CC0 samples: id | name | duration | tags
node $TK sfx find whoosh soft air               # your own words
node $TK sfx take <film> click fs-216859        # → sfx/<role>.wav, sfx/sfx.js, sfx/credits.json
node $TK sfx drop <film> click                  # back to the synth
```
- You can't hear them, so choose from the metadata. Pick short, dry (no long tail) sounds that fit the
  archetype: precise = crisp and neutral; playful = bright, bouncy; calm = soft, felted; bold = punchy;
  noir = low, dark. Skip sounds named after things (guns, doors, spoons) for UI roles.
- The sample is trimmed and levelled, and its loudest point (`hit`) lands where the synth's would.
  Then `beats check` shows whether a cut sounds on time ("heard" lines).
- Queries are generic words only. Never put the product's name or user data in a search.
- With `LOS_API_KEY` set, search uses the full catalogue (its own licence: lotsofsounds.com/license).
  Don't ask for a key: the free CC0 samples are enough.
- Tell the user which sounds you chose, so they can listen and swap them (`sfx find` / `take`).

## Hand-over additions

- `toolkit.lock.json`: the commit of each library used (with the LYGIA licence answer). Re-renders match.
- Credits: `sfx/credits.json` (CC0 needs none, but name the source), plus the LYGIA notice in
  `fx/frags.js` and the MIT notice in `fx/vhs.js`. These stay in the film folder; nothing goes into the skill.
