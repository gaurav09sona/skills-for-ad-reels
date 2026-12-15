# Showcase-worthy — Remotion collage bar

**Every remotionskill video must be worthy of [remotion.dev/showcase](https://www.remotion.dev/showcase).**

Not someday. Not v2. **Every render in `website/gallery/`.**

Reference entries: **AnimStats** (stat motion), **Motion.so** (launch pipeline), **Linear** (restraint).

---

## What gets into Remotion showcase

| Trait | Showcase films | Our requirement |
|-------|----------------|-----------------|
| **Subject** | Data viz, product UI, kinetic type — not slides | Stat count-up OR real UI OR full-bleed video per beat |
| **Craft** | Springs, counters, chart builds feel intentional | `humanMotion.ts` drift + stagger |
| **Sound** | Music bed, phrase cuts | `Audio` on every gallery MP4 |
| **Polish** | Grain, grade, vignette | `FilmGrain` + `CinematicVignette` on every film |
| **Code** | Open Remotion — reproducible | Ship source in `showcase/src/` |
| **Frame** | Nothing clipped, nothing empty | ZoneSnap only; QA stills mandatory |

---

## Film catalog (gallery must match)

| Composition | Duration | Bar | Output |
|-------------|----------|-----|--------|
| `LaunchTrailer` | 30s / 900f | Motion.so 4-beat | `gallery/launch-trailer.mp4` |
| `LiveKitFilm` | 18s / 540f | AnimStats + UI | `gallery/livekit.mp4` |
| `RorkFilm` | 18s / 540f | AnimStats + mobile | `gallery/rork.mp4` |
| `AnaraFilm` | 18s / 540f | AnimStats + doc split | `gallery/anara.mp4` |
| `SyncLabsFilm` | 18s / 540f | AnimStats + timeline | `gallery/sync-labs.mp4` |
| `YCCohortFilm` | 18s / 540f | AnimStats + brand | `gallery/yc-summer-2027.mp4` |

Re-render entire gallery after any film architecture change:

```bash
cd showcase && ./scripts/render-gallery.sh
```

---

## Showcase submission test (internal — run before every gallery update)

Watch each MP4 with sound. **All YES:**

1. Would you submit this to Remotion showcase without embarrassment?
2. Does beat 01 hook in <3s (stat or kinetic type — not black frame)?
3. Is there visible motion every 1–2 seconds?
4. Does it look **human-directed** (not uniform fade-up slideshow)?
5. Could a viewer name the **product** after one watch?
6. Is the Remotion code something you'd open-source proudly?

**Any NO → do not update `website/gallery/`. Fix and re-render.**

---

## Human + showcase together

Showcase-worthy without human craft = polished slop.  
Human craft without showcase subject = art film, not product proof.

**Both required.** Load `human-craft.md` on every session.

---

## Compare to AnimStats specifically

AnimStats wins on:

- Big number as hero in first seconds
- Bar chart / progress motion
- Bold type hierarchy
- Short, dense, loopable energy

Our product films beat AnimStats when they add:

- **Real product UI** in beat 03 (not generic chart template)
- **Site-faithful** copy and palette
- **Open Remotion** source agents can fork

---

## Repo pride checklist

- [ ] Every composition in `showcase/src/Root.tsx` renders without error
- [ ] Every gallery MP4 has audio stream (`ffprobe` check)
- [ ] `showcase/README.md` documents each composition
- [ ] `projects/*/storyboard.json` exists for launch + each product
- [ ] Site gallery matches latest renders
- [ ] Skill docs point to working code paths — not theory only

```bash
ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 website/gallery/livekit.mp4
# must print: audio
```
