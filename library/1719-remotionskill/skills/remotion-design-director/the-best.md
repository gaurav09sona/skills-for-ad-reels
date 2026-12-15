# THE BEST — remotionskill bar

**Goal:** beat Motion.so on launch films. Pass Remotion showcase (AnimStats bar). Never ship slop.

Load this file **first** every session. Then load the four pillars below.

## Session start (non-negotiable)

```txt
1. references/the-best.md          ← you are here
2. references/showcase-worthy.md   ← Remotion collage bar — every video
3. references/human-craft.md       ← directed, not generated
4. references/beat-motion.md       ← 30s launch / Motion.so
5. references/showcase-caliber.md  ← 18s product / AnimStats
6. references/anti-slop.md         ← instant fail tells
7. references/remotion-first.md    ← code discipline
```

Pair with **official Remotion skills** for APIs. This skill governs taste and ship gates.

---

## Pick your film (one path — do not blend)

| User wants | Duration | Architecture | Reference |
|------------|----------|--------------|-----------|
| **Launch / trailer / remotionskill** | 30s / 900f | Invent world + camera | `beat-motion.md` |
| **Product / company / gallery** | 15–24s | **Invent per brand** — `Series` hard cuts OR unique camera | `showcase-caliber.md`, `unique-every-time.md` |
| **shadcn / component UI** | 15–24s | `Series` + component beats | Compact shadcn section in SKILL.md |

**Default camera:** invented per film — hard cuts via `Series`, or safe snap if zones are truly different.  
**Forbidden default:** cloning `ShowcaseProductWorld` with new colors. Vertical zone scroll on every film. Stat→hook→UI→grid lockup as a template.

---

## Launch film — copy this structure

**Files:** `showcase/src/components/film/LaunchMotionWorld.tsx`, `LaunchCinematicFilm.tsx`

```txt
Beat 01  0–150f   Cold open — prompt chip, research palette, plan flash, "Directed."
Beat 02  150–420f Kinetic hook — angled type BEFORE browser chrome
Beat 03  420–720f Product — site mirror + real gallery MP4s
Beat 04  720–900f Lockup — mark + install CTA
```

```tsx
<ZoneSnapViewport zones={LAUNCH_MOTION_ZONES} frameStops={[0, 150, 420, 720]}>
  <LaunchMotionWorld />
</ZoneSnapViewport>
```

Document beats in `projects/[name]/storyboard.json`.

---

## Product film — quality bar, NOT one template

**Showcase caliber = what good looks like** (stat motion, real UI subject, human craft, music).  
**It is NOT** "clone ShowcaseProductWorld and swap the logo."

Before any product film code:

```txt
1. Load unique-every-time.md + anti-template-manifesto.md
2. Write projects/[name]/design-variation.json — 8+ diffFromShowcase items
3. Invent topology (radial, split-lane, macro-open, ticker, orbit, etc.)
4. Build bespoke composition — do NOT import ShowcaseProductWorld
```

**Reference example only** (legacy gallery — do not copy): `ShowcaseProductWorld.tsx`

**Radically different example:** `OuraRingFilm.tsx` — Series hard cuts, ring pulse, ECG line, radial donut. No zone scroll.

```tsx
// Preferred for new product films — hard cuts, invented beats
<Series>
  <Series.Sequence durationInFrames={100}><BeatA /></Series.Sequence>
  <Series.Sequence durationInFrames={140}><BeatB /></Series.Sequence>
</Series>
```

Ship blocker: if a designer recognizes the remotionskill scroll template → fail.

---

## Visual system (proven — do not invent purple)

```txt
BG:      #0D0F14
Text:    #F0EFEC
Muted:   #8C9297
Accent:  #D9CCAC (one warm accent)
Serif:   Georgia — display word only
Sans:    Inter — supporting
Mono:    JetBrains — chips, install, metrics
```

Extract palette from **live site** when brand exists. Never hallucinate mesh/glass gradients.

---

## Motion recipe (what "THE BEST" feels like)

| Principle | Rule |
|-----------|------|
| **Subject** | Every beat has a visual subject — stat, type, UI, or video |
| **Density** | 2–3 motions per beat, then micro-drift hold |
| **Cuts** | `Series` hard cuts or zone snap — **never** opacity slideshow |
| **Stats** | Count-up numbers + bar builds in first 3 seconds (showcase bar) |
| **Sound** | Music on every promo render — chord pad, phrase cuts |
| **Frame** | Test stills at beat boundaries before ship |

```tsx
// Motion primitives — use these, not random springs everywhere
interpolate(frame, [0, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
spring({ frame, fps, config: { damping: 18, stiffness: 120 } })
useSlam / AnimatedCounter / StatCardGrid  // showcase/src/
```

---

## Ship blockers (THE BEST — all must pass)

1. Content clipped or half off frame
2. Opacity-only slideshow between full-screen beats
3. Beat static >48 frames with no motion or drift
4. **No music** on promo/launch render
5. Mesh / glass / glow grid / purple gradient slop
6. Copy-heavy beat with no visual subject
7. Hook opens on browser chrome (launch films)
8. Launch missing beat 02 kinetic type
9. Product film missing stat count-up in beat 01
10. First render shipped without frame QA

---

## Frame QA (mandatory before delivery)

| Film | Test frames @30fps |
|------|---------------------|
| Launch 30s | 0, 30, 150, 300, 420, 600, 720, 899 |
| Product 18s | 0, 30, 90, 180, 300, 420, 539 |

```bash
cd showcase && npx remotion still LaunchTrailer /tmp/qa.png --frame=420
```

If frame is black, empty, or clipped → fix zone timing before re-render.

---

## Render & deliver

```bash
cd showcase
npx remotion render LaunchTrailer ../website/gallery/launch-trailer.mp4
npx remotion render LiveKitFilm ../website/gallery/livekit.mp4
```

Final MP4 must have audio stream. Deploy site: `./website/deploy-videoskill.sh` only.

Install command for lockups:
```bash
npx skills add github:arjunkshah/remotion-design-director -g -y
```

---

## Compare before ship (30-second test)

Watch with sound. Answer honestly:

| Question | Must be YES |
|----------|-------------|
| Would Motion.so post this launch film? | |
| Would this sit next to AnimStats on remotion.dev/showcase? | |
| Does every beat have a visual subject (not just words)? | |
| Is the camera always in frame? | |
| Would design Twitter call it "AI slop"? | **Must be NO** |

**Any NO on rows 1–4 or YES on row 5 → fix weakest beat, re-render, re-test.**

Do not add more layers. Fix the weakest beat: more stat motion, stronger type angle, real UI, or tighter cut.

---

## Fast workflow (ship in one session)

```txt
1. One-line Creative Read
2. Load showcase-worthy + human-craft (every video)
3. Pick film type → load beat-motion OR showcase-caliber
4. Write storyboard.json with frame stops
5. Clone LaunchMotionWorld or ShowcaseProductWorld — adapt copy/colors
6. Apply humanMotion drift + stagger on holds
7. Frame QA at boundaries
8. Render with music
9. 30-second test (really-good-bar.md)
```

**Do not** run 12-axis roulette, preflight-uniqueness, or adversarial review unless user explicitly asks for invented worlds.

---

## Optional (only when user asks)

| Need | Load |
|------|------|
| Site-faithful audit | `product-site-fidelity.md` |
| Corpus / steal sheets | `pro-launch-corpus.md`, `corpus/motion-so.md` |
| Invention / unique worlds | `design-invention.md`, `unique-every-time.md` |
| 5-pass client polish | `director-playbook.md`, `creative-excellence.md` |
| shadcn component films | SKILL.md compact shadcn section |

---

## Proof (what THE BEST looks like)

Live gallery: **https://videoskill.ideatr.dev**

| Film | Bar |
|------|-----|
| Launch trailer 30s | Motion.so 4-beat flythrough |
| LiveKit, Rork, Anara, Sync | Remotion showcase AnimStats stats + UI |
| All | Open Remotion source, reproducible, agent-editable |

**This is the wedge:** Motion.so quality + showcase stats motion + no black box + no slop.
