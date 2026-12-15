# Motion launch film — deep analysis

**Category:** AI motion · launch benchmark · flythrough  
**Source:** motion.so launch, @_adishj X posts  
**Duration:** ~30s hero  
**Tier:** S (mandatory study for all launch films)

## Frame-by-frame beat map

| Time | Beat | Camera | Visual | Audio |
|------|------|--------|--------|-------|
| 0:00–0:04 | Cold open | Extreme close-up, scale 4x+, pull back | Dark cinematic, serif display word | Sparse pad, sub hit |
| 0:04–0:10 | Tension hold | Slow drift, micro-rotate | Atmosphere only — no copy dump | Pad swells |
| 0:10–0:18 | Kinetic hook | Fly through type planes | Words at angles in 3D space | Arp enters, build |
| 0:18–0:24 | Product reveal | **Whip zoom INTO** browser/UI | Match cut on color/shape | Drop or lift |
| 0:24–0:30 | Lockup | Pull back to resolve | CTA + mark | Outro chord |

## Camera signature (THE steal)

Motion does NOT cut between scenes. Camera **flies**:

- Start inside typography (scale 4–6x)
- Whip zoom at product reveal (scale 2–3x in 10 frames)
- Continuous Y travel through tall world
- Micro-drift always — never frozen
- rotateX 8–18° on approach, flatten on lockup

```txt
Zoom range: 0.8x – 6x in one film
Whip moments: minimum 2
Opacity crossfade between beats: NEVER
```

## Typography

- Serif display for first word (Georgia/Instrument-style)
- Tight sans for supporting
- Words scattered at **angles** (-6° to +8°) — not centered stacks
- Kinetic = camera moves past type, type doesn't just fade up

## Sound

- Cinematic hybrid: chords, pad, arp — NOT hi-hat metronome
- Arrangement change at 0:10 and 0:22
- Cuts on phrase boundaries
- No notification beeps

## Steal sheet

```md
Camera:     flythrough tall world, scale 4x open, 2+ whip zooms
Transitions: morph/match-cut, never full-scene opacity fade
Type:       angled scattered planes, serif + sans
Hook:       before browser, earned reveal
Sound:      chord pad + arp, arrangement arc
Never:      slideshow wipes, centered fade-ups, beepy 8th hats
```

## Never

- TransitionSeries scene stack
- Opacity 0→1 between full-screen beats
- Static camera > 36 frames
- Generic SaaS gradient
- Procedural metronome as score

## remotionskill implementation

`FlythroughViewport` + `LaunchFlythroughWorld` — spatial world 5000px, camera keyframes with whip flags.
