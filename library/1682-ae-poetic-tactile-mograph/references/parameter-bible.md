# Poetic Tactile Motion Graphics — Exhaustive Parameter Bible (260+ Verified Parameters)

Every numerical range, hex code, AE `matchName`, blend mode, and expression below is battle-tested in **Adobe After Effects 2024 (`16bpc`)** and **AE 2023 (`23.x`)** on the `'orb’s journey'` (`seven` / `Play Study`) benchmark.

---

## Department 1 — Master Format, Musical Grid & Cadence Split

| Parameter | Standard Value | Notes / Variations |
|---|---|---|
| `comp.width × height` | `1920 × 1080` | Full HD 16:9 container |
| `comp.frameRate` | `24 fps` | Cinema base rate for poetic indie mograph |
| `project.bitsPerChannel` | `16 bpc` | Prevents banding in pastel gradients, sky mist, and chiaroscuro shadows |
| `letterbox.top_px` | `108 px` (`#000000`) | Active cinema aspect ratio `1920 × 865` (`~2.22:1` Cinemascope) |
| `letterbox.bottom_px` | `107 px` (`#000000`) | Active vertical safe zone: `y = 108..973` |
| `horizon.global_y` | `586–588 px` | Consistent architectural horizon locks match-cuts across rooms, highways, archways, and space |
| `act.bar_length` | `90 frames` (`3.750 s`) | 120–128 BPM musical bar cadence; extend opening/closing acts (`174f` / `162f`) for breathing room |
| `loop.hero_phrase` | `36 frames` (`1.500 s`) | Continuous musical motion loop across hard cuts (`0.00–0.625s` big arc, `0.625–0.875s` hop 1, `0.875–1.125s` hop 2, `1.125–1.460s` whip-slide back) |
| `cadence.hand_drawn_acts` | `12 fps` (`on-2s`, `~50%` dup pairs) | Apply `ADBE Posterize Time = 12` adjustment layer inside paper/desk/watercolor precomps |
| `cadence.optical_acts` | `24 fps` (`0%` dup pairs) | Full 24fps for parallax clouds, floor rays, frosted-glass passes, space eclipse, and moon light sweep |
| `comp.shutterAngle` | `150°` (Master), `180°` (Fast Pass Act) | `shutterPhase = -shutterAngle / 2` (`-75°` / `-90°`) |

---

## Department 2 — Graph Editor & Motion Physics Curves

### 2.1 Gravity Parabolic Bounce (`Separate Dimensions X & Y` — `setGravityY`)
| Key Type | Speed | Influence (In / Out) | Continuous | Visual Feel |
|---|---|---|---|---|
| **Floor Contact (`floor`)** | `±1.45 × avgSlope` | `18% / 18%` | `false` (Sharp V-cusp!) | Crisp elastic snap off ground — zero mushy floating into floor |
| **Arc Apex (`apex`)** | `0 px/s` | `76% / 76%` | `true` | Weightless parabolic hang-time at top of jump |
| **Rest / Settle (`rest`)** | `0 px/s` | `72% / 62%` | `true` | Smooth organic settle without mechanical stop |

### 2.2 Master `1.500s` (36-Frame) Continuous Match-Cut Loop
| Phase (Relative `t`) | X Travel (`span = 200px`) | Y Height (`jH = 86px`) | Scale (`[sx, sy] %`) | Tilt (`Rotate Z`) |
|---|---|---|---|---|
| `0.000 s` (Launch squash) | `xL` (`858`) | `yF` (`569`, `floor`) | `[132, 70]` | `0°` |
| `0.125 s` (Ascending stretch) | `~xL + 22%` | rising fast | `[78, 134]` | `+18°` |
| `0.312 s` (Apex float) | `~xL + 44%` | `yF - jH` (`482`, `apex`) | `[100, 100]` | `0°` |
| `0.500 s` (Descending stretch) | `~xL + 64%` | falling fast | `[78, 134]` | `-18°` |
| `0.625 s` (Impact #1) | `xL + 75%` | `yF` (`floor`) | `[126, 76]` | `0°` |
| `0.750 s` (Decay hop 1 apex) | `~xL + 86%` | `yF - 0.24*jH` (`apex`) | `[100, 100]` | `0°` |
| `0.875 s` (Impact #2) | `xL + 95%` | `yF` (`floor`) | `[112, 90]` | `0°` |
| `1.000 s` (Decay hop 2 apex) | `~xL + 98%` | `yF - 0.09*jH` (`apex`) | `[100, 100]` | `0°` |
| `1.125 s` (Whip-slide start) | `xL + 100%` (`1058`) | `yF` (`rest`) | `[100, 100]` | `0°` |
| `1.290 s` (Mid whip-slide) | gliding fast left | `yF` | `[118, 86]` | `0°` |
| `1.460 s` (Reset lock) | `xL` (`858`) | `yF` (`rest`) | `[100, 100]` | `0°` |

### 2.3 Asymmetric 3-Key Hero Arc (`applyAsymmetricHeroArc` — Foreground/Portal Sweeps)
- **Strict 3-key rule** (no intermediate Auto-Bezier kinks that flatten speed!):
  - `tApex = tStart + d * 0.50`, `d = 1.48 s` (syncs to `1.500 s` musical grid)
  - **`ADBE Position_0` (X)**:
    - Key 1 (`tStart`, `x = 60`): `outSpeed = 1650 px/s`, `outInf = 24%` (fast explosive launch)
    - Key 2 (`tApex`, `x = 1040`): `continuous = false`, `inSpeed = 240, inInf = 74%` / `outSpeed = 380, outInf = 52%` (dramatic slow-mo float through focal plane, immediate snappy roll-off)
    - Key 3 (`tEnd`, `x = 2040`): `inSpeed = 2900 px/s`, `inInf = 18%` (exponential gravity whip exit)
  - **`ADBE Position_1` (Y)**:
    - Key 1 (`y = 860`): `outSpeed = -1400, outInf = 24%`
    - Key 2 (`y = 332`): `continuous = true`, `inSpeed = 0, inInf = 78%` / `outSpeed = 0, outInf = 58%`
    - Key 3 (`y = 930`): `inSpeed = +2400, inInf = 18%`
  - **`ADBE Scale` (3D Depth Swell)**: `[112, 112]` (FG left) → `[98, 98]` (crisp midground focal plane) → `[116, 116]` (FG right bokeh exit), `outInf = 34%, inInf = 78%`
  - **`layer.motionBlur = true`** (creates real streaking at launch/exit and crisp clarity at slow-mo apex)

### 2.4 Anticipation, Onion-Skin & Camera Rig Curves
| Motion Element | Key Curve Settings | Notes |
|---|---|---|
| **Anticipation Leap Up-Left** | `0.50 s` duration, pancake squash `[102, 46]` (`ratio 2.2:1`) on launch | Precedes hero arc for tactile comic weight |
| **Long Hang-Time Onion-Skin Arc** | `1.50 s` (`36f`), 9 discrete outline ghosts spaced denser near apex (`0.34s` apart) and stretched (`[46, 74]`, `±16°`) on takeoff/landing | Pair with soft warm peach smear (`blur 10px`, `op 52–56%`) strictly lagging behind hero |
| **Macro Camera Pullback** | `Scale: [238,238] → [100,100] → [27,27]`, `outInf = 34%, inInf = 86%` | Matches hero visual diameter cleanly into wide room cut |
| **Slow Atmospheric Drift (Space / Moon)** | `setDecel` `outInf = 35%, inInf = 82%`, `Scale [100→103]` or `[89→92]` | Keeps contemplative shots breathing without looking static |

### 2.5 Silky `C∞` Analytical Motion & 18-Clone Liquid Comet Tails (v2.0 Upgrade)
| Motion Pattern | Formula / Settings | Why It Beats Multi-Key Auto-Bezier |
|---|---|---|
| **Cinema Liquid Motion Blur** | `shutterAngle = 220`, `shutterPhase = -110` (integer!), `motionBlurSamplesPerFrame = 32` | Eliminates 24fps stepping on rapid sweeps; AE throws error on float `shutterPhase` (`-112.5`) |
| **Buoyant `C∞` Quadratic Bezier (`applySilkyHeroArc`)** | `u(p) = p + k*sin(2*PI*p)/(2*PI)` (`k = 0.28–0.34`), `Pc = 2*P_apex - 0.5*(P0 + P1)` | Smooth `~2.0×` entry-to-apex ratio (replaces harsh `6×` mid-screen braking stall); sub-frame exact |
| **Silky `C∞` Cubic S-Spline (`applySilkyCubicSpline`)** | 4 control points `P0..P3` + `k = 0.24` | Effortless weaving between depth spheres or ocean-skim-to-skyward climbs with zero middle-key hiccups |
| **Analytical Newtonian Parabola Bounce** | `y = floorY - H * 4*f*(1-f)` + single continuous ease-out X + Gaussian squash `exp(-((t-tHit)/0.055)^2)` | Real gravity acceleration with zero horizontal speed bumps or sharp bounce pops |
| **18-Clone Tapered Liquid Comet Tail** | `18` clones @ `dt = 0.009–0.010s`, `scMul = 0.97 → 0.32`, `opMul = maxOp*(1-frac)^1.48`, blur starts at `30%` | Bends 100% along real curved Bezier trajectories (beats rigid PNG ribbons & slow uniform `ADBE Echo`) |
| **2.5D Orbiting Front/Back Crossfade** | `linear(Math.sin(th), -0.14, 0.14, 0, 100)` + back-side `blur 3.8px` | Seamless `±8°` depth handoff behind/in-front of central sphere (zero 1-frame snap) |
| **3D Ascending Logarithmic Spiral** | `rad = r0 * pow(r1/r0, u)`, `ang = a0 + sweep*u`, `s = s0 + (s1-s0)*u` | Sumptuous perspective ascent inside circular domes/oculi without linear corners |

---

## Department 3 — Art Style, Palettes & Tactile Surface Recipes

### 3.1 Seven Signature Poetic Color Palettes
| Mood / Scene Archetype | Primary BG Gradient | Accent / Light | Hero Ink / Silhouette | Shadow Tone |
|---|---|---|---|---|
| **1. Sunlit Drawing Paper** | `#FFFDF2 → #FAF5E4 → #EBDAC5 → #C7B19B` | `#FFFDF6` sun bloom, `#E2AC78` blush | `#14162E` deep indigo, `#1C1B1A` graphite | `#141418` charcoal, `#8C7864` warm umber |
| **2. Sunlit Gridded Desk** | `#FAF0D6` warm ivory wall + micro grid | `#FFF0C8` window sunbeam | `#FFFFFF` anime hand + `#242220` `1.05px` ink | `#8E6842` soft sepia (`blur 8px`) |
| **3. Watercolor Lavender Room** | `#EAE8F2` lavender wash | `#0B56C4 → #2AB5A8` teal-cobalt window beam | `#101422` 4-frame sketchy coil | `#7A8098` cool watercolor wash |
| **4. Cerulean-Peach Sunset Highway** | `#145CC9 → #5697E8 → #DFCBE6` sky / `#6F92DC → #EAB9C8 → #FCF0EC` floor | `#FFF5F7` cream beam, `#FFE0EC` mist | `#FFF7F4` luminous orb | `#2464CC` cerulean shadow shaft |
| **5. Bauhaus Risograph Archway** | `#D45A36 → #E88352` coral / `#EA9C34 → #F7CE4C` gold / `#EFE9D6` ivory | `#FFFDF4` arch doorway, `#FFF4CE` shaft | `#D6502E` hollow terracotta ring | `#B03D20` matte terracotta |
| **6. Deep Space Eclipse** | `#080B0E` void + curved cyan-slate planet limb | `#FFFBF2` corona burst, `#D4ECFA` anamorphic streak | `#D8E4EC` lit silver marble | `#101A22` deep slate |
| **7. Chiaroscuro Velvet Moon** | `#090C0F` charcoal → `#000000` pure black | `#FAF2E8` sunlit ivory, `#B6D4E4` ice rim catchlight | `#F4F6F8` serif title, `#FFFFFF` brush emblem | `#2D3E4A → #1B2730` velvet blue-slate |

### 3.2 Tactile Grain & Craft Surface Parameters
| Surface Property | Value | Implementation |
|---|---|---|
| **Canvas Paper Tooth Grain** | `amt = 6–9` (sky/paper), `10–15` (risograph/pencil/spheres) | Deterministic `mulberry32` pixel jitter on Canvas 2D |
| **Risograph 3D Lit Sphere Shading** | Far-left soft bounce `#F5DEC4` (`0–9%`) → coral core shadow `#D66542` (`26%`) → sunny terminator `#F6DD9C` (`58%`) → butter-cream `#FAF1C6` (`78–100%`) | Zero 1px white outline ring; `+15` risograph grain |
| **3-Facet Wooden Pencil** | Left sunlit `#F6CE78`, center `#DC9932`, right shadow `#6E3E0B` + `#A56C2C` paper bounce rim + 65 tapered cedar wood fibers | Anchor strictly at graphite tip (`[300, 1300]`) |
| **Delicate Anime Hand Lineart** | Stroke `1.05 px`, `rgba(30,28,26,0.80)` tapering to `0.00` at wrist; warm forearm rim `rgba(232,182,118,0.36)` `blur 8px` | Draw order: back fingers → palm/back-hand + back-hand ink → unbroken pencil → front thumb & index fill → front ink |
| **Chiaroscuro Dry-Brush Moon** | `950` curved strokes blurred `2.2 px` (`rgba(248,240,232,0.055)` & `rgba(20,34,46,0.085)`) + smooth ivory core + blurred ice-blue rim catchlight (`4.5px`, `blur 3px`) | Never use unblurred CAD vector rings |

---

## Department 4 — Rough Pencil Edges, Line Boil & Hand-Drawn Imperfection

### 4.1 `ADBE Roughen Edges` Safe-Tooth Lookup (`addPencilEdge`)
- **Golden Safety Rule**: Keep `Border < 0.55 × strokeWidth` on thin strokes so thin lines never erode to zero!
- Global crisp-graphite defaults: `Edge Type (0001) = 1 (Roughen)`, `Edge Sharpness (0003) = 1.85`, `Fractal Influence (0004) = 1.20`, `Complexity (0008) = 4.2`.

| Element Type | Stroke Width | `Border (0002)` | `Scale (0005)` | 12fps `Evolution (0009)` |
|---|---|---|---|---|
| **Hero Drawn Graphite Circle** | `4.0 px` | `1.85` | `6.8` | `posterizeTime(12); time * 165;` |
| **Charcoal Pencil Cast Shadow** | Solid/PNG | `2.50` | `7.2` | static (`false`) — gritty stippled fade edge |
| **Onion-Skin Outlines** | `3.4 px` | `1.60` | `6.5` | `12fps` boil (`true`) |
| **Solid Dark Indigo Hero Orb** | Filled circle | `1.65` | `7.5` | `12fps` boil (`true`) |
| **Floor Line & Trampoline Dent** | `2.0–2.2 px` | `1.20–1.80` | `6.0–7.0` | `12fps` boil (`true`) |
| **Desk Broken Graphite Lines** | `2.0–2.1 px` (`dash 18–22 / gap 4–7`) | `1.25–1.30` | `5.5` | `12fps` boil (`true`) |
| **Anime Hand Silhouette** | Filled + `1.05 px` ink | `1.15` (+ `Turbulent Displace` `amt 1.6, sz 8`) | `7.0` | `12fps` boil (`true`) |
| **Tiny Ring Orb & Dash Shadow** | `2.4–3.0 px` | `1.10–1.35` | `6.0–6.5` | `12fps` boil (`true`) |
| **Risograph Giant Sphere & Trail** | PNG (`380px` / `1100px`) | `1.35` | `7.0` | `12fps` boil (`true`) |
| **4-Frame Cel-Boil Sketch Orb** | 4 distinct `180×180` PNGs (`16` jittered ellipses each) | `1.25` | `6.5` | Frame cycle `2/24s` + `12fps` boil |

### 4.2 Hand-Drawn Boil (`ADBE Turbulent Displace` — `addHandBoil`)
- `Amount (0002)`: `1.6` (delicate `1.05px` anime interior lines), `2.2–2.4` (charcoal circles/ghosts)
- `Size (0003)`: `8` (fine ink grit), `16–18` (looser hand-drawn wobble)
- `Evolution (0006)`: `posterizeTime(12); time * 180;`

### 4.3 Trampoline Elastic Floor Dent Bowl
- Shape: 3-point Bezier concave cup (`width = 280px`, `depth = 36px`), fill `#E4D1B4`, top crease `#8E7E6C` (`2.0px`) + horizontal `DentCrease` (`330px`, `#6A6258`).
- **Peak timing rule**: Under `Posterize Time = 12`, peak `Scale = [100, 100]` and `Opacity = 94%` **right on the exact impact frame** (`tImpact`), snapping to `[108, 22]` by `+0.12s` and `0` by `+0.24s`; repeat at decaying depth (`52%`, `28%`) on impacts #2 and #3.

---

## Department 5 — Poetic Transitions & Match-Cut Grammar

| Transition Type | Exact Timing / Mechanics | Best Used Between |
|---|---|---|
| **1. Musical Mid-Cycle Match-Cut** | Hard cut on exact `90-frame (3.750s)` bar while hero runs identical `1.500s` global loop (`compStartGlobal` offset) | Room → Room → Highway → Archway → Space |
| **2. Macro Pullback + Preview Dissolve** | Rig scales `[100→27%]` over `0.92s` (`outInf 34 / inInf 86`) while next room's backplate fades `0 → 56%` over final `0.59s`, then hard cuts cleanly | Close-up paper world → Wide architectural room |
| **3. 4-Zone Frosted-Glass Spatial Wipe** | Hero & trail glide continuously through 4 vertical matte boundaries (`0..547`, `547..1135`, `1135..1371`, `1371..1920`), changing sharpness & lighting instantaneously on architectural seams | Within Bauhaus / architectural geometric scenes |
| **4. Cinema Exposure-Pull Eclipse Dim** | `ADBE Exposure2-0003`: `0.0 → -5.2 EV` over `1.26s` (`inInf 82 / outInf 54`) + subtle pan right `+75px` + opacity `100 → 8%` | Bright cosmic eclipse → Dark chiaroscuro finale |
| **5. Chiaroscuro Directional Light Sweep** | Cool slate `ADBE Tint` (`76% → 0%` over `1.95s`) + `ADBE Exposure2` (`-1.95 → -0.14 EV` over `2.25s`) | Dark reveal of final hero sphere/moon |
| **6. Subject-Face Emblem Morph** | Warm bronze dim `Tint (0 → 48%)` + `Exposure (-0.14 → -4.8 EV)` + `Opacity (100 → 0%)` while pure-white calligraphic end mark blooms `0 → 100%` directly on the darkening sphere's face, then glides `14px` to dead center `[960, 540]` on pure `#000000` | Finale title → Brand / Studio end-card |

### 5.2 Beat-Transition Optical Sync Grammar (v2.0 — Anti-"Kedat-Kedut" Rule)
**Golden Rule**: Never attach raw per-frame audio onset envelopes to master `Scale` or `Rotation` ("kedat-kedut" pulsing ruins poetic cinema). Sync to energetic soundtracks strictly via **beat-locked optical transitions** on a master `90_BeatTransition_BlurGlow` layer (ending cleanly before silent end-cards):

| Beat-Locked Optical Transition | Exact Effect & Calibration | Window Around Beat (`tHit`) |
|---|---|---|
| **1. Horizontal Whip-Pan Blur** | `ADBE Motion Blur`: Direction (`0001`) = `90°`, Length (`0002`) = `0 → 42–46 px → 0` | `tHit - 0.16s` → `tHit` → `tHit + 0.18s` |
| **2. Vertical Whip-Up Blur** | `ADBE Motion Blur`: Direction (`0001`) = `0°`, Length (`0002`) = `0 → 44 px → 0` | `tHit - 0.16s` → `tHit` → `tHit + 0.18s` |
| **3. Warm Orb-Iris Portal Wipe** | Outgoing orb/circle `#F6EAE2` (`blur 20px`) surges `Scale 10% → 1350%` (`pow(p, 2.3)`) + incoming solid dissolves `100% → 0%` over `0.24s` | Final `0.34s` into massive downbeat |
| **4. High-Threshold Optical Glow Bloom** | `ADBE Glo2`: Threshold **`86%`**, Radius `48`, Quiet rest **`0.04`**, Peak `0.28–0.46` (bright scenes) / `0.52–0.62` (dark/stabs) | `tHit - 0.14s` → `tHit` → `tHit + 0.24s` (mean clip `< 0.4%`!) |
| **5. Pre-Stab Rack-Focus Lens Snap** | Adjustment `Gaussian Blur` ramps `0 → 13–14px` + `Exposure -0.6 EV` during musical dip → **instant `0px` snap + `+0.28 EV` + expanding orbit ring** on exact stab | Dip precedes stab by `0.50s`; snaps cleanly on `tStab` |
| **6. Dry Breathless Silence Cut** | Intentionally **`0px` blur, `0` glow bloom** hard cut onto deep indigo void or pure `#000000` end-seal | Exact real `-66 dB` musical silence pauses (*jeda*) |

---

## Department 6 — Optical Depth, Frosted Glass & Lens Blur Systems

| Optical Layer | Blur / Settings | Blend / Mask | Role |
|---|---|---|---|
| **4-Zone Frosted Glass (AE Effect-Before-TrackMatte)** | Zone 1 (`x < 547`): trail `48px`, sphere `26px`; Zone 2 (`547..1135`): `0px`; Zone 3 (`1135..1371`): `0px` matte terracotta; Zone 4 (`x > 1371`): `36px` frosted bokeh | Hard vertical rectangular `TrackMatteType.ALPHA` solids | Blurs first, clips razor-sharp on exact glass seam — zero leak across partition |
| **Macro Shallow DOF (`act12`)** | `Gaussian Blur` animated `7.2 → 6.2 → 3.0 → 2.0 px` | Inverted ellipse `rx=620, ry=340, feather=260` | True macro camera focus falloff on close-up pencil |
| **Per-Act Edge Lens DOF** | `Gaussian Blur 4.2–6.5 px` | Inverted ellipse `rx=650–690, ry=345–355, feather=240–250` | Keeps focal subject razor-sharp while softening outer foreground corners |
| **Foreground Cloud DOF (`act5`)** | Closest cloud `9.5 px`, far edge `7.0 px`, mid puff `4.5 px` | Normal alpha sprites scrolling right-to-left | Immediate 3D separation between foreground clouds and sharp distant horizon |
| **Foreground Warm Bokeh Motes** | `r = 18–32 px`, `Gaussian Blur 14–22 px`, `op = 22–28%` (`SCREEN`) | Linear slow parallax drift `+75..90px` | Fills empty lower corners with tactile cinema depth |
| **Macro Prop Optical DOF (`act3`)** | Foreground right pencil `Gaussian Blur 3.2 px`; exiting left hand ramps `0 → 5.5 px` | Direct layer blur | Simulates shallow lens focus locked on midground desk orb |
| **Master Peripheral Lens DOF (`97`)** | `Gaussian Blur 3.8 px` | Inverted ellipse `rx=740, ry=375, feather=250`, fades to `0%` at `30.20–30.95s` | Unified anamorphic cinema-lens feel across every act |

---

## Department 7 — Lighting, Volumetric Beams & Zero-Overglow Calibration

### 7.1 The Three Iron Rules of Clean 16bpc Lighting
1. **Never put a global low-threshold `ADBE Glo2` on the Master Comp** over bright paper/cream acts (`#FAF0D6`, `#EFE9D6` have `~94%` luminance and clip instantly to `#FFFFFF`). Use `96_Master_Cinema_DepthVignette` (`MULTIPLY 16%`) instead!
2. **Always set `layer.blendingMode = BlendingMode.SCREEN` on transparent Shape Layers with `ADBE Glo2`**. In `16bpc`, `ADBE Glo2` expands alpha around blurred premultiplied black pixels; in `NORMAL` mode over a bright sky/wall this creates an ugly dark grey halo ring. `SCREEN` eliminates it 100%.
3. **Always Track-Matte Projected Floor Beams Below the Horizon (`y = 587..1080`)**. Blurred dark shadow beams positioned at `[ox, 587]` bleed upward above the horizon behind glowing horizon subjects unless hard-matted below `y = 587`.

### 7.2 Safe Non-Clipping Volumetric Lighting Ceilings
| Light Element | Fill Color | Blur | Opacity Range | Blend Mode |
|---|---|---|---|---|
| **Warm Paper Window Bloom (`act12`)** | `#FFF4D6` | `110 px` | `8%` (`±2.2%` flicker) | `SCREEN` |
| **Diagonal Desk Sunbeam (`act3`)** | `#FFF0C8` | `56 px` | `10%` (`±2.4%` flicker) | `SCREEN` |
| **Drifting Sunlit Dust Motes (`act3`/`act4`)** | `#FFF8E4` / `#E4FCFF` | `4.0–4.5 px` | `34–44%` | `SCREEN` |
| **Arched Window Teal Glow (`act4`)** | `#C6F4FF` | `62 px` | `11–17%` (`±2.8%` flicker) | `SCREEN` |
| **Window 4-Pt Star Glint (`act4`)** | `#FFFFFF` (`SCREEN`) | 3-stage `DeepGlow` `62%` thresh | `core 0.40 / mid 0.20 / wide 0.08` | `SCREEN` |
| **Sunset Horizon Mist (`act5`)** | `#FFE0EC` | `92 px` | `9–14%` (`±2.4%` flicker) | `SCREEN` |
| **Sunset Glowing White Orb (`act5`)** | `#FFF7F4` (`SCREEN`) | 2-stage Glow `76%/82%` | `rad 12 inten 0.34`, `rad 32 inten 0.14` | `SCREEN` |
| **Sunset Pinpoint Sky Star (`act5`)** | `act5_ring_star.png` | Single Glow `80%` thresh | `rad 8 inten 0.22` (`±10%` flicker) | `SCREEN` |
| **Bauhaus Doorway Shaft (`act6`)** | `#FFF4CE` | `56 px` | `9–15%` (`±2.6%` flicker) | `SCREEN` |
| **Frosted Coral Seam Backlight (`act6`)** | `#FFE2A8` | `64 px` | `9%` | `SCREEN` |
| **Eclipse Anamorphic Flare (`act7`)** | `#D4ECFA` (`1360×32`) | `36 px` | `16–22% → 0%` (`±3.2%` flicker) | `SCREEN` |
| **Chiaroscuro Moon Aura (`act8`)** | `#C4E0F0` | `82 px` | `5–16% → 0%` | `SCREEN` |
| **Master Cinema Depth Vignette (`96`)** | `#1A1614` | Inverted ellipse `feather 300px` | `16% → 0%` | `MULTIPLY` |

---

## Department 8 — Analog Flicker, Film Grain & Master Finishing Stack

| Master Layer (Bottom → Top) | Effect / MatchName | Exact Parameters / Expression | End-Card Fade |
|---|---|---|---|
| `95_Master_Analog_FilmFlicker` | `ADBE Exposure2` (`-0003`) | `posterizeTime(12); var fade = linear(time, 30.10, 30.90, 1.0, 0.0); var w = wiggle(12, 0.085) - value; var p = Math.sin(time * 43.0) * 0.028; clamp(w + p, -0.105, 0.105) * fade;` | Built into expression (`30.10–30.90s`) |
| `96_Master_Cinema_DepthVignette` | Solid `#1A1614` (`MULTIPLY`) | Inverted ellipse `rx=810, ry=410, feather=300`, `op = 16%` | `30.20–30.95s` → `0%` |
| `97_Master_Peripheral_LensDOF` | `ADBE Gaussian Blur 2` | `blur = 3.8 px`, inverted ellipse `rx=740, ry=375, feather=250` | `30.20–30.95s` → `0%` |
| `98_Master_Organic_FilmGrain` | `ADBE Noise2` | `Amount (0001) = 1.5`, `Use Color Noise (0002) = 0` (monochrome), `Clip (0003) = 1` | `30.30–30.95s` → `0%` |
| `99a_Letterbox_Top_108px` | Solid `#000000` | `1920 × 108` at `[0, 0]` | Always `100%` |
| `99b_Letterbox_Bot_107px` | Solid `#000000` | `1920 × 107` at `[0, 973]` | Always `100%` |

---

## Department 9 — Editorial Typography, Micro-UI & End-Card Craft

| Element | Font / Size / Color | Layout & Animation |
|---|---|---|
| **Whisper Horizon Caption (`act5`)** | `SegoeUI`, `22 px`, `#FFFFFF`, `tracking 35` | Centered `[960, 488]`, opacity `0 → 88%` over `0.50s`; delayed `"?"` fades in `1.85s` later for poetic pause |
| **Micro-UI Typed Dialog (`act6`)** | `SegoeUI`, `20 px`, `#3A332C`, `LEFT_JUSTIFY`, `tracking 10` | Horizontal Track-Matte scale wipe `[0→100%]` + tiny `(>)` chevron circle (`r=8, stroke=1.3`) + mirror floor reflection (`Scale [100,-100], #C98D6C, op 36%`) |
| **2-Row Dismissible Micro-Chips (`act6`)** | `Georgia`, `13 px`, `#3A332C`, `"\u00D7"` close glyph | Rounded rect pills (`h=22, roundness=11, stroke=1.1 #4A423A`), staggered `0.08s` per chip (`y=492` row 1, `y=520` row 2) |
| **Editorial Title Plate (`act8`)** | Chrome CDP HTML: `project` (`Segoe UI 300 13px ls:9px`) / `Orb’s Journey` (`Baskerville Old Face / Didot italic 300 52px`) / `seven` + mini mark | Rendered via Chrome CDP (`900×280`) for crisp ultra-thin italic high-contrast serif that AE text layers cannot match cleanly |
| **Pure-White Calligraphic End Mark** | Chrome CDP SVG (`400×300`, `Brush Script MT / Segoe Script` bold italic stacked, `-6°` tilt, `#FFFFFF`) | Scaled `24%` (`~58×42px` on 1080p), blooms `0→100%` on darkening subject face then glides cleanly to `[960, 540]` |

---

## Department 10 — Render, Delivery & AE 2023 Compatibility

| Setting | Value | Rationale |
|---|---|---|
| **Headless Build** | `AfterFX.com -noui -m -s` via `runHeadlessJsx` | Dialog-free, zero Safe-Mode corruption; assert `r.ok && r.data?.resultJson?.ok` |
| **Headless Render** | `aerender.exe -mfr OFF -RStemplate "Best Settings" -OMtemplate "High Quality"` | Deterministic expression & 16bpc evaluation with zero MFR frame glitches |
| **Under-20MB Master Encode** | 2-pass `ffmpeg`: `-c:v libx264 -preset slow -b:v 4100k -maxrate 6200k -bufsize 10000k -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart` | Delivers `~16.9–17.8 MiB` for 33s @ 1080p24 with crisp grain retention |
| **Official AE 2023 Export** | `app.executeCommand(4168)` (`"Save a Copy As 23.x..."`) via `scripts/export_ae2023.py` | Produces official Adobe `23.x` binary header (`005e0009`) without risky hex editing |
| **Official AE 2022 Export** | `app.executeCommand(4167)` (`"Save a Copy As 22.x..."`) | Same script with `--cmd 4167` if user needs AE 2022 |
