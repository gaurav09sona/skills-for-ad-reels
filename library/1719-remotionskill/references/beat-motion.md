# Beat Motion.so — competitive deep analysis

**Target:** outperform motion.so on launch films, not copy their UI.

Load this before any launch film. Pair with `corpus/motion-so.md` and `corpus/motion-launch-deep.md`.

## What Motion.so actually wins on

| Layer | Motion.so | Why it works |
|-------|-----------|--------------|
| **Product** | Prompt → Research → Plan → Build → Edit | Trust — you see the work before pixels |
| **Research** | Live site read → extracted palette + type | No invented brand — accountability |
| **Plan** | Timecoded 4-beat storyboard before render | Cold Open → Hook → Product → Lockup |
| **Film craft** | Flythrough camera through kinetic type | Typography IS the environment, not slides |
| **Hook** | Full-bleed serif/sans BEFORE product chrome | Earns the reveal — never browser frame 1 |
| **Sound** | VO + cinematic score + arrangement arcs | Not loop + beeps |
| **Gallery** | Prompt shown behind each output | Transparency = premium |
| **Iteration** | Element edit, not full regen | Studio feel |

## Where Motion.so is weak (our wedge)

| Gap | remotionskill advantage |
|-----|-------------------------|
| Black-box output | **Remotion source** — real code, reproducible, agent-editable |
| Generic AI motion | **Site-faithful product films** — LiveKit, Rork, Anara proofs |
| No dev audience | **skills.sh + GitHub** — installs into Cursor/Claude |
| Hallucinated UI | **Preflight + fidelity docs** — ship blockers |
| Template drift | **Anti-slop bar** — no mesh/glass/grid slop |
| One-shot only | **Series + ZoneSnap** — frame-safe, iterate beats |

## Mandatory 30s storyboard (match Motion, beat on phrase)

| # | Beat | Frames @30fps | Job |
|---|------|---------------|-----|
| 01 | Cold Open | 0–150 (5s) | Tension — one serif word, dark `#0D0F14`, micro-drift |
| 02 | The Hook | 150–420 (9s) | Kinetic type at angles — the one line before product |
| 03 | Product Reveal | 420–720 (10s) | Real site mirror + gallery video proof |
| 04 | Logo Lockup | 720–900 (6s) | Resolve — mark + install CTA |

**Never skip 02.** Never open on browser chrome.

## Camera (safe flythrough — not our old broken zoom)

```txt
World:     4 zones × 1080px tall (4320px total)
Viewport:  ZoneSnapViewport — translateY only, whip ≤0.12
Scale:     1.0–1.2 max — NEVER 4x+ (causes half-off-screen)
Rotation:  ≤6° rotateX on approach, flatten on lockup
Drift:     always — sin(frame) micro-translate on hero type
Cuts:      morph at zone boundaries, NOT opacity slideshow
```

## Visual system (Motion palette, remotionskill brand)

```txt
BG:      #0D0F14
Text:    #F0EFEC
Muted:   #8C9297
Accent:  #D9CCAC (cream — one warm accent only)
Serif:   Georgia / Times — display word only
Sans:    Inter — supporting lines
Mono:    JetBrains — research/plan chips, install
```

## Sound bar

- Cinematic hybrid: pad + arp, arrangement change at 0:10 and 0:22
- Cuts on phrase boundaries (108 BPM → 15f beats)
- No metronomic hi-hat beeps
- VO optional — if no VO, kinetic captions must carry hook

## remotionskill film must show (beat Motion on transparency)

1. **Prompt line** — one sentence brief (flash or corner chip)
2. **Research flash** — extracted palette from videoskill.ideatr.dev
3. **Plan chip** — storyboard beat labels 01–04
4. **Gallery proof** — real MP4s in product beat, not mock cards
5. **Install lockup** — `npx skills add github:arjunkshah/remotion-design-director -g -y`

## Ship checklist vs Motion.so

- [ ] 4 beats with timecodes documented in `storyboard.json`
- [ ] Research palette matches live site (not invented purple)
- [ ] Hook before product chrome
- [ ] Camera never clips — test frame 0, 150, 420, 720, 899
- [ ] Music on render
- [ ] No TransitionSeries opacity stack
- [ ] No mesh/glass/glow grid slop
- [ ] Product beat uses real site layout or full-bleed video

## Compare before ship

> Would Motion.so post this, or is it a contact sheet / slideshow / slop template?

If contact sheet → flythrough kinetic type.  
If slideshow → Series hard cuts with motion per beat.  
If slop → delete layers.
