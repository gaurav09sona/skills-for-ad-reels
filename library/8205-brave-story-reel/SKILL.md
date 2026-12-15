---
name: brave-story-reel
description: Make a gallantry / bravery reel for Cinematic Reels Studio — a real soldier's (or civilian's) act of courage told as a fast, hooky, story-driven 9:16 documentary with realistic 3D human bodies (mocap-animated, lit, uniformed), stat stamps on impact beats and a real-photo honour payoff. Use when the owner asks for "brave videos", "gallantry stories", "how he won the award", "1 vs 40" style stories, or a new episode in this format.
---

# Brave-story reel

Owner brief (2026-12-09): *"brave videos like these… these kinda stories, this kind of storytelling and that kind of
animation, but the bodies should be real and feel kinda real."* Reference studied: a 157 s vertical story of a Gorkha
soldier fighting ~40 train robbers (XAnimating). **We learn its structure and pacing, never its look**: no bean
characters, no copied sets, no word-by-word captions (hard rule 4 — no subtitles).

Everything in CLAUDE.md still applies: one picture master → hi/te mux with `-c:v copy`, Cartesia voice lock,
claim IDs for every narration line, approval gates, no Blender, local render, disk is tight.

---

## 0. Agent quickstart (any agent can run this end to end)
Template episode to copy: `episodes/somnath-badgam/` (research → scripts → worlds → shots → composition).
1. **Pick + research.** Propose 3–5 stories scored per §2; owner picks. A `scout`/`researcher` writes
   `episodes/<id>/research.md`: claim ledger (ID | claim | source URL | confidence), citation text, conflicts,
   licensed photo (URL + licence + credit line), period visual refs. Download the photo to `assets/licensed/<id>/`.
2. **Records.** `episode.json` (`master_composition: "<prefix>-master"`), `approvals.json` (STORY_SELECTED, conditions,
   not_granted), `scripts/hi.json` (+ `te.json` optional): beats B1–B10 per §3, each `{beat_id, text, claim_ids}`,
   name only in the reveal beat, `spoken_text_sha256`. `timeline.json`: design beat lengths (frames @30).
3. **Worlds** (`scenes/world.ts`): build sets from `stage.ts` primitives + kit helpers (sky dome, terrain,
   instanced trees, houses, walls, vehicles as primitives). One `THREE.Scene` per location, built once and cached.
4. **Cast**: `Look` objects per role (`actor.ts`): uniform colours (contrast skin!), headgear, prop, injuries
   (`cast` + sling), height/skin variety. Hero must be recognisable in every shot.
5. **Shots** (`scenes/shots.ts`): one `drawBn(ctx, F, env, dur)` per beat. Pattern:
   `const f = F * BASE_DUR.bn / dur` (cuts/cameras/labels scale with narration), `const t = F / fps` (motion in real
   time); 2–3 camera setups per beat via `camKeys`; close-ups with `frontOf`; poses via `actor.pose([{clip,t,w}])`;
   overlays: `muzzleFlash`, `dustBurst`, `explosion`, `driftSmoke`, `grade`, then `chip`/`stamp` labels.
6. **Composition** (`composition.tsx`): setup loads fonts + `loadHumanKit` + photo; `Sequence` of beats +
   transitions; register in `src/remotion/Root.tsx`.
7. **Look-dev loop**: `pnpm studio still <prefix>-master f1,f2,… --scale 0.5` → contact sheet → fix → repeat.
8. **Voice** (Hindi default): preview `python -I tools/edge_tts_beats.py episodes/<id>/scripts/hi.json episodes/<id>/audio/edge/hi hi-IN-MadhurNeural +10%`;
   production (after owner approves paid TTS) `pnpm studio voice synth --episode <id>` (Cartesia, locked voice, 1 call).
9. **Fit + render + mix**: `pnpm studio retime --episode <id> --audio edge|cartesia` →
   `pnpm studio render --episode <id> --rev rN --concurrency 2` → `pnpm studio mix --episode <id> --rev rN --audio edge|cartesia`
   → `output/<id>/rN/reel_hi.mp4` (video stream bit-identical to the master; report in `reel_hi.json`).
10. **QC** (§7) on a contact sheet every 2 s, then owner review. Never publish without approval.

## 1. What makes the reference work (keep these)

| Device | In the reference | Our rule |
|---|---|---|
| **Cold hook (0–3 s)** | Opens *mid-fight* with the claim: "fought 40 bandits to save a girl" | Line 1 = the most unbelievable TRUE fact + odds. Picture = the peak moment, frozen or slowed. Never open on a map, logo or birth date. |
| **Ordinary-man setup** | Soldier asleep on a train, going home on leave | 2–3 shots: who he was *just before*. Humanise; no CV. |
| **Inciting break** | Bandits storm the coach (exterior train → interior) | One wide establishing shot, then a hard cut inside. |
| **Stakes made personal** | Girl grabbed; passengers robbed | A specific person at risk, shown — not "many people". |
| **The choice** | He could stay hidden. He stood up. | Give the decision its own beat with a held close-up. This is the emotional centre. |
| **Myth / identity cutaway** | 1-shot devotional/war-cry image (Gorkha "Jai Mahakali") | Optional 1 beat: regiment motto, insignia, war cry as *typography* — not religious imagery unless sourced and respectful. |
| **Escalation with counters** | "3 KILLED", "8 WOUNDED", wounds visible on hero | `stamp()` on the exact narrated number. Hero gets hurt too (`setBlood`), stakes rise. |
| **Collapse of the enemy** | Bandits flee into the dark; police arrive | One exterior beat of release (night, wide, quiet). |
| **Payoff: real honour** | Real photo of the award ceremony | Licensed real photo / gazette line / medal, framed as a print. This is our "it really happened" proof. |
| **Rhythm** | ~2–3 s per shot, camera always moving, punch-ins on impacts | Avg shot 2–3.5 s; never a static frame > 4 s; every impact = cut + shake + flash. |

Length: **60–90 s** for Instagram (reference is 157 s; ours is denser). ~170–230 words per language.

## 2. Story selection (before any research spend)

**Full guide: [STORIES.md](STORIES.md)** covers the six ingredients, scoring, series, a starter pool of pitches, and the reject rules.
Hooks and structure: [STORYTELLING.md](STORYTELLING.md) (hook library, 10-beat shape, retention, Hindi craft, cover and caption).

Score candidates (keep `episodes/_discovery/research_gallantry_*.md` up to date):
- **Odds** a stranger understands in 5 words ("1 vs 40", "alone at 18,000 ft", "kept firing after 3 wounds").
- **A choice** — a moment he could have not acted.
- **A person saved** or a concrete outcome.
- **An award with citation** (PVC/MVC/AC/KC/SC/SM, Gazette or PIB) — the citation is the source spine.
- **A real image** we can license (GODL-India, PIB, India Post stamp, Wikimedia with clear licence).
- Prefer stories with verifiable numbers over legends. Reject if key claims exist only in viral posts.

Story selection is an **approval gate**: propose 3–5 with scores, wait for the owner's pick.

## 3. Script (hi + te, same beats, same timing)

Beat sheet (frames at 30 fps, ~75 s target — retime to Cartesia timestamps later):

| # | Beat | Dur | Picture | Narration job |
|---|---|---|---|---|
| B1 | HOOK | 3–5 s | peak moment, slow-mo, `stamp("1 vs 40")` | the impossible true claim |
| B2 | WHO | 6–8 s | hero ordinary moment (sleeping, eating, walking) | name withheld or given; where/when |
| B3 | BREAK | 6–8 s | wide exterior → interior chaos | what happened, plain verbs |
| B4 | STAKES | 6–8 s | the person at risk, close | who was in danger |
| B5 | CHOICE | 5–7 s | held CU on hero, ambient drops | the decision (no invented thoughts) |
| B6 | FIGHT 1 | 8–10 s | strike / hit / fall, stamp #1 | first act, first number |
| B7 | FIGHT 2 | 8–10 s | escalation, hero wounded, stamp #2 | cost to him |
| B8 | RELEASE | 5–7 s | enemy flees; quiet wide | outcome |
| B9 | HONOUR | 8–10 s | real photo print + award title + date | award, citation line |
| B10 | CLOSE | 4–6 s | hero wide, slow push-out; "Reconstruction · sources in description" | one-line legacy |

**Write hooks, not a list of facts — follow [STORYTELLING.md](STORYTELLING.md).** Writing rules: short sentences, active verbs, present tense in action beats; numbers spoken as numbers; **no
invented dialogue, thoughts or emotions**; violence described factually, never gloated. Every sentence → claim ID.
Hindi/Telugu written natively (not translated word-for-word); same beat boundaries so one picture fits both.

## 4. Picture: realistic bodies (the 3D engine)

Pipeline (verified 2026-12-09, `output/_lab/lab2`): Three.js r180 inside Remotion → WebGL canvas blitted into the
2D master canvas (`blit3D`) → existing sequence/dissolve/label/grain pipeline. Render runs with
`chromiumOptions.gl = "angle"` (already set in `src/render/remotion.ts`). ~2–3 fps at 1080×1920 on this Intel GPU
→ a 75 s reel ≈ 15 min.

### Code
- [src/engine/three/kit.ts](../../../src/engine/three/kit.ts) — `loadHumanKit(assetBase)`: CC0 Quaternius body + hair + 43 mocap clips.
- [src/engine/three/actor.ts](../../../src/engine/three/actor.ts) — `createActor(kit, look)` → `pose(layers, tweak?)`, `setBlood(0..1)`, `boneWorld()`, `prop`.
- [src/engine/three/stage.ts](../../../src/engine/three/stage.ts) — renderer, `roomEnv` IBL, `shadowLight`, `pointLight`, `cam916(lensMm)`, `setLens`, `handheld`, `box`, `stdMat`.
- [src/engine/ui.ts](../../../src/engine/ui.ts) — `chip`, `pill`, `callout`, **`stamp`** (impact numbers). Unboxed (owner rule).
- Proof shot to copy from: [episodes/_lab/coach.ts](../../../episodes/_lab/coach.ts).

**Must-read companions:** [WORLD.md](WORLD.md) (terrain, sky, natural trees, grass, rocks, buildings, vehicles, animals, light),
[CHARACTERS.md](CHARACTERS.md) (the 36-person cast library, women, unique faces, clothing cuts — and how to build/extend people),
[STORIES.md](STORIES.md) (what stories to make, scoring, series, reject rules),
[MAPS.md](MAPS.md) (2D map views: locator, route, terrain close-up, no borders, adding places/regions),
[POSING.md](POSING.md) (facing math, rifle holds, sitting/kneeling, staging, wardrobe, pose QC)
and [STORYTELLING.md](STORYTELLING.md) (hooks, open loops, rhythm, per-beat delivery).

### Actor looks (`Look`) — pick people with `castLook("INF-3")` / `dress(role, id)` (CHARACTERS.md)
`shirt/trousers/boots` colours, `sleeves: full|rolled`, `skinTint`, `hair: [Hair_Buzzed|Hair_Beard|Eyebrows_Regular|Hair_SimpleParted]`,
`headgear: beret|cap|helmet|brodie|flyhelmet|headwrap|turban`, `prop: kukri|knife|rifle|bren`, `cast: left|right` (+ sling), `scale` (height variety 0.95–1.05).
Clothing is per-vertex zones (by bone) with anatomy smoothed out + loose-fit inflation + fabric folds — reads as cloth,
not paint. Period accuracy for uniforms (colour, beret vs helmet, insignia) must come from the researcher's
reference notes, not guesses.

Cast rules: hero distinct by silhouette (headgear + colour) in every shot; antagonists vary skin tint, scale, headwrap
colours; civilians use `sleeves: rolled`, muted colours. Never use a real person's likeness for a 3D actor — the real
face appears only in the licensed photo at B9.

### Motion (Universal Animation Library, sample with explicit times — deterministic)
Idle: `Idle_Loop`, `Idle_Talking_Loop`, `Sitting_Idle_Loop`, `Crouch_Idle_Loop` · Move: `Walk_Loop`, `Walk_Formal_Loop`,
`Jog_Fwd_Loop`, `Sprint_Loop`, `Crouch_Fwd_Loop`, `Roll` · Combat: `Sword_Idle`, `Sword_Attack`, `Punch_Jab`,
`Punch_Cross`, `Pistol_*` (**pistols only — rifles use `pose(layers, tweak, {mode:"aim"|"low"|"port"|"slung"})`, see POSING.md**) · Reactions: `Hit_Chest`, `Hit_Head`, `Death01` · Life: `Sitting_Enter/Exit`,
`PickUp_Table`, `Interact`, `Push_Loop`, `Fixing_Kneeling`.
- Blend with weights over 4–8 frames (`pose([{clip,t,w},…])`), never pop between clips.
- Root motion is OFF: move `actor.root.position` yourself at the clip's stride speed (walk ≈ 1.3 m/s, sprint ≈ 5 m/s) — check feet don't slide.
- Hits land on the attacker's contact frame (Sword_Attack contact ≈ 0.45 s in). Reaction starts 0–2 frames after.
- Slow-motion = scale clip time (`t * 0.35`) around the impact, not frame duplication.
- `tweak(bones)` for head-turns/looks after sampling (rotate `Head`/`neck_01` a few degrees toward the target).

### Camera grammar (9:16)
| Shot | Lens | Use |
|---|---|---|
| Establishing wide | 18–24 mm | B3 exterior, B8 release |
| Low 3/4 two-shot | 26–34 mm, cam y ≈ 0.9–1.0 m | fights — both faces in profile, hero dominant |
| Close-up | 50–70 mm, eye level | B5 choice, B9 reaction |
| Over-shoulder | 35 mm | stakes, confrontation |
| Insert | 85 mm | blade, hand, medal |
Always moving: push-in, slow orbit or `handheld()`; amplify handheld for ~5 frames after an impact; 2–4 frame
warm flash on contact. Keep the hero's face visible at least once per beat. Keep faces/labels inside the safe zone
(`SAFE` in types.ts; QA with `-safe` comp).

### Light & look
Night interiors: cool moon key through windows + warm practical rim behind antagonists + dim hemisphere fill;
`environmentIntensity` 0.15–0.25; exposure 0.9–1.0; fog for depth; `vignette` + `grain` in 2D. Day exteriors:
warm low sun key, sky-blue fill. Avoid flat white walls (they blow out); use mid-value materials.

### Violence policy
Impact, wounds and falls are shown; gore is not. Blood = `setBlood` cloth staining only, no spray, no close-up wounds,
no dismemberment, kills implied by a fall + cut-away. Labels say "DOWN" / "WOUNDED", not gloating words.

## 4b. The reveal (every episode ends this way — individuals AND groups)
The format is reusable for any brave person or unit; only the research, cast looks, sets and reveal change.
- **Individual:** real licensed photo (portrait print, gold keyline) → NAME (Fraunces, large) → rank · unit →
  award + year (`chip`) → one-line "why" (citation phrase, ≤ 8 words). Name is withheld until this beat unless the
  hook needs it.
- **Group / unit / crew:** licensed group photo (or 2–4 individual portraits in a row) → GROUP NAME
  (e.g. regiment, crew, team) → the named members (max 4 per line, smaller) → award/recognition.
- Photo licence + credit are mandatory (GODL-India, PIB, India Post stamps, PD, CC). No licensed image → typographic
  reveal (name card + medal glyph), never a 3D "likeness".
- Hold the reveal ≥ 4 s; slow push on the print; ambient light swells; no stamp on this beat.

## 5. Labels on screen (no subtitles)
Allowed: place/date chips (`chip`), stamps for numbers (`stamp`), the award title on the honour beat, the final
source line. **Owner (2026-12-09): no "ILLUSTRATED RECONSTRUCTION" label mid-video** — the reconstruction disclosure
(CLAUDE.md rule 8) lives only on the closing card ("Reconstruction · sources in description") and in the post caption. Not allowed: any narration text, word-by-word captions. Max one stamp per ~15 s.

## 6. Production steps
1. Candidates → owner picks (gate). 2. `researcher` builds claim ledger + uniform/weapon/vehicle period refs + licensed photo.
3. Opus writes hi/te scripts on the beat sheet; claim-map check. 4. Owner approves paid TTS (gate) → 2 Cartesia calls.
5. Build `episodes/<id>/scenes/*.ts` (one 3D world per location, shots as `ShotDraw`), `timeline.json` from word timestamps.
6. `pnpm studio still <comp> f1,f2 --scale 0.5` for look-dev; `visual-qa` on contact sheets; Opus verdict.
7. `pnpm studio render --episode <id>` → silent master; mux hi/te; paired QC. 8. Owner video approval (gate).

## 7. QC checklist (block release on any ✗)
- Hook frame is the peak moment and readable at thumbnail size.
- No shot static > 4 s; average shot ≤ 3.5 s.
- Hero identifiable in every beat; faces visible; no camera inside geometry; no actor clipping through set.
- Feet planted (no sliding); hits connect; blends invisible.
- Uniform reads as cloth; headgear seated on head; props in hand.
- Stamps match narration numbers exactly and their claim IDs.
- Real photo licensed + credited; "Reconstruction" disclosure present; no subtitles.
- hi/te video-stream hashes identical.
- Picture quality: 3D is supersampled 1.5× (`setSupersample` in stage.ts) then downsampled; Remotion frames JPEG q97,
  x264 `slow` CRF 16, yuv420p bt709. Check a full-res still at the closest lens: no jaggies on rifles/hair, no banding in sky.

## 7b. Lessons from production (somnath-badgam r0, 2026-12-09) — apply by default
- **Close-ups: always `frontOf(actor, bone, fwd, side, up, lookUp)`** (fx3d.ts). Hand-placed cameras landed inside
  bodies or framed backsides/crotch repeatedly. Kneeling poses look down: put the camera *low* (up ≈ −0.5) to see under
  helmet brims.
- **Uniform colour must contrast with skin.** Light khaki read as naked bodies on screen; use olive/jungle-green-ish
  mid-dark tones (e.g. shirt `#646443`, trousers `#585638`) and let the period reference decide within that range.
- Box-geometry webbing reads as planks — leave it off unless modelled properly.
- Wide/sky shots: `cam916` far plane is 2500 and the sky dome is 1800 radius; keep fog far ≥ 1000 or mountains vanish.
- Keep the tree generator's clear-zone covering the play area AND the camera's long-lens corridor to the enemy.
- 3D episode workflow: build worlds → 12–20 half-scale stills (`pnpm studio still <comp> f1,f2 --scale 0.5`, ~8 s each)
  → fix → full render (~16 min for 79 s). Episode template: `episodes/somnath-badgam/`.
- Reusable effects in fx3d.ts: `camKeys`, `muzzleFlash`, `distantFire`, `dustBurst`, `explosion` (flash+dust+whiteout),
  `driftSmoke`, `grade`, `nudge`, `toScreen`, `frontOf`.

## 8. Known limits / next upgrades
- Injuries must read instantly: a cast = full elbow-to-knuckle plaster, sleeve rolled above it, arm in a sling
  (`Look.cast`, sling on by default via `slingPose`). A small white blob at the wrist read as "what happened to his hand?".
- Bodies come from one muscular base mesh ("Superhero" proportions); clothing is procedural and fairly fitted.
  Upgrade path: CC0 Quaternius *Modular Character Outfits – Fantasy* (≈280 MB, same rig) for civilian/bandit clothing;
  modelled uniform tunics as separate skinned meshes for soldiers.
- No facial animation (faces neutral). Use camera, body and light for emotion; avoid long static face holds.
- Sets are built from primitives — invest in silhouette, lighting and fog over detail. Quaternius CC0 environment
  kits (e.g. modular train, city) are candidates; verify licence and disk before downloading.
- Assets: `assets/licensed/quaternius/` (CC0, see `manifest.json`). Re-download source: quaternius.itch.io.
