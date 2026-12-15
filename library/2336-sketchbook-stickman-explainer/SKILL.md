---
name: sketchbook-stickman-explainer
description: Complete, zero-hallucination manual for creating natural hand-drawn Sketchbook Stick-Man + Taped Lined-Notebook Explainer videos in HyperFrames (HTML + SVG + GSAP + ElevenLabs TTS). Written specifically so lightweight/Flash AI models can execute every step—scriptwriting, voiceover synthesis, notebook layout, stick-man rigging, GSAP timing, validation, and rendering—without guessing or hallucinating.
---

# Sketchbook Stick-Man + Taped Notebook Explainer Skill (Complete Manual for All AI Models)

> **READ THIS FIRST (CRITICAL RULES FOR FLASH / LIGHTWEIGHT MODELS)**:
> 1. **DO NOT GUESS OR INVENT CODE**: Everything you need—how to write the script, how to generate the ElevenLabs voiceover, the exact CSS, the HTML skeleton, the Stick-Man JavaScript builder, the SVG props, and the GSAP timing math—is written verbatim below. Copy-paste these patterns directly.
> 2. **NEVER RENDER WITHOUT USER APPROVAL**: You must always stop after Step 5 (capturing the 4 preview PNG snapshots) and show them to the user. Only run `npx hyperframes render` after the user explicitly replies **"yes"** or **"ACC"**.
> 3. **ENGLISH-ONLY**: Every word of voiceover, caption text, SVG labels, and notebook lines MUST be 100% English.

---

## 0. The 6-Step Execution Loop (Follow in Exact Order)

Whenever the user asks you to make a Sketchbook Stick-Man explainer video for a topic or chapter:

- [ ] **Step 1 (Choose Scene Count & Write `script.json` + Visual Plan)**: Read the source chapter/topic. Choose the correct scene count from **Section 1A** (**4 scenes** for a ~1-minute short pilot, **8 scenes** for a ~3-minute breakdown, or **12–16 scenes** for a full **5–6 minute chapter explainer**). Write the narration script into `learning-videos/<project-slug>/script.json` and plan each scene using **Section 1 & Section 2** below.
- [ ] **Step 2 (Copy Template & Fonts)**: Copy `package.json` and `fonts/*` from this skill's `template/` folder into `learning-videos/<project-slug>/`.
- [ ] **Step 3 (Generate ElevenLabs Voiceover & Timings)**: Run `scripts/generate_elevenlabs_vo.py "learning-videos/<project-slug>"`. It dynamically detects all scenes (`S1`..`SN`), synthesizes `audio/voiceover.mp3`, saves `audio/manifest.json`, and **prints the exact HTML tags (`<section id="scene-1..N">` and `<div id="cap-0..M">`) plus recommended snapshot `--times`** to your terminal.
- [ ] **Step 4 (Assemble `index.html`)**: Copy the verbatim HTML/CSS/JS skeleton from **Section 4 & Section 5**, paste the `<section id="scene-1..N">` and `<div id="cap-0..M">` tags printed by Step 3, and populate each scene using the SVG prop recipes in **Section 6** and the GSAP timing formula in **Section 7**.
- [ ] **Step 5 (Validate & Preview — MANDATORY STOP GATE)**:
  1. Run `npx hyperframes check "learning-videos/<project-slug>"` and verify **0 errors**.
  2. Run `npx hyperframes snapshot "learning-videos/<project-slug>" --at "<t1,t2,...>" --no-end -o "<output-dir>"` using the `--at` timestamps printed by Step 3 to produce preview PNGs.
  3. **STOP HERE.** Show the preview PNGs to the user and ask for approval before rendering.
- [ ] **Step 6 (Render 1080p MP4 — Only After User Says "Yes")**: Run `npx hyperframes render "learning-videos/<project-slug>" --quality looks --output "learning-videos/exports/<Output_Name>_1080p.mp4"`.

---

## 1. How to Write the Narration Script (`script.json`) & Scale Scene Count

### A. The Golden Pacing Law (NEVER Cram 5–6 Minutes into 4 Scenes!)

> **SUPREME PACING RULE**: Every `<section id="scene-N" class="clip">` represents **one left-stage stick-man drawing + one right-hand lined notebook page**.
> - A single notebook page can only hold **5 to 6 handwritten lines** before it is full.
> - A single stick-man stage becomes boring if it stays on screen longer than **28 seconds**.
> - Therefore, **1 Scene MUST ALWAYS be 18 to 28 seconds long (`2 to 3 spoken narration lines`)**!
> - **NEVER** put 60+ seconds of narration into a single scene, and **NEVER** use only 4 scenes when the user asks for a full 5–6 minute chapter explanation video!

Use this exact scaling table to pick your scene count (`S1`..`SN`):

| Video Format | Target Duration | Required Scene Count (`S1`..`SN`) | Total Narration Lines (`script.json`) | Lines per Scene |
|---|---|---|---|---|
| **Short Concept Pilot / Summary** | **1.0 – 1.5 min** (`60–90s`) | **4 scenes** (`S1`..`S4`) | **8 – 10 lines** | `2–3` lines/scene |
| **Mid-Length Topic Explainer** | **2.5 – 3.5 min** (`150–210s`) | **7 – 9 scenes** (`S1`..`S8`) | **18 – 24 lines** | `2–3` lines/scene |
| **Full Chapter Explainer (`@IRinANutshell` Standard)** | **5.0 – 6.5 min** (`300–390s`) | **12 – 16 scenes** (`S1`..`S14`) | **32 – 42 lines** | `2–3` lines/scene |

---

### B. How to Extract Scenes from ANY Chapter (Do NOT Force a Rigid Template!)

Every chapter in `_chapters/` is different: some are **historical timelines** (World Wars, Cold War, Ancient Diplomacy), some are **legal rules** (UNCLOS, Geneva Conventions), some are **research methods or game theory** (Prisoner's Dilemma, Putnam's Two-Level Games), and some are **theoretical debates**.

> **CRITICAL RULE FOR FLASH MODELS**:
> - **NEVER** force theories, EU/ASEAN, or case studies into a chapter that does not contain them!
> - **100% of your scenes must come directly from the actual `##` (H2) and `###` (H3) headings inside the chapter file you read.**

Follow this exact **4-Step Chapter-to-Scene Extraction Procedure**:

1. **Read the Chapter's Headings First**:
   Open the target `_chapters/<module>/<chapter>.md` file and list all of its `##` and `###` sections in the exact order written by the author.
2. **Convert Sections into Scenes Using the `2–3 Lines per Scene` Rule**:
   - **Scene 1 (`S1`)**: Always the **Opening Hook / Core Problem** from the chapter's introduction (`2 lines`: 1 concrete event/problem + 1 sharp question).
   - **Middle Scenes (`S2` .. `S(N-1)`)**: Walk through the chapter's `##` sections in order:
     - If a `##` section is short (1 core idea), make it **1 scene** (`2–3 narration lines`).
     - If a `##` section is long or has multiple sub-points/events/mechanisms (`###`), split it into **2 or 3 consecutive scenes** (`2–3 narration lines` each) so **no single scene ever exceeds 3 narration lines (~28 seconds)**.
   - **Final Scene (`SN`)**: Always the **Chapter Conclusion / Key Takeaway** (`2 lines` answering the `S1` question and summarizing the chapter's core lesson).
3. **Assign 1 of the 8 Visual LEGO Archetypes (Section 6) to Each Scene**:
   Instead of inventing broken SVG from scratch, pick the matching **Visual Archetype (`A` through `H`)** for each scene based on what that paragraph is explaining:

| Archetype Code | Visual Layout on Left Stage (`1040×840`) | When to Pick This Archetype (Works for ANY Topic) |
|---|---|---|
| **`A: PUZZLE_HOOK`** | Two stick-men acting out a conflict/event + big red `?` question mark | Opening hook (`S1`), paradox, security dilemma, or surprising historical event |
| **`B: MYTH_VS_REALITY`** | Left side draws a naive idea & crosses it out with a red `X` → Right side draws the real concept | Defining a term, debunking a myth, or showing old vs. new order |
| **`C: SPLIT_DUEL`** | **Top half (`#sK-top`)** shows Option/View 1 (then dims to `0.45`) → **Bottom half (`#sK-bot`)** shows Option/View 2 | **Any 2-way comparison**: Theory A vs. B, Qualitative vs. Quantitative, Bilateral vs. Multilateral, Before vs. After |
| **`D: STEP_STAIRCASE`** | 3-step staircase (`#sK-stairs`) + stick-man hopping up step 1 → step 2 → step 3 | **Any 3-stage process**: escalation spiral, methodology steps, spillover chain, legal hierarchy |
| **`E: TIMELINE_CHAIN`** | Horizontal ground path with 3 dated milestones (`t1 → t2 → t3`) & stick-man walking left-to-right | **Historical chronology**: war phases, treaty evolution, Cold War dominoes, diplomatic history |
| **`F: BARRIER_FILTER`** | Red brick wall (`#sK-wall`) dividing Inside/Allowed (left) vs. Outside/Blocked (right) | Borders, tariffs, sanctions, sovereignty walls, maritime zones (UNCLOS), inclusion vs. exclusion |
| **`G: TABLE_OR_COURT`** | Round negotiation table (`yes` / `yes` / red `no.`) **OR** Judge bench with pounding red gavel | Diplomacy, treaty bargaining, UN veto, international law/courts (ICJ/ICC/WTO), domestic ratification |
| **`H: MULTI_GROUP_MAP`** | 2 to 4 organic hand-drawn blobs (`data-blob`) with small stick-men (`data-s="0.4"`) inside each | Typologies (3–4 types of states/regimes), multipolar blocs, alliances, or domestic interest groups |

> **Rule of Variety**: Never use the exact same Visual Archetype twice in a row (e.g., if `S3` uses `C: SPLIT_DUEL`, make `S4` use `D: STEP_STAIRCASE`, `F: BARRIER_FILTER`, or `G: TABLE_OR_COURT`).

---

### C. Strict Scriptwriting Rules (`script.json`)
1. **Word Count per Line**: Every line MUST be **12 to 22 words** (`~80 to 140 characters`).
   - *Why?* If a line is >25 words, the bottom caption pill wraps to 3 lines and triggers a layout overflow error in `npx hyperframes check`.
2. **2 to 3 Lines per Scene (`S1`, `S2`, ..., `SN`)**:
   - In `script.json`, tag each line with its scene ID (`"S1"`, `"S2"`, `"S3"`, ..., `"SN"`). `generate_elevenlabs_vo.py` automatically groups lines by `"scene"` and calculates the exact `data-start` and `data-duration` for every `<section id="scene-1">` through `<section id="scene-N">`!
3. **Write Numbers & Symbols as Words**:
   - ❌ Bad: `"Intergovernmental cooperation (ASEAN) keeps 100% sovereignty -> 1 veto stops all."`
   - ✅ Good: `"Intergovernmental cooperation, like ASEAN, preserves one hundred percent state sovereignty, but a single national veto freezes action."`
4. **Save as `learning-videos/<project-slug>/script.json`** (example below shows a 4-scene short; for longer videos, continue `"S5"`, `"S6"`, ..., `"SN"` for as many sections as the chapter has):
   ```json
   [
     {
       "scene": "S1",
       "text": "In 1951, six European war enemies signed away control over coal and steel, the very weapons of invasion."
     },
     {
       "scene": "S1",
       "text": "Why would any sovereign nation willingly surrender its own veto?"
     },
     {
       "scene": "S2",
       "text": "International Relations divides regionalism into two rival architectures."
     },
     {
       "scene": "S2",
       "text": "Intergovernmental cooperation, like ASEAN, preserves one hundred percent state sovereignty, but a single national veto freezes action."
     },
     {
       "scene": "S2",
       "text": "Supranational integration, led by the European Union, pools sovereignty into binding courts that override national parliaments."
     },
     {
       "scene": "S3",
       "text": "Ernst Haas called the engine neofunctional spillover: integrating one technical sector forces states to integrate currencies and borders next."
     },
     {
       "scene": "S3",
       "text": "Economist Jacob Viner showed why: zero internal tariffs create booming regional trade, while common external walls lock outsiders out."
     },
     {
       "scene": "S4",
       "text": "Today, twenty-first century power is no longer governed by one global body, but contested across competing regional fortresses."
     }
   ]
   ```

---

## 2. How to Write the Right-Hand Notebook Page (`.notes`) — Explanatory Study Notes Standard

The right side of the screen (`x = 1110..1850`) is a **taped, slightly rotated lined notebook sheet** (`width: 740px; height: 790px`, with `612px` of usable horizontal writing width to the right of the red margin line and `15` ruled lines vertically).
Each scene writes a **self-contained, explanatory page of student study notes** on the blue lines using the `W("#s1-n0", time)` helper.

### Strict Pedagogical & Layout Rules for `.notes` (CRITICAL — Prevents Cryptic Fragments & Left-Margin Cramping)
1. **NEVER write bare 2-word noun lists or cryptic telegraphic fragments!**
   - ❌ **FORBIDDEN (Cryptic / Too Short / Left-Hugging)**:
     - `"Historical material / economic base owns / factories & capital"` (broken grammar, cut-off words)
     - `"1. Research puzzle / 2. Literature review / 3. Hypothesis test..."` (bare labels with zero explanation)
     - `"1. Realism = Conflict / 2. Liberal = Function / 3. Construct = Symbol"` (robotic cheat-sheet shorthand)
   - ✅ **REQUIRED (Explanatory Study Notes — Concept + Mechanism + Takeaway)**:
     - Every bullet or numbered item **MUST** explain **what the concept means or how/why it works** in a clear, complete phrase of **6 to 8 words (`32 to 42 characters`)** so a student pausing the video can study directly from the notebook page!
2. **Optimal Character Width & Line Count (Fills ~80–85% of the Notebook Sheet Naturally)**:
   - **`.nt` (Title, `56px Caveat`)**: **18 to 26 characters** (e.g., `Karl Marx: Materialism`, `The 6-Step Research Cycle`, `Why IR Needs Social Theory`).
   - **`.nl` (Main Bullet / Numbered Line, `34px Patrick Hand`)**: **32 to 42 characters (`6 to 8 words`)**. Start main bullets with `• ` or `1. ` and use `→` to connect a term to its explanation (e.g., `1. Puzzle → Ask why an outcome occurs`).
   - **`.nl.in` (Indented Mechanism / Explanation Line, `padding-left: 28px`)**: **30 to 38 characters (`5 to 7 words`)**, prefixed with `→ ` so the visual hierarchy is unmistakable (e.g., `→ Who owns factories, land & capital`).
   - **`.nl.red` (Bottom Key Takeaway Line)**: **32 to 42 characters**, prefixed with `★ ` (e.g., `★ Every foreign policy rests on social theory!`).
   - **Line Count per Scene**: Use **1 `.nt` title** + **7 to 9 `.nl` lines** (plus 1 optional `<div class="nl gap"></div>` separator) so the notes fill ~75% of the vertical sheet evenly.
3. **Never Reuse `.notes` IDs (`#sX-n0..n9`) on SVG Elements**:
   - Reserve `id="sX-n0"` .. `id="sX-n9"` **exclusively** for `<div class="notes">` lines. Never give an SVG `<g>` on the left stage the same `id="sX-n1"` (use `id="sX-c1"` for SVG nodes), otherwise `document.querySelector` in `W()` will target the SVG instead of the notebook!
4. **Copy-Paste `.notes` HTML Pattern**:
   ```html
   <div class="notes">
     <div id="s2-n0" class="nt">Two Ways Regions Cooperate</div>
     <div id="s2-n1" class="nl">• Intergovernmentalism (ASEAN Way):</div>
     <div id="s2-n2" class="nl in">→ States keep 100% national sovereignty</div>
     <div id="s2-n3" class="nl in">→ Consensus rule: one veto blocks all</div>
     <div class="nl gap"></div>
     <div id="s2-n4" class="nl">• Supranationalism (European Union):</div>
     <div id="s2-n5" class="nl in">→ States pool authority in a high court</div>
     <div id="s2-n6" class="nl in">→ Majority voting &amp; binding union law</div>
     <div id="s2-n7" class="nl red">★ Pooling sovereignty overcomes veto gridlock!</div>
   </div>
   ```

---

## 3. How to Generate the ElevenLabs Voiceover & Exact Timings

You do **NOT** need to edit any Python code. Once you have saved `learning-videos/<project-slug>/script.json`, run:

```powershell
& "d:\PERSONAL PROJECT\IR-study-companion\.venv\Scripts\python.exe" "d:\PERSONAL PROJECT\IR-study-companion\.agents\skills\sketchbook-stickman-explainer\scripts\generate_elevenlabs_vo.py" "d:\PERSONAL PROJECT\IR-study-companion\learning-videos\<project-slug>"
```

### What This Script Does Automatically:
1. Synthesizes all 8 lines in `script.json` using **ElevenLabs Daniel** (`onwK4e9ZLuTAKqWW03F9`, model `eleven_multilingual_v2`), trims leading/trailing silence, and normalizes to `-1.5 dBFS`.
2. Saves `audio/voiceover.mp3` and `audio/manifest.json`.
3. **Prints the exact HTML lines to copy-paste into `index.html`**, so you never have to calculate `data-start` or `data-duration` by hand:
   ```text
   === COPY-PASTE THESE EXACT ATTRIBUTES INTO index.html ===
   Root / Audio / bg-stage: data-start="0" data-duration="73.3"
   <section id="scene-1" class="clip" data-start="0.0" data-duration="13.9" data-track-index="1">
   <section id="scene-2" class="clip" data-start="13.9" data-duration="25.35" data-track-index="1">
   <section id="scene-3" class="clip" data-start="39.25" data-duration="21.84" data-track-index="1">
   <section id="scene-4" class="clip" data-start="61.09" data-duration="12.21" data-track-index="1">

   === COPY-PASTE THESE EXACT CAPTION CLIPS INTO index.html ===
   <div id="cap-0" class="clip caption-clip" data-start="0.45" data-duration="9.17" ...>
   ...
   ```

---

## 4. Verbatim HTML + CSS Boilerplate (`index.html` Top Half)

Copy-paste this exact block for the top of `index.html` (only change `.corner-title`, `.corner-sub`, `data-duration`, and the scene/caption blocks):

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>Sketchbook Stick-Figure Explainer</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      @font-face {
        font-family: "Patrick Hand";
        src: url("fonts/PatrickHand-Regular.ttf") format("truetype");
        font-weight: 400;
        font-style: normal;
      }
      @font-face {
        font-family: "Caveat";
        src: url("fonts/Caveat.ttf") format("truetype");
        font-weight: 400 700;
        font-style: normal;
      }

      /* Palette: paper #f2ebdd · ink #2a2420 · pencil-red #b5381f · faded ink #6b6158 */
      * { box-sizing: border-box; margin: 0; padding: 0; }
      html, body {
        width: 100%;
        height: 100%;
        overflow: hidden;
        background: #f2ebdd;
        color: #2a2420;
        font-family: "Patrick Hand", cursive;
      }
      #root {
        position: relative;
        width: 100%;
        height: 100%;
        overflow: hidden;
        background: #f2ebdd;
      }
      .clip { position: absolute; inset: 0; width: 100%; height: 100%; }
      .grain { position: absolute; inset: 0; pointer-events: none; }

      .corner-title {
        position: absolute;
        top: 22px;
        left: 64px;
        font-family: "Caveat", cursive;
        font-weight: 700;
        font-size: 44px;
        color: #2a2420;
      }
      .corner-sub {
        position: absolute;
        top: 36px;
        left: 470px;
        font-size: 28px;
        color: #6b6158;
      }

      /* Taped notebook page (right) — 48px ruled line grid */
      .page {
        position: absolute;
        left: 1110px;
        top: 108px;
        width: 740px;
        height: 790px;
        background-color: #fbf7ee;
        background-image: repeating-linear-gradient(
          to bottom,
          transparent 0px,
          transparent 47px,
          #cdd7e2 47px,
          #cdd7e2 48px
        );
        background-position: 0 38px;
        box-shadow: 0 2px 0 #e4dccb, 0 14px 30px rgba(74, 58, 40, 0.16);
        transform: rotate(-1.2deg);
      }
      .page-margin {
        position: absolute;
        top: 0;
        bottom: 0;
        left: 70px;
        width: 2px;
        background: #e3a9a0;
      }
      .tape {
        position: absolute;
        width: 150px;
        height: 40px;
        background: rgba(222, 205, 160, 0.62);
      }
      #tape-l { left: -30px; top: -16px; transform: rotate(-24deg); }
      #tape-r { right: -30px; top: -14px; transform: rotate(21deg); }

      /* Per-scene notes sit on the exact same rotated page geometry */
      .notes {
        position: absolute;
        left: 1110px;
        top: 108px;
        width: 740px;
        height: 790px;
        padding: 34px 24px 0 96px;
        transform: rotate(-1.2deg);
      }
      .nt {
        font-family: "Caveat", cursive;
        font-weight: 700;
        font-size: 56px;
        line-height: 96px;
        color: #2a2420;
      }
      .nl {
        font-size: 34px;
        line-height: 48px;
        color: #2a2420;
        white-space: nowrap;
      }
      .nl.in { padding-left: 28px; }
      .nl.red { color: #b5381f; }
      .nl.gap { height: 48px; }
      .scribble-under {
        display: block;
        width: 420px;
        height: 18px;
        margin-top: -8px;
      }

      /* Drawing area (left) */
      .stage {
        position: absolute;
        left: 40px;
        top: 84px;
        width: 1040px;
        height: 840px;
      }
      .hand { font-family: "Patrick Hand", cursive; fill: #2a2420; }
      .script { font-family: "Caveat", cursive; font-weight: 700; fill: #2a2420; }
      .red-t { fill: #b5381f; }
      .ink {
        fill: none;
        stroke: #2a2420;
        stroke-width: 5;
        stroke-linecap: round;
        stroke-linejoin: round;
      }
      .ink.red-s { stroke: #b5381f; }
      .ink.thin { stroke-width: 3.5; }

      /* Plain caption strip */
      .caption-clip { pointer-events: none; z-index: 40; }
      .caption-pill {
        position: absolute;
        bottom: 26px;
        left: 200px;
        width: 1520px;
        padding: 10px 28px;
        background: rgba(242, 235, 221, 0.94);
        text-align: center;
      }
      .caption-text {
        font-family: "Patrick Hand", cursive;
        font-size: 36px;
        line-height: 1.25;
        color: #2a2420;
      }
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-width="1920"
      data-height="1080"
      data-start="0"
      data-duration="73.3"
    >
      <audio id="vo-main" src="audio/voiceover.mp3" data-start="0" data-duration="73.3" data-track-index="5"></audio>

      <!-- PERSISTENT PAPER, TITLE & NOTEBOOK PAGE -->
      <div id="bg-stage" class="clip" data-start="0" data-duration="73.3" data-track-index="0">
        <svg class="grain" width="1920" height="1080" viewBox="0 0 1920 1080" data-layout-ignore="true">
          <filter id="paper-grain">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="7" />
            <feColorMatrix values="0 0 0 0 0.32  0 0 0 0 0.26  0 0 0 0 0.2  0 0 0 0.07 0" />
          </filter>
          <rect width="1920" height="1080" filter="url(#paper-grain)" />
        </svg>
        <div class="corner-title">Why countries team up</div>
        <div class="corner-sub">ch. 100 · regionalism</div>
        <div class="page" data-layout-ignore="true">
          <div class="page-margin"></div>
          <div id="tape-l" class="tape"></div>
          <div id="tape-r" class="tape"></div>
        </div>
      </div>

      <!-- PASTE #scene-1 .. #scene-4 AND #cap-0 .. #cap-7 HERE -->
    </div>
```

---

## 5. How the Stick-Man Works (Exact Anatomy, Poses & JS Builder)

Never draw `<circle>` and `<line>` tags by hand for stick figures. Instead, put a `<g data-fig="...">` tag inside your scene SVG:

```html
<g data-fig="s1-fr" data-x="200" data-y="600" data-s="1.15" data-pose="pushR" data-face="smile"></g>
```

### A. Stick-Man Local Coordinate Space (`feet = (0, 0)`)

At `data-s="1.0"`, a stick-man is **194px tall**, and **`(0, 0)` is the ground directly between its feet**.
- At `data-s="1.15"`, total height is `223px`.
- At `data-s="0.85"`, total height is `165px`.
- At `data-s="0.40"`, total height is `78px`.
- Because `(0, 0)` is the feet, **`data-y` is ALWAYS the Y coordinate of the floor/ground where the stick-man stands!**
- Put a text label underneath a stick-man at `y = data-y + 52` (e.g., if `data-y="600"`, place `<text x="200" y="652">France</text>`).

```text
          ╭───╮        y = -194 (top of head)
         │ • • │       Head circle: cx="0" cy="-172" r="22"
         │  ‿  │       Eyes: (-8, -176) & (8, -176) | Mouth: y ≈ -160
          ╰─┬─╯        Neck start: (0, -150)
            │
      la ───┼─── ra    Shoulder joint: (0, -135)  <-- Arms (la, ra) start here!
            │          Torso spine: M0 -150 L0 -75
      ll ───┴─── rl    Hip joint: (0, -75)        <-- Legs (ll, rl) start here!
           ╱ ╲
         ┴     ┴       Feet / Ground origin: (0, 0)  [ll ends at (-22, 0), rl at (22, 0)]
```

### B. All 12 Built-In Poses (`data-pose="..."`)

| `data-pose` | Visual Action | Typical Scale (`data-s`) |
|---|---|---|
| `stand` | Neutral standing diplomat (arms relaxed at sides) | `0.4` to `1.15` |
| `yes` | Right arm raised high above head (`hand = (34, -196)`) | `0.75` to `1.0` |
| `cheer` | Both arms raised high in celebration | `0.4` to `1.0` |
| `cross` | Arms crossed tightly over chest in refusal/veto (add `data-face="frown"`) | `0.75` to `1.0` |
| `pushR` | Leaning right pushing a crate/pile with both hands (`x = +60`) | `0.75` to `1.15` |
| `pushL` | Leaning left pushing a crate/pile (`x = -60`) | `0.75` to `1.15` |
| `pointR` | Right arm extended pointing right (`hand = (72, -150)`) | `0.75` to `1.0` |
| `gavel` | Right arm raised holding a **red judge's gavel** (`#b5381f`) | `0.7` to `1.0` |
| `hand` | Right arm extended for a handshake (`hand = (60, -110)`) | `0.4` to `0.9` |
| `handL` | Left arm extended for a handshake (`hand = (-60, -110)`) | `0.4` to `0.9` |
| `shrug` | Both palms raised wide in confusion/question (`(-48, -145)` & `(48, -145)`) | `0.75` to `1.15` |
| `walkR` | Mid-stride walking right | `0.75` to `1.15` |

### C. How to Add a Custom Pose (If You Ever Need One)
Every pose in `POSES` is just `{ la, ra, ll, rl }`:
- `la` (left arm from `(0, -135)`): `[elbowX, elbowY, handX, handY]`
- `ra` (right arm from `(0, -135)`): `[elbowX, elbowY, handX, handY]`
- `ll` (left leg from `(0, -75)`): `[kneeX, kneeY, footX, footY]`
- `rl` (right leg from `(0, -75)`): `[kneeX, kneeY, footX, footY]`
To keep normal standing legs and only change the arms, spread `L`: `{ ...L, la: [...], ra: [...] }`.

### D. Verbatim `<script>` Engine (Paste at the Bottom of `<body>`)

```html
    <script>
      // ------------------------------------------------------------
      // 1. Stick-figure builder (deterministic; runs once before timeline)
      // Figure space: feet at (0,0), shoulder (0,-135), hip (0,-75), head (0,-172)
      // ------------------------------------------------------------
      const L = { la: [-20, -104, -30, -76], ra: [20, -104, 30, -76], ll: [-12, -38, -22, 0], rl: [12, -38, 22, 0] };
      const mirror = (p) => [-p[0], p[1], -p[2], p[3]];
      const POSES = {
        stand: L,
        yes: { ...L, ra: [26, -160, 34, -196] },
        cheer: { ...L, la: [-26, -160, -34, -196], ra: [26, -160, 34, -196] },
        cross: { ...L, la: [-22, -112, 16, -108], ra: [22, -118, -16, -114] },
        pushR: { la: [24, -116, 58, -112], ra: [28, -126, 62, -124], ll: [-16, -36, -30, 0], rl: [10, -40, 20, 0] },
        pointR: { ...L, ra: [36, -140, 72, -150] },
        gavel: { ...L, ra: [30, -158, 52, -182] },
        hand: { ...L, ra: [30, -112, 60, -110] },
        shrug: { ...L, la: [-28, -112, -48, -145], ra: [28, -112, 48, -145] },
        walkR: { la: [-18, -106, -34, -84], ra: [22, -106, 38, -88], ll: [-14, -38, -28, 0], rl: [16, -36, 28, -4] },
      };
      POSES.pushL = { la: mirror(POSES.pushR.ra), ra: mirror(POSES.pushR.la), ll: mirror(POSES.pushR.rl), rl: mirror(POSES.pushR.ll) };
      POSES.handL = { ...L, la: mirror(POSES.hand.ra) };

      const limb = (sx, sy, p, sw) =>
        `<path class="ink" style="stroke-width:${sw}px" pathLength="1" stroke-dasharray="1" d="M${sx} ${sy} L${p[0]} ${p[1]} L${p[2]} ${p[3]}"/>`;

      document.querySelectorAll("[data-fig]").forEach((g) => {
        const id = g.dataset.fig;
        const x = +g.dataset.x, y = +g.dataset.y, s = +g.dataset.s;
        const P = POSES[g.dataset.pose || "stand"];
        const frown = g.dataset.face === "frown";
        const sw = (6.5 / s).toFixed(2);
        let h = `<g transform="translate(${x},${y}) scale(${s})"><g id="${id}">`;
        h += `<circle class="ink" style="stroke-width:${sw}px" pathLength="1" stroke-dasharray="1" cx="0" cy="-172" r="22"/>`;
        h += `<path class="ink" style="stroke-width:${sw}px" pathLength="1" stroke-dasharray="1" d="M0 -150 L0 -75"/>`;
        h += limb(0, -135, P.la, sw) + limb(0, -135, P.ra, sw);
        h += limb(0, -75, P.ll, sw) + limb(0, -75, P.rl, sw);
        h += `<g class="face"><circle cx="-8" cy="-176" r="3" fill="#2a2420"/><circle cx="8" cy="-176" r="3" fill="#2a2420"/>`;
        h += frown
          ? `<path d="M-9 -158 Q0 -166 9 -158" fill="none" stroke="#2a2420" stroke-width="3" stroke-linecap="round"/>`
          : `<path d="M-9 -164 Q0 -157 9 -164" fill="none" stroke="#2a2420" stroke-width="3" stroke-linecap="round"/>`;
        if (g.dataset.pose === "gavel")
          h += `<path d="M40 -200 L68 -190 L62 -174 L34 -184 Z" fill="#b5381f"/>`;
        h += `</g></g></g>`;
        g.outerHTML = h;
      });

      // 2. Organic hand-drawn blob outlines (deterministic jitter table)
      const JIT = [0.06, -0.08, 0.04, 0.09, -0.05, 0.07, -0.03, 0.05, -0.07, 0.02];
      document.querySelectorAll("[data-blob]").forEach((p) => {
        const [cx, cy, rx, ry, k] = p.dataset.blob.split(",").map(Number);
        const n = 8, pts = [];
        for (let i = 0; i < n; i++) {
          const a = (i / n) * Math.PI * 2;
          const j = 1 + JIT[(i + k * 3) % JIT.length];
          pts.push([cx + Math.cos(a) * rx * j, cy + Math.sin(a) * ry * j]);
        }
        let d = "";
        for (let i = 0; i < n; i++) {
          const p0 = pts[i], p1 = pts[(i + 1) % n];
          const m = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2];
          d += i === 0 ? `M${((pts[n - 1][0] + p0[0]) / 2).toFixed(1)} ${((pts[n - 1][1] + p0[1]) / 2).toFixed(1)} ` : "";
          d += `Q${p0[0].toFixed(1)} ${p0[1].toFixed(1)} ${m[0].toFixed(1)} ${m[1].toFixed(1)} `;
        }
        p.setAttribute("d", d + "Z");
      });

      // 3. Five Atomic GSAP Timeline Helpers
      const tl = gsap.timeline({ paused: true });
      const D = (sel, t, d = 0.6, st = 0.05) =>
        tl.fromTo(sel, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power1.inOut", stagger: st }, t);
      const F = (sel, t, d = 0.35) => tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: d, ease: "power1.out" }, t);
      const W = (sel, t) => {
        const el = document.querySelector(sel);
        const dur = Math.max(0.5, Math.min(1.6, el.textContent.length * 0.035));
        tl.fromTo(sel, { clipPath: "inset(-20% 100% -20% 0)" }, { clipPath: "inset(-20% 0% -20% 0)", duration: dur, ease: "none" }, t);
      };
      const FIG = (id, t) => { D(`#${id} .ink`, t, 0.45, 0.06); F(`#${id} .face`, t + 0.35, 0.3); };
      const CAM = (sel, t, d) =>
        tl.fromTo(sel, { scale: 1 }, { scale: 1.025, duration: d, ease: "sine.inOut", transformOrigin: "50% 50%" }, t);

      // PASTE SCENE 1..4 TIMELINE CUES HERE

      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
```

---

## 6. Copy-Paste SVG Scene & Prop Recipes

Every `<section id="scene-X" class="clip">` wraps a `<svg class="stage" width="1040" height="840" viewBox="0 0 1040 840">` with a wobble filter (`#wob1`..`#wob4`) and a `<div class="notes">`.

### Scene Wrapper Template
```html
<section id="scene-1" class="clip" data-start="0" data-duration="13.9" data-track-index="1">
  <svg class="stage" width="1040" height="840" viewBox="0 0 1040 840">
    <defs>
      <filter id="wob1"><feTurbulence type="turbulence" baseFrequency="0.03" numOctaves="2" seed="3" /><feDisplacementMap in="SourceGraphic" scale="2.6" /></filter>
    </defs>
    <g id="s1-cam" filter="url(#wob1)">
      <!-- PUT PROPS & STICK-MEN HERE -->
    </g>
  </svg>
  <div class="notes">
    <!-- PUT .nt AND .nl NOTEBOOK LINES HERE -->
  </div>
</section>
```

### Prop 1: Ground Line + Crossed Swords + Red Cross-Out + Shared Box with Padlock
```html
<g transform="translate(0,60)">
  <path id="s1-ground" class="ink" pathLength="1" stroke-dasharray="1" d="M60 600 C 300 596, 700 606, 980 600" />
  <g id="s1-swords">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M440 250 L600 410 M455 285 L475 265 M600 250 L440 410 M585 285 L565 265" />
  </g>
  <g id="s1-swords-x">
    <path class="ink red-s" style="stroke-width:8" pathLength="1" stroke-dasharray="1" d="M425 240 C 480 300, 560 380, 615 425 M615 240 C 560 300, 480 370, 425 425" />
  </g>
  <g id="s1-box">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M402 452 L638 448 L642 600 L398 602 Z M402 452 L380 432 M638 448 L660 428" />
    <text class="hand" x="520" y="515" font-size="32" text-anchor="middle">one shared</text>
    <text class="hand" x="520" y="555" font-size="30" text-anchor="middle">High Authority</text>
  </g>
  <g id="s1-lock">
    <path class="ink red-s" pathLength="1" stroke-dasharray="1" d="M504 448 L536 448 L536 476 L504 476 Z M509 448 C 509 424, 531 424, 531 448" />
  </g>
  <g id="s1-coal">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M272 600 C 285 560, 300 548, 318 560 C 330 532, 352 536, 360 560 C 372 556, 380 580, 382 600" />
    <text class="hand" x="326" y="525" font-size="32" text-anchor="middle">coal</text>
  </g>
  <g id="s1-steel">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M664 600 L776 600 L774 578 L662 580 Z M670 578 L770 576 L768 556 L672 558 Z M678 556 L760 554 L758 534 L680 536 Z" />
    <text class="hand" x="720" y="520" font-size="32" text-anchor="middle">steel</text>
  </g>
  <g data-fig="s1-fr" data-x="200" data-y="600" data-s="1.15" data-pose="pushR"></g>
  <g data-fig="s1-de" data-x="840" data-y="600" data-s="1.15" data-pose="pushL"></g>
  <text id="s1-fr-l" class="hand" x="200" y="652" font-size="34" text-anchor="middle">France</text>
  <text id="s1-de-l" class="hand" x="840" y="652" font-size="34" text-anchor="middle">W. Germany</text>
  <g id="s1-q">
    <text class="script red-t" x="520" y="250" font-size="170" text-anchor="middle">?</text>
    <text class="hand red-t" x="520" y="330" font-size="38" text-anchor="middle">give up your own veto?</text>
  </g>
</g>
```

### Prop 2: Split-Stage Duel (Top Round-Table Veto vs. Bottom Court + Gavel)
```html
<!-- TOP HALF (y = 40..380) -->
<g id="s2-top">
  <text id="s2-h1" class="script" x="40" y="60" font-size="48">the ASEAN way</text>
  <g data-fig="s2-a1" data-x="360" data-y="320" data-s="0.85" data-pose="yes"></g>
  <g data-fig="s2-a2" data-x="490" data-y="320" data-s="0.85" data-pose="yes"></g>
  <g data-fig="s2-a3" data-x="620" data-y="320" data-s="0.85" data-pose="cross" data-face="frown"></g>
  <g id="s2-table">
    <ellipse cx="490" cy="292" rx="215" ry="36" fill="#f2ebdd" />
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M275 292 C 275 250, 705 250, 705 292 C 705 334, 275 334, 275 292 Z M300 318 L298 372 M680 318 L682 372" />
  </g>
  <g id="s2-yes1">
    <path class="ink thin" pathLength="1" stroke-dasharray="1" d="M318 92 C 318 62, 402 62, 402 92 C 402 120, 360 124, 350 122 L 336 140 L 338 118 C 326 114, 318 106, 318 92 Z" />
    <text class="hand" x="360" y="102" font-size="32" text-anchor="middle">yes</text>
  </g>
  <g id="s2-yes2">
    <path class="ink thin" pathLength="1" stroke-dasharray="1" d="M448 92 C 448 62, 532 62, 532 92 C 532 120, 490 124, 480 122 L 466 140 L 468 118 C 456 114, 448 106, 448 92 Z" />
    <text class="hand" x="490" y="102" font-size="32" text-anchor="middle">yes</text>
  </g>
  <g id="s2-no">
    <path class="ink red-s" pathLength="1" stroke-dasharray="1" d="M600 92 C 600 58, 712 58, 712 92 C 712 124, 668 128, 656 126 L 640 146 L 642 122 C 612 118, 600 108, 600 92 Z" />
    <text class="script red-t" x="656" y="106" font-size="46" text-anchor="middle">no.</text>
  </g>
  <g id="s2-stuck">
    <path class="ink red-s" style="stroke-width:7" pathLength="1" stroke-dasharray="1" d="M870 140 C 920 140, 936 186, 934 206 C 932 250, 896 272, 868 270 C 826 268, 806 232, 806 204 C 806 168, 834 140, 870 140 Z M824 160 L 916 252" />
    <text class="hand red-t" x="870" y="318" font-size="36" text-anchor="middle">everyone stuck</text>
  </g>
</g>

<!-- BOTTOM HALF (y = 440..820) -->
<g id="s2-bot">
  <text id="s2-h2" class="script" x="40" y="478" font-size="48">the EU way</text>
  <g data-fig="s2-m1" data-x="110" data-y="790" data-s="0.75" data-pose="pointR"></g>
  <g data-fig="s2-m2" data-x="200" data-y="790" data-s="0.75" data-pose="pointR"></g>
  <g data-fig="s2-m3" data-x="290" data-y="790" data-s="0.75" data-pose="pointR"></g>
  <g id="s2-vote">
    <path class="ink thin" pathLength="1" stroke-dasharray="1" d="M340 650 C 380 600, 420 604, 450 640 M436 622 L452 642 L428 646" />
    <text class="hand" x="330" y="584" font-size="30" text-anchor="middle">majority vote</text>
  </g>
  <g id="s2-bench">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M462 662 L642 658 L646 790 L458 792 Z" />
    <text class="hand" x="552" y="738" font-size="32" text-anchor="middle">EU court</text>
  </g>
  <g data-fig="s2-j" data-x="552" data-y="660" data-s="0.7" data-pose="gavel"></g>
  <g id="s2-law">
    <path class="ink thin" pathLength="1" stroke-dasharray="1" d="M658 704 C 690 680, 720 682, 748 704 M734 690 L750 706 L728 712" />
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M766 640 L862 640 L886 664 L886 782 L766 782 Z M862 640 L862 664 L886 664" />
    <text class="hand" x="826" y="724" font-size="36" text-anchor="middle">law</text>
  </g>
  <text id="s2-beats" class="hand red-t" x="830" y="826" font-size="32" text-anchor="middle">beats any one veto</text>
</g>
```

### Prop 3: 3-Step Staircase + Brick Tariff Wall + Sliding Crates
```html
<g id="s3-top">
  <text id="s3-h1" class="script" x="40" y="60" font-size="48">spillover (Haas)</text>
  <path id="s3-stairs" class="ink" pathLength="1" stroke-dasharray="1" d="M100 370 L100 310 L330 310 L330 240 L560 240 L560 170 L790 170 L790 370 Z M330 310 L330 370 M560 240 L560 370" />
  <text id="s3-st1" class="hand" x="215" y="352" font-size="30" text-anchor="middle">1951 coal + steel</text>
  <text id="s3-st2" class="hand" x="445" y="292" font-size="30" text-anchor="middle">1993 one market</text>
  <text id="s3-st3" class="hand" x="675" y="222" font-size="30" text-anchor="middle">1999 the euro</text>
  <path id="s3-arr1" class="ink thin red-s" pathLength="1" stroke-dasharray="1" d="M230 296 C 280 210, 360 200, 420 226 M402 212 L422 228 L398 236" />
  <path id="s3-arr2" class="ink thin red-s" pathLength="1" stroke-dasharray="1" d="M462 226 C 520 140, 600 132, 652 156 M634 142 L654 158 L630 166" />
  <g data-fig="s3-c" data-x="180" data-y="310" data-s="0.55" data-pose="cheer"></g>
</g>

<g id="s3-bot">
  <text id="s3-h2" class="script" x="40" y="478" font-size="48">customs union (Viner)</text>
  <g id="s3-wall">
    <path class="ink red-s" pathLength="1" stroke-dasharray="1" d="M640 520 L672 520 L672 790 L640 790 Z M640 556 L672 556 M640 592 L672 592 M640 628 L672 628 M640 664 L672 664 M640 700 L672 700 M640 736 L672 736 M656 520 L656 556 M656 592 L656 628 M656 664 L656 700 M656 736 L656 790" />
  </g>
  <text id="s3-in-l" class="hand" x="320" y="566" font-size="32" text-anchor="middle">inside: trade grows</text>
  <text id="s3-out-l" class="hand red-t" x="852" y="566" font-size="32" text-anchor="middle">outside: shut out</text>
  <g data-fig="s3-i1" data-x="160" data-y="790" data-s="0.75" data-pose="pushR"></g>
  <g data-fig="s3-i2" data-x="480" data-y="790" data-s="0.75" data-pose="pushL"></g>
  <g data-fig="s3-o" data-x="910" data-y="790" data-s="0.75" data-pose="pushL" data-face="frown"></g>
  <g id="s3-crate">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M272 716 L368 714 L370 788 L270 790 Z" />
    <text class="hand" x="320" y="762" font-size="30" text-anchor="middle">0% tax</text>
  </g>
  <g id="s3-cheap">
    <path class="ink" pathLength="1" stroke-dasharray="1" d="M734 716 L830 714 L832 788 L732 790 Z" />
    <text class="hand" x="782" y="762" font-size="30" text-anchor="middle">cheap</text>
  </g>
  <path id="s3-bump" class="ink red-s" pathLength="1" stroke-dasharray="1" d="M690 660 L716 686 M716 660 L690 686" />
</g>
```

### Prop 4: Crossed-Out Globe + 3 Organic Territory Blobs (`data-blob`)
```html
<g id="s4-globe">
  <path class="ink" pathLength="1" stroke-dasharray="1" d="M300 135 C 395 135, 465 210, 465 300 C 465 392, 392 465, 300 465 C 208 465, 135 392, 135 300 C 135 210, 205 135, 300 135 Z M300 135 C 255 190, 255 410, 300 465 M300 135 C 345 190, 345 410, 300 465 M140 300 L460 300 M165 220 C 240 240, 360 240, 435 220 M165 380 C 240 360, 360 360, 435 380" />
  <text class="hand" x="300" y="512" font-size="36" text-anchor="middle">one global club?</text>
</g>
<path id="s4-cross" class="ink red-s" style="stroke-width:9" pathLength="1" stroke-dasharray="1" d="M160 160 C 260 260, 360 360, 445 448 M445 160 C 350 255, 250 360, 158 446" />

<g id="s4-b1"><path class="ink blob" pathLength="1" stroke-dasharray="1" data-blob="650,215,150,105,1" />
  <text class="hand" x="650" y="292" font-size="34" text-anchor="middle">EU</text></g>
<g id="s4-b2"><path class="ink blob" pathLength="1" stroke-dasharray="1" data-blob="880,440,135,100,2" />
  <text class="hand" x="880" y="508" font-size="34" text-anchor="middle">ASEAN</text></g>
<g id="s4-b3"><path class="ink blob" pathLength="1" stroke-dasharray="1" data-blob="590,655,180,105,3" />
  <text class="hand" x="590" y="730" font-size="34" text-anchor="middle">AU · Mercosur</text></g>
<g data-fig="s4-f1" data-x="612" data-y="248" data-s="0.4" data-pose="cheer"></g>
<g data-fig="s4-f2" data-x="690" data-y="248" data-s="0.4" data-pose="stand"></g>
<g data-fig="s4-f3" data-x="848" data-y="464" data-s="0.4" data-pose="hand"></g>
<g data-fig="s4-f4" data-x="912" data-y="464" data-s="0.4" data-pose="handL"></g>
<g data-fig="s4-f5" data-x="530" data-y="684" data-s="0.4" data-pose="stand"></g>
<g data-fig="s4-f6" data-x="590" data-y="684" data-s="0.4" data-pose="cheer"></g>
<g data-fig="s4-f7" data-x="650" data-y="684" data-s="0.4" data-pose="stand"></g>
<text id="s4-end" class="script red-t" x="225" y="690" font-size="44" text-anchor="middle">rival blocs instead</text>
```

### Prop 5: Historical Timeline Chain (`Archetype E: TIMELINE_CHAIN` — For History / Evolution Chapters)
```html
<g id="sK-timeline" transform="translate(0,40)">
  <text id="sK-h1" class="script" x="40" y="60" font-size="48">how the crisis unfolded</text>
  <!-- Horizontal timeline path with 3 milestone ticks -->
  <path id="sK-tline" class="ink" pathLength="1" stroke-dasharray="1" d="M80 480 L960 480 M200 456 L200 504 M520 456 L520 504 M840 456 L840 504" />
  <!-- Milestone 1 -->
  <g id="sK-m1">
    <text class="script red-t" x="200" y="556" font-size="44" text-anchor="middle">1648</text>
    <text class="hand" x="200" y="602" font-size="30" text-anchor="middle">Westphalia</text>
  </g>
  <!-- Milestone 2 -->
  <g id="sK-m2">
    <text class="script red-t" x="520" y="556" font-size="44" text-anchor="middle">1919</text>
    <text class="hand" x="520" y="602" font-size="30" text-anchor="middle">League of Nations</text>
  </g>
  <!-- Milestone 3 -->
  <g id="sK-m3">
    <text class="script red-t" x="840" y="556" font-size="44" text-anchor="middle">1945</text>
    <text class="hand" x="840" y="602" font-size="30" text-anchor="middle">UN Charter</text>
  </g>
  <!-- Stick-man walking across the timeline from x=200 -> 520 -> 840 -->
  <g data-fig="sK-walker" data-x="200" data-y="456" data-s="0.9" data-pose="walkR"></g>
</g>
```
- **GSAP for Timeline Walk**:
  ```javascript
  F("#sK-h1", L_A);
  D("#sK-tline", L_A + 0.3, 1.0);
  F("#sK-m1", L_A + 0.8);
  FIG("sK-walker", L_A + 1.0);
  // Walk to milestone 2
  tl.to("#sK-walker", { x: 320, duration: 1.6, ease: "power1.inOut" }, L_A + 3.0);
  F("#sK-m2", L_A + 4.2);
  // Walk to milestone 3 on Line B
  tl.to("#sK-walker", { x: 640, duration: 1.6, ease: "power1.inOut" }, L_B + 0.5);
  F("#sK-m3", L_B + 1.8);
  ```

---

## 7. Universal Per-Scene GSAP Timing Formula (Works for 4 Scenes OR 16 Scenes)

Never hardcode or guess timestamps! Open `audio/manifest.json` after running Step 3.
For **any scene `k`** (`k = 1..N`, e.g., `S1`..`S14`):
- Let `[Sk_start, Sk_end]` be `sceneBoundaries["S" + k]`.
- Let `L_A, L_B, (and optional L_C)` be the `startSec` of the 2 or 3 narration lines belonging to scene `S{k}`.

Apply this exact **Universal Scene Timing Template** to every scene `k = 1..N`:

### Case 1: Full-Stage Scene (1 main visual diagram across the whole `1040×840` left stage)
- **Camera breathing**: `CAM("#s" + k + "-cam", Sk_start, Sk_end - Sk_start - 0.05);`
- **During Line A (`t = L_A`)**:
  - `L_A + 0.0`: Draw ground/frame (`D("#sK-ground", L_A, 0.8)`) and main stick-men (`FIG("sK-f1", L_A + 0.2)`, `FIG("sK-f2", L_A + 0.4)`).
  - `L_A + 1.2`: Draw primary props (`D("#sK-prop .ink", L_A + 1.2, 0.7)`, `F("#sK-prop text", L_A + 1.6)`).
  - `L_A + 3.5`: Animate stick-man action (pushing crate, walking, or crossing out myth).
  - Write first 3 notebook lines: `W("#sK-n0", L_A); W("#sK-n1", L_A + 1.2); W("#sK-n2", L_A + 3.0);`
- **During Final Line of the Scene (`t = L_B`)**:
  - `L_B + 0.0`: Reveal the punchline visual (red lock, red `?`, or 3 regional blobs).
  - Write remaining notebook lines (`W("#sK-n3", L_B); W("#sK-n4", L_B + 1.2);`) — **always start the last `W(...)` at least `3.0 seconds` before `Sk_end`** so the viewer has ≥2s to read it before the scene cuts!

### Case 2: Split-Stage Comparison Scene (Top Half `#sK-top` vs. Bottom Half `#sK-bot`)
- **Camera breathing**: `CAM("#s" + k + "-cam", Sk_start, Sk_end - Sk_start - 0.05);`
- **During Line A (`t = L_A`, Top Half `#sK-top`)**:
  - `F("#sK-h1", L_A);`
  - `FIG("sK-a1", L_A + 0.3); FIG("sK-a2", L_A + 0.5);`
  - Draw top props & speech bubbles between `L_A + 1.0` and `L_A + 4.5`.
  - Write top notebook section: `W("#sK-n0", L_A); W("#sK-n1", L_A + 1.0); W("#sK-n2", L_A + 2.4); W("#sK-n3", L_A + 4.0);`
- **During Line B (`t = L_B`, Bottom Half `#sK-bot`)**:
  - **Dim top half first**: `tl.to("#sK-top", { opacity: 0.45, duration: 0.5 }, L_B - 0.2);`
  - `F("#sK-h2", L_B);`
  - `FIG("sK-m1", L_B + 0.3);` + draw bottom props/court/wall between `L_B + 1.0` and `L_B + 4.5`.
  - Write bottom notebook section: `W("#sK-n4", L_B + 0.1); W("#sK-n5", L_B + 1.6); W("#sK-n6", L_B + 3.2);` (ensuring `L_B + 3.2` is at least `3.0s` before `Sk_end`).

---

## 8. Troubleshooting `npx hyperframes check` Errors

If `npx hyperframes check` reports an issue, use this exact lookup table:

| Error / Warning Code | Cause | Exact Fix |
|---|---|---|
| `font_family_without_font_face` | Missing local `.ttf` font or `@font-face` rule | Ensure `fonts/PatrickHand-Regular.ttf` and `fonts/Caveat.ttf` exist in the project folder and both `@font-face` blocks from Section 4 are in `<style>`. |
| `gsap_css_transform_conflict` | You animated `.page`, `.notes`, or an element that has a CSS `transform:` rule | Never pass `.page` or `.notes` to GSAP. Only animate `#s1-cam`, `#s1-fr` (the inner stick-man `<g>`), or `.nl` clip-paths via `W(...)`. |
| `gsap_animates_clip_element` | You passed `#scene-1` or `#cap-0` (`.clip`) into GSAP | Never animate `.clip` elements with GSAP. HyperFrames controls `.clip` visibility automatically via `data-start` and `data-duration`. |
| `text_overflow` on `.nl` or `.nt` | A notebook line is too long (>45 chars) or there are too many `.nl` lines (>10) | Keep `.nl` lines at `32 to 42 characters` (`font-size: 34px`) and `.nl.in` at `30 to 38 characters`, with 1 `.nt` + 7–9 `.nl` lines per scene. |
| Notebook lines in `.notes` do not animate on screen | Duplicate DOM IDs (`#sX-n1..n6`) used on both SVG `<g>` stage elements and `.notes` `<div>` elements | Reserve `#sX-n0..n9` strictly for `.notes` `<div>` elements; prefix stage SVG groups with `#sX-c1..c6` instead. |
| Stick-man climber overlaps staircase step labels | Step labels placed above the top ledge (`y < top_ledge`) where the stick-man stands | Always place staircase step labels **inside** the step box (`y = top_ledge + 55` and `top_ledge + 95`). |
| Element doesn't draw on (`D(...)` shows full stroke from frame 0) | `<path class="ink">` is missing `pathLength="1" stroke-dasharray="1"` | Add `pathLength="1" stroke-dasharray="1"` to the `<path>` tag in HTML. |
| Stick-man moves too little or too far when animated with `tl.to("#id", { x, y })` | `#id` is inside `<g transform="translate(x,y) scale(s)">`, so GSAP `x`/`y` is multiplied by `s` | Divide your desired stage pixel distance by `data-s`: `local_x = stage_dx / s`, `local_y = stage_dy / s` (e.g., to move `+270px` right and `-70px` up when `data-s="0.56"`, use `x: 482, y: -125`). Also combine multi-step hops into **one single** `tl.to("#id", { keyframes: [...] })` call using `delay` on later keyframes instead of two separate `.to()` calls. |
| Stick-man torso/legs look disconnected when `data-s > 1.0` | Using `vector-effect="non-scaling-stroke"` together with `pathLength="1" stroke-dasharray="1"` causes Chromium to clip the dasharray by `1/s` when `s > 1.0` | Never use `vector-effect="non-scaling-stroke"` on `pathLength="1"` stick-man paths; instead compute `const sw = (6.5 / s).toFixed(2)` and apply `style="stroke-width:${sw}px"` (already built into the Section 5 builder). |

---

## 9. How to Build 9:16 Vertical YouTube Shorts (`1080×1920` — Full-Animation, Low-Text + Safe-Zone Caption)

**CRITICAL DIFFERENCE BETWEEN 16:9 REGULAR YOUTUBE AND 9:16 SHORTS:**
- **16:9 Regular YouTube (`5–7 min`)**: Uses a split stage (left stick-man animation `.stage` + right taped lined notebook page `.page`/`.notes` + bottom caption pill).
- **9:16 YouTube Shorts (`40–50 sec`)**: Viewers scroll fast and want **100% full-screen stick-man animation with minimal text**. Therefore, **DO NOT include the lined notebook page (`.page` / `.notes`) in Shorts!** Let the stick-man cartoon occupy the entire vertical canvas above the bottom caption pill.

A complete, tested **9:16 Full-Animation Shorts starter template** is bundled at `template/index-short-9x16.html`.
When the user asks for a **YouTube Short (`9:16` vertical)** in the Sketchbook Stick-Man style:
1. Copy `template/index-short-9x16.html` as your project's `index.html`.
2. **Full-Animation Vertical Safe-Zone Geometry (`1080×1920`)**:
   - **Root**: `data-width="1080" data-height="1920"` (`data-duration` around `40–50` seconds, `3–4` fast scenes of `10–12s` each).
   - **Full-Screen Stick-Man Drawing Stage (`.stage-full`)**: `left: 20px; top: 70px; width: 1040px; height: 1370px; viewBox="0 0 1040 1370"` — fills the entire vertical screen from `y = 70px` down to `y = 1440px`!
   - **Large Expressive Stick-Men**: Because the stage is `1040×1370`, use large stick-man scales: `data-s="1.25"` to `data-s="1.75"` so characters fill the phone screen.
   - **Minimal Text Rule for Shorts**:
     - Top of each scene: **1 short Caveat title** (`x="520" y="114" font-size="80-84"`, 2–4 words max, e.g., `Paris, 1951`, `1. Keep Your Veto`) + optional 2-word subtitle (`y="172" font-size="42"`).
     - Inside the drawing: **1–3 word labels only** (`yes`, `NO!`, `shared box`, `0% tax`, `LAW beats veto!`). Never put bullet lists or notebook paragraphs on screen in a Short!
   - **Bottom Safe-Zone Caption Strip (`.caption-pill`)**: `top: 1465px; left: 68px; width: 836px` (`font-size: 35px`).
     - **Why `left: 68px; width: 836px` (`right edge = 904px`) and `top: 1465px`?** On YouTube Shorts mobile, the Like/Dislike/Comment/Share buttons sit along `x = 920..1080` and the channel title sits at `y = 1630..1920`. Locking `.caption-pill` at `left: 68px; width: 836px; top: 1465px` guarantees **zero overlap with YouTube Shorts UI overlays**!


