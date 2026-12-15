# Editing craft

## Rhythm

- A shot lasts as long as it takes to read it, minus a bit. Typical: talking head 3–8 s, b-roll 1.5–3 s,
  UI/screen action until the action completes + 0.3 s, text card = reading time (`workflow.md`).
- Vary shot length; uniform lengths feel mechanical. Accelerate toward the payoff, breathe after it.
- Cut **on action** (movement continues across the cut) or **on a look/turn**; never in the middle of a word.
- Remove: breaths at the start of lines, "eh/um", dead air > 0.4 s (unless dramatic), repeated takes.
- Screen recordings: cut out loading/waiting, or speed it (2–4×, `rate`) with a visible cue; keep the cursor path readable.

## Cutting to music

1. `python scripts/beats.py music.mp3 --json beats.json` → BPM, beat grid, bars (`--markers 4` gives VegasBuild markers per bar).
   Pure-Python tracker: verified on synthetic 125 and 93 BPM (±1 % BPM, first beat within ~1 hop of 23 ms).
   Use librosa if installed (`--engine librosa`; not installed on this PC). aubio is not installed either
   (`aubio beat` would work if added).
2. Major changes (scene, new section) on **downbeats** (bar starts); quick b-roll on beats; never on off-beats unless syncopation is the style.
3. Place the cut **1–2 frames before** the beat: perception lags, and a cut exactly on the transient feels late.
4. Edit music to length with cuts on bar lines + 10–30 ms crossfade (or end on the song's own ending; fade only as last resort, ≥ 2 s).
5. Check: watch with sound; the hits should "land". Visual hits (flash, zoom punch) only on accents, not every beat.

## Cut types

| Cut | Use | Notes |
|---|---|---|
| Hard cut | default, 95 % of cuts | |
| J-cut (audio leads) | scene/speaker change; next audio starts 0.3–1 s before picture | smooth, professional |
| L-cut (audio trails) | reaction shots, keep sentence over b-roll | |
| Match cut | shape/motion/colour match between shots | high impact, plan it |
| Jump cut | talking head trims; vlog energy | zoom-in 110–120 % on alternate cuts hides it |
| Cutaway / b-roll | cover jump cuts, illustrate | |
| Smash cut | contrast/humour | loud → silence or vice versa |

## Transitions: when yes, when no

- **No** transition is the default. Cross-dissolves between every shot = amateur.
- Dissolve (0.3–1 s): passage of time, soft mood, montage end. Fade from/to black (0.5–1.5 s): start/end, chapter break.
- Dip to white / flash (2–4 frames): energetic beat accent. Whip/slide/push (0.2–0.4 s): energetic social content, *same direction* consistently.
- Wipes, 3D, page peels, star wipes: never, unless parody or a brand template demands it.
- Overlap = crossfade in both engines (see `engines.md`); real wipes in ffmpeg via `xfade` (`ffmpeg.md`).
- Audio: always 10–30 ms fades on every audio cut that is not on silence (avoids clicks); crossfade 0.2–1 s between music pieces.

## Shorts: the first 3 seconds

- Frame 1 must already be interesting: **no black, no logo intro, no "hola, bienvenidos"**. QC warns on black at 0 s.
- Open with the result/payoff, a bold claim, a question, or motion; text hook ≤ 6 words on screen in the first second.
- Sound-off viewers: burned-in captions from 0 s. Sound-on: a sonic hit at 0.
- Pattern interrupt every 2–4 s (new shot, zoom punch, text change). Loop-friendly ending (last frame flows into first).
- 9:16, subject centred in the safe area, face/product in the upper-middle third.

## Typography and titles

- **Hierarchy**: 1 headline + at most 1 supporting line. Max ~7 words per line, 2 lines.
- **Sizes** (cap height matters more than pt): 1080p 16:9 → body captions 44–56 px, titles 72–110 px.
  1080×1920 vertical → captions 56–72 px, hooks 80–120 px. Nothing under 36 px on 1080-wide verticals.
- **Fonts**: one family, 2 weights max (e.g. Poppins/Inter SemiBold + Bold). Sans-serif for screens. Avoid thin weights on video.
- **Legibility**: contrast ≥ 4.5:1 or a backing (pill/box at 60–80 % opacity, or 3–6 px outline + soft shadow).
  White text on bright footage without backing fails.
- On screen long enough to read twice (`workflow.md`), in/out with 0.2–0.3 s fades or a short slide; same animation everywhere.
- Captions: sentence case, line breaks at phrase boundaries, never split name/number; highlight 1 keyword per line max.
- Pixel-exact branded text: transparent PNGs (headless Chrome) or the ASS titles of `captions.py` instead of Titles & Text/drawtext.

## Safe zones (keep text, faces, CTAs inside)

| Destination (1080×1920 unless noted) | Keep clear | Source / date |
|---|---|---|
| Instagram Reels | top 14 %, bottom 35 %, 6 % each side (on 1080×1920 ≈ 269 px top, 672 px bottom, 65 px sides) | Meta Ads Guide, Instagram Reels video ad specs (page © 2026, fetched 22-11-2026) |
| YouTube Shorts | top 288 px, bottom 672 px, left 48 px, right 192 px (Google's vertical ad safe zone, also used for organic) | services.google.com "universalsafezones-youtube" PDF via socialync.io / revid.ai (fetched 22-11-2026) — ad-derived |
| TikTok | TikTok publishes only downloadable overlay files, no numbers. Practical: top ~150 px, bottom ~480 px, right ~140 px | ads.tiktok.com/help/article/video-ads-specifications (updated June 2026, fetched 22-11-2026); numbers = third-party consensus, not official |
| **Universal vertical** (one master for all 3) | **top 290 px, bottom 680 px, left 65 px, right 195 px** → usable ≈ 820×950 px centred slightly high | union of the above |
| YouTube 16:9 | title/action safe: 5 % / 10 % margins; avoid bottom-right 25 % in the last 20 s (end screens) | broadcast convention |

## Virtual camera (zoom/pan on Pan/Crop or `motion`)

- Purpose only: reveal detail, guide the eye, add life to a static shot. Not on every shot.
- Ken Burns: 100 → 105–112 % over the shot (≤ ~3 %/s). Faster reads as "effect".
- Punch-in for emphasis: instant 100 → 115–130 % on a beat or a key word; return on the next cut.
- Ease in/out (`"smooth": true`) on any move that starts or ends inside the shot; linear only if it spans the whole shot.
- Never zoom raster footage beyond ~150 % (1080p source) – it goes soft; screen recordings: zoom ≤ 200 % and only if recorded at ≥ 1.5× output size.
- One move direction per sequence; don't fight the motion inside the footage.

## Continuity between scenes

- Same caption style, position, animation and colour language across the whole video (and the series).
- Match exposure/white balance between shots of the same scene (`color.md`); match audio tone (room/EQ) between takes.
- Screen direction: keep movement direction consistent across cuts; respect the 180° line in dialogue.
- Consistent cursor size/speed and zoom levels in screen recordings; same browser chrome or none.
- Music sections change with story sections, not randomly; same loudness throughout.
