# Gaming edits: what pro montages, PvP edits and trailers do (agent notes)

Distilled from a frame-by-frame study of professional game montages, combo edits and server trailers (cut detection,
cut rhythm vs. beats, contact sheets around cuts at 10-15 fps). Public guide: `docs/styles-gaming.md`.

## Measured rhythm
- Combo/PvP edits: 3-35 real cuts per minute depending on the editor; median shot 0.7-1.5 s between fights,
  3-12 s inside a fight (one edit had 3 real cuts in 65 s). The energy is in effects on the beat, not in cuts.
  Most "cuts" a scene detector finds in such edits are flash, glitch or whip frames.
- Trailers: 6-15 cuts/min, median shot 2-8 s (4-23 beats), cuts on bars, long drone/camera moves.
- Hooks open dark (fade from black, 0.5-5 s); on short-form compress that to < 1 s.

## Transitions seen most (in order)
1. zoom-blur / radial zoom-through (4-8 frames, centre stays readable) - `transitionIn: zoom-blur`
2. white flash on drops (1-3 frames full) - drop package / `flash`
3. colour-wipe whip with a hue jump between sections - `Whip` + `tint` change on the drop
4. glitch / RGB split / shake on hits (2-6 frames) - `glitch`, `rgb`, `shake`
5. 3D card/tilt, film-strip collages, grid backgrounds only in After-Effects-heavy edits - `card` effect

## Picture
- 60 fps stays crisp in the centre; blur lives at the edges (radial / wide-FOV) and only during transitions and
  speed-ups. Smearing the player = amateur. -> `edge-blur`, `motionBlur` only on fast ramps.
- PvP grade: near-monochrome base, one vivid hue per section that changes on each drop, blown whites, bloom.
  Trailers: one golden/blue-hour grade, strong vignette, bloom.
- HUD (hotbar, hearts, scoreboard) is kept small and whole in 16:9 - never cut in half.

## Text
- Big single words (40-60 % of the width) on drops; kinetic lyric lines that build word by word on the vocal with
  emphasis words alone and huge; creator tag in the first 1-2 s with glow; feature labels (bold title + small sub)
  in trailers. Glow in the accent colour everywhere; thin or no strokes; no plates/boxes.
- Captions at the bottom of music edits = the song lyrics.

## End cards
- Montage: 3-15 s, glow text on black whose colour cycles ("LIKE & SUB"), or the freeze of the last hit with an
  aggressive title. Trailer: name/logo big over moving footage, slow scale-down, fade to black; or a full-frame
  branded card with room for end-screen elements. Never a small grey box; never a corporate template after an
  aggressive edit.

## Vertical
- None of the studied pro edits was vertical; for 9:16 keep the HUD whole as a steady band or crop it out, keep the
  crosshair/player centred, and check nametags/HUD text at the frame edges in every punch-in.
