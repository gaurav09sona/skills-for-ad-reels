# Reviewing the film

Review stills before rendering the whole film, and again on the final render. A full render takes
minutes; a contact sheet takes seconds.

```bash
node stills.mjs stills                 # 16 frames + sheet.jpg + lint/health (prints "clean" or fixes)
node stills.mjs stills --quick         # 8 frames, small sheet
node stills.mjs stills --scene export  # only one scene, after fixing it
node stills.mjs stills 3.2 3.7 6.1     # specific moments: each caption's middle, each payoff, each cut
```

Read `stills/sheet.jpg` first, then any single frame at full size that looks doubtful (crop with
`sips -c <h> <w> --cropOffset <y> <x> in.jpg --out crop.jpg` on macOS).

## The checklist

Pacing
- [ ] Product on screen by ~2.5 s; first interaction by ~7 s.
- [ ] Each payoff holds ≥0.8 s before the camera moves or the scene cuts.
- [ ] No scene ends mid-motion or on a half-loaded page under the wipe.
- [ ] Total 20–30 s.

Readability (judge at 720p — that's what a phone feed shows)
- [ ] Every caption fully readable and on screen long enough (lint).
- [ ] Captions never cover UI that matters; nothing important cropped by the camera.
- [ ] Every crop/push-in is fitted to a measured subject (`a.frame`); no frame edge cuts through
      text, a control row, a component outline or the moving payoff (check stills at full size).
- [ ] The UI text the viewer must read is pushed in to ≥1.3×.
- [ ] The cursor doesn't sit on the label it clicks.
- [ ] No double exposures (text over text) during cuts.

Smoothness
- [ ] `--verbose` cadence: long holds only where the UI is actually still. A long hold during
      motion = the take ran out or the capture fps was low.
- [ ] No frozen frames from takes running out (lint).

Brand
- [ ] Colours, font, weights, radii match the product's source; real logo asset; real illustrations.
- [ ] One highlight colour on hook/end card (premium: the accent word itself); captions quiet (no dark pill).
- [ ] Copy spelled and punctuated the product's way; consistent across captions.

Restraint (premium finish, storytelling.md §11)
- [ ] One idea per shot: one caption, one camera move, nothing decorative competing with the UI.
- [ ] The void stays quiet; the colour is on the UI and the one accent word. At most one flash, and
      never a bright ground behind a light window.
- [ ] The brand's own font on every title and caption (no system fallback), the same size per role.
- [ ] Cuts glide: you notice the product moving, not the transition.

Energy (expressive finish, storytelling.md §12)
- [ ] The energy curve holds: the hook hits, the first scene steps down, the film climbs, and the
      differentiator is the clear peak (loudest ground, strongest card, signature sound, the music's lift).
- [ ] One star per beat: the supporting layers back it up and don't compete with it.
- [ ] The UI still reads under everything: no look or frag over a payoff, post passes over clips at
      mix ≤0.5, titles ≥3:1 and the highlighted word knocked out (lint).
- [ ] Still this brand: its gradients, colours, font and art; LYGIA and vhs chosen for the brand.

Sound (listen to the render)
- [ ] Every cut on the beat (lint). Clicks land on the ripple; premium: no whooshes, ≤3 cues, nothing
      louder than the music swell; expressive: ≤6 cues, the recorded sounds in one family, the biggest
      hit on the differentiator.
- [ ] The music develops: quieter intro, a break before the differentiator, a lift on it, variation
      after. If it sounds like one bar on repeat, mark the differentiator `lift: true`.

## Final verification

- `afinfo out.mp4` (macOS) or `ffprobe` — audio track present, duration = END.
- Frame-cadence spot check: step through a few seconds of a busy scene; motion should be even.
- File size: ~2 MB per second at 1080p60 is normal.

## Deeper review (optional)

For a launch film, two independent passes catch what one misses: a story/pacing critique and a
readability/brand critique, each reading ~25 frames from the render against this checklist and the
product's source. Fix the top issues, re-render stills, and stop — don't loop forever.
