# Style guide: gaming montages, PvP edits and server trailers

Example: [`examples/gaming-montage`](../examples/gaming-montage/job.json) (beat-locked, 16:9 + 9:16 + YouTube 4K).
Templates: [`templates/gaming-montage.json`](../templates/gaming-montage.json),
[`templates/server-trailer.json`](../templates/server-trailer.json), [`templates/kinetic-text.json`](../templates/kinetic-text.json).
Mechanics: [motion.md](motion.md) (effects, text, end screens, HUD) and [beat-editing.md](beat-editing.md).

## Two families, two rhythms

| | Montage / PvP edit (60 fps gameplay) | Server / game trailer (cinematic camera) |
|---|---|---|
| where the energy is | beat-synced **effects** on continuous gameplay | camera moves, feature titles, logo reveals |
| real cuts | between fights and on drops; **long takes inside a combo** | every 2-8 s, on bars |
| typical shot | 0.7-1.5 s between fights, 3-12 s for a combo | 2-8 s |
| text | big glow words, kinetic lyrics, kill callouts | feature label (bold title + small sub) per shot, full-frame text cards, logo |
| end | short glow text on black or a freeze of the last hit (variant `aggressive`/`neon`) | logo/name big over moving footage, fade (variant `cinematic`) |

Set the job `"style"` (`gaming`, `pvp`, `trailer`, `kinetic`): end-screen variant, beat-fx preset and the speed rule
follow from it.

## Rules

1. **Frame rate first**: record 60 fps (120/240 for slow motion) and keep `project.fps` = capture fps end to end;
   odd capture rates (55, 59.94, 144): [frame-rates.md](frame-rates.md).
   Never fake 60 fps from 30 (`interpolate` only knowingly; it warps HUD text and edges).
2. **Gameplay at 1x.** Speeding a fight up to hit the beat reads as fast-forward (x2/x4). Combos run at 1x, slow motion
   on the hit when the capture allows it (`velocity: {hit, slow: 0.5}`), cuts between combos on beats, `sync` to land a
   kill frame on a beat. >1x is opt-in per event (`allowFast`) for B-roll or transitions.
3. **Crisp 60 fps**: no motion blur on normal-speed gameplay. `motionBlur` only blends where a ramp is fast; with
   high-fps captures use none. Speed is shown with `edge-blur` (sharp centre, blurred edges) and transitions.
4. **One accent per beat**: flash / punch / shake / RGB / glitch / grade change - not all at once; the drop gets the
   package. Let the beat map place them (`{"auto": map, "preset": "montage" | "pvp"}`), then adjust by hand.
5. **Colour**: a neutral, consistent base grade; colour washes are short accents on drops/kills (a bar of tint,
   then back to base) - never a tint that stays on. Trailers: one consistent grade (golden/blue hour, vignette, bloom).
6. **Text** is big, bold, glowing and animated in *and* out - no small plates, no corporate templates. Kinetic
   lyrics on vocals; one huge word on the drop. Captions at the bottom are the **song lyrics** (`lyrics.py`),
   never invented narration. Keep callouts away from in-game UI (nametags, "VICTORY" banners, scoreboards): set `y`.
7. **Sound**: music carries the edit; impact/boom on drops, riser into them, whoosh on zoom-blur transitions, a
   filtered "breather" before the drop. Game sound low or muted except signature hit sounds.
8. **Opening**: hook-first on short-form (compress any dark intro to < 1 s); cold open or a titled `intro` sequence
   over the song's build on YouTube, hitting into the action on the drop ([motion.md](motion.md#intros-and-structure)).

## Vertical (9:16) from 16:9 gameplay

- The HUD must be **whole or gone**: `"hud": "keep"` (cropped out of the action and laid as a steady band at the bottom
  of the frame - zooms, punches and shakes never move it) or `"hud": "drop"` (crop above it; `center: true` keeps the
  crosshair centred). `vep.py hud clip.mp4 --preview p.png` measures the region; preset `minecraft` = GUI scale 2 at 1080p.
- Centre the action, not the frame: `focus` on the player/crosshair; check nametags and HUD text at the frame edges
  in every punch-in (a 9:16 crop is ~3x the 16:9 magnification - edge text gets sliced or blown up).
- Alternatives: `backdrop` (the full 16:9 shot letterboxed over a blurred copy of itself) or a split (`box`) with a
  second angle / facecam.
- Progress bars are optional and off by default in montages; when used they run edge to edge on the top or bottom
  edge.

## Delivery
- YouTube: `"youtube-4k-upload": {"base": "16x9", "render": {"resolution": "2160p", "quality": "high"}}` (60 fps kept).
- Shorts/TikTok: the `9x16` format, `quality: high`.
- Discord: `vep.py fit in.mp4 out.mp4 --mb 10` from the 1080p file.
- Footage of your own play is the usual source; whether you may publish or monetise it depends on each game's video
  policy (Mojang publishes usage guidelines for Minecraft) - this toolkit grants no rights.

## Workflow for a PvP / combo montage (round 2 lessons)

1. `vep.py probe` every capture (real fps), `vep.py hits` every clip, `vep.py beatmap analyze` the song.
2. Structure: intro (hook-first, cold open, titled `intro`, or `intro: black` with typed text + PUM on the drop),
   fights as long takes with kills on strong beats (`beatmap montage`), outro (`win-darken` or `hard-cut`), a
   readable end card (`slam`, 4-6 s, CTA in the edit's language, socials and website).
3. Effects: `{"auto": map, "preset": "pvp", "skip": [...]}` + hand-placed `sat-pop` / `outline` / camera moves on the
   best moments; one accent per beat; tints only as short accents.
4. 9:16: `hud` keep/drop, punches at half strength (automatic), check nametags at the frame edges.
5. Previews: `vep.py preview job.json --tail 6` (the range really rendered, numbered files, GPU encode, sheet) -
   look at the sheet of every preview before showing it.
