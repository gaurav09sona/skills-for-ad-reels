# Motion (motion.so) — corpus entry

**Category:** AI motion design · launch films · cinematic kinetic  
**URL:** https://motion.so  
**Typical duration:** 30s hero + social cuts  
**Tone:** Cinematic dark, serif display + kinetic sans, confident, studio-polished

## What makes it pro (steal this)

### 1. Five-step studio pipeline (before any pixels)

```txt
Prompt → Research → Plan → Build → Edit
```

- **Prompt:** one-sentence brief — the whole creative intent.
- **Research:** read the live site; extract real palette, type, social refs — never invent brand.
- **Plan:** storyboard **scene by scene with timecodes** before rendering.
- **Build:** full production (motion, VO, music, captions) per plan.
- **Edit:** iterate elements — not full regen.

remotionskill must mirror **Research + Plan gates** before Remotion code.

### 2. Standard 30s storyboard beats

Motion's own launch storyboard structure:

| # | Beat | Time | Job |
|---|------|------|-----|
| 01 | Cold Open | 0:00–0:05 | Tension, brand atmosphere, no exposition |
| 02 | The Hook | 0:05–0:14 | Bold kinetic type — the one line that matters |
| 03 | Product Reveal | 0:14–0:24 | Real product / site / UI proof |
| 04 | Logo Lockup | 0:24–0:30 | Resolve — CTA + mark |

**Do not skip The Hook.** AI films jump straight to browser mock. Motion earns the reveal with typography first.

### 3. Visual language

- **Dark cinematic base** — `#0D0F14` not generic `#000`.
- **Serif display + kinetic sans** — display word in serif; supporting in tight sans.
- **Monochrome discipline** with one warm accent (`#D9CCAC` on Motion site).
- **Designed scenes** — typography IS the scene; not text over stock.
- **Real motion design** — not flat clips stitched from stock.

### 4. Research output (show your work)

Motion surfaces extracted brand palette in UI:

```txt
#0D0F14  #575860  #8C9297  #D9CCAC  #F0EFEC
```

remotionskill creative brief must list **extracted palette from site** — same accountability.

### 5. Gallery pattern

- Show **prompt behind each video** — transparency builds trust.
- Multiple formats from one brief (hero + social cuts).

## Steal sheet for remotionskill

```md
Pipeline:     Prompt → Research → Plan → Build → Edit (mandatory gates)
Storyboard:   Cold Open → Hook → Product Reveal → Lockup
Hook:         full-bleed kinetic type BEFORE browser chrome
Research:     site URL → palette + type + hero copy verbatim
Plan:         timecoded storyboard.json before IDE
Visual:       cinematic dark, serif display, kinetic sans
Anti-AI:      no browser-first open; no skip hook beat
```

## Never (Motion would not ship)

- Flat slideshow of centered headlines
- Browser mock as frame 1 with no kinetic hook
- **TransitionSeries as primary launch structure** (slideshow — see `anti-slideshow.md`)
- Full-scene wipe/fade between beats
- Static camera for entire beat with no micro-drift
- Brand palette invented without site read
- Scene code without timecoded plan
- Stock footage aesthetic

## Apply in showcase

See `showcase/src/components/cinematic/` — `ColdOpenCinematic`, `KineticHook`, `StoryboardChip`.

Default gallery film structure matches Motion beats 01–04.
