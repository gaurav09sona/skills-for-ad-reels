# Anti-slideshow doctrine

Load with `launch-film-playbook.md`, `cracked-director.md`, and `corpus/motion-launch-deep.md`.

**Launch films: read `launch-film-playbook.md` first.** This doc explains why.

## The problem

Slideshow films = discrete scenes + TransitionSeries wipes + elements fade-up on static backgrounds.
**Real launch films** (Motion, Linear, studio work) = one continuous directed timeline with camera,
depth, morphs, and motion on **every frame**.

If muting the video feels like clicking through slides, it is not shippable.

## Slideshow tells (ship blockers)

| Tell | Why it fails |
|------|--------------|
| `TransitionSeries` as primary structure | Each beat is an isolated slide |
| Opacity crossfade between full-screen beats | Viewer feels "next slide" |
| Static camera for entire beat | Nothing alive between emphasis hits |
| Browser card slams center, holds, cut | Template mock, not a film |
| One layout per scene, no spatial world | No depth or continuity |
| Same entrance (fade-up) on every element | AI uniformity |
| Hi-hat metronome score | Sounds cheap/beepy |
| BeatPulse flash every downbeat | Reads as beeping |

## Real video language (mandatory for launch)

### 1. Flythrough camera (not scene swaps)

One `FlythroughViewport` drives the entire film. Camera travels through a **tall world**.

```txt
worldHeight: 4500–5500px
keyframes:   8–12 positions (worldY, scale, rotateX/Y)
whip zooms:  2+ moments (scale punch in 10–16 frames)
zoom range:  0.8x – 6.5x
```

### 2. Single world, not scene stacks

All content in one spatial layout. Beats are **Y-zones** the camera flies through.

### 3. Depth + parallax

```txt
Far:    atmosphere, grain, light streak — slow drift
Mid:    typography, UI chrome — camera speed
Near:   accents, cards — faster parallax
```

### 4. Morph / match-cut (not opacity)

Bridge zones with shared elements — color block → CTA, hero word → URL bar, continuous scroll.

### 5. Living canvas

Every frame has motion: light sweep, grain, micro-drift, staggered element drift.

### 6. Angled typography

Words at -8° to +8° in scattered planes. Camera flies **past** type — not centered fade-up.

## Implementation (Remotion)

```txt
showcase/src/utils/flythrough.ts           — useFlythrough, whipZoom
showcase/src/components/film/FlythroughViewport.tsx
showcase/src/components/film/LaunchFlythroughWorld.tsx
showcase/src/components/film/ProductFlythroughWorld.tsx
```

**Do not** structure launch films as:

```tsx
// WRONG — slideshow
<TransitionSeries>
  <Sequence><SceneA /></Sequence>
  <Transition /><Sequence><SceneB /></Sequence>
</TransitionSeries>
```

**Do:**

```tsx
// RIGHT — flythrough film
<FlythroughViewport keyframes={FLY} worldHeight={5200}>
  <TallWorld />  {/* all zones in one spatial layout */}
</FlythroughViewport>
```

## Motion.so reference

Adish Jain's Motion launch (@_adishj):

- Camera push through type into product
- Whip zoom at reveal
- No visible scene template
- Cinematic score with arrangement arc

Study: `corpus/motion-launch-deep.md`

## Ship gate

Before delivery:

1. Flythrough with 8+ camera keyframes?
2. 2+ whip zooms?
3. Zero opacity crossfade between full-screen beats?
4. Zero TransitionSeries as primary structure?
5. Real chord-score music (not hi-hat metronome)?
6. Slideshow detector: ≤1 YES?

**2+ failures = rebuild.** Load `launch-film-playbook.md`.
