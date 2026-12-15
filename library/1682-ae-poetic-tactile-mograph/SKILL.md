---
name: ae-poetic-tactile-mograph
description: >-
  Create Korean/Japanese indie poetic tactile mixed-media motion graphics (Gamsung Mograph,
  Risograph 2D-2.5D, Play Study / Seven aesthetic) in native Adobe After Effects 2024 with
  optional official AE 2023 (.aep 23.x) export. Use when the user asks to make a poetic,
  art-house, tactile, hand-drawn/risograph, anime-adjacent, or atmospheric 2D-2.5D mograph
  video with expressive Separate-XY speed graphs, rough pencil edges, 12fps on-2s vs 24fps
  cadence, frosted-glass depth blur, volumetric non-clipping lighting, and analog film flicker.
---

# AE Poetic Tactile Motion Graphics (Gamsung / Risograph / 2D–2.5D Pipeline)

Build studio-grade **Korean/Japanese Indie Poetic Motion Graphics** (*Gamsung Mograph*, tactile risograph, 12fps hand-drawn cel-boil + 2.5D optical compositing) natively in editable **Adobe After Effects 2024 (`16bpc`)**, with optional official **AE 2023 (`23.x`)** project export.

## Disclosed References & Scripts

Load only the module needed for the active gate:
- Complete 260+ parameter bank across 10 departments (timing, graphs, palettes, rough pencil tooth, transitions, 4-zone frosted DOF, non-clipping lighting, analog flicker, typography, encoding) → [parameter-bible.md](./references/parameter-bible.md)
- Production-tested AE 2024 ExtendScript helper library (Separate-XY gravity/whip graphs, `addPencilEdge`, `addPeripheralDOF`, 4-zone frosted-glass mattes, 12fps flicker, `SCREEN` glow) → [ae-extendscript-toolkit.md](./references/ae-extendscript-toolkit.md)
- Headless Chrome CDP Canvas/SVG tactile plate recipes (risograph spheres, beveled pencil, tapered anime hand, soap-bubble star ring, exponential light pillar, chiaroscuro moon) → [canvas-tactile-plates.md](./references/canvas-tactile-plates.md)
- Official Adobe AE 2024 → AE 2023 (`23.x`, cmd `4168`) headless-assisted exporter → [export_ae2023.py](./scripts/export_ae2023.py)
- Over-glow clipping, flicker motion-delta, frozen-run & 1080p zoom-crop QA verifier → [audit_tactile_mograph.py](./scripts/audit_tactile_mograph.py)

---

## Six Mandatory Production Gates (Execute in Order)

### Gate 1 — Rhythm, Musical Grid & Beat-Transition Blueprint
1. Lock the master comp to **`1920 × 1080 @ 24 fps`, `16bpc`**, Cinemascope letterbox (`top = 108px`, `bottom = 107px`, `#000000`), integer shutter settings (`shutterAngle = 220°`, `shutterPhase = -110`, `motionBlurSamplesPerFrame = 32` for silky motion; `150°–180°` for crisp graphic cuts).
2. Structure scenes on exact musical phrase landmarks (either steady `90f = 3.750s` bars for ambient tracks OR rapid `2.3–2.8s` phrase cuts + exact silence pauses & impact stabs extracted via audio onset analysis for energetic tracks).
3. **True Beat-Sync Rule (NO "Kedat-Kedut" Scale Throbbing)**: Never pulse master camera scale/rotation continuously on every audio transient. Land **bespoke optical transitions** (Horizontal/Vertical Whip-Pan Directional Blur, Warm Orb-Iris Portal Wipe, High-Threshold Glow Bloom, Pre-Stab Rack-Focus Lens Snap, Dry Silence Cut) directly on verified phrase beats and carry orb velocity across cuts.
4. Assign explicit **cadence contrast** per act (see [parameter-bible.md](./references/parameter-bible.md) §1):
   - Intimate/hand-drawn acts (paper, desk, watercolor room) → **`12 fps` (`on-2s`)** via top `ADBE Posterize Time = 12` adjustment layer.
   - Sweeping/optical/atmospheric/architectural acts (colonnade, cloud sea, frosted-glass gallery, observatory, sky-well oculus, sunset sea, finale) → **full `24 fps`** silky motion + `220°` AE Motion Blur.
- **Done when**: Every act has an exact frame range, cadence (`12fps` or `24fps`), palette mood, beat-locked optical transition type, and zero continuous scale-throbbing layers.

### Gate 2 — Hybrid Tactile Asset Factory (Zero Flat Digital Vectors)
1. Build painterly/illustrated architectural & atmospheric environments (terracotta courtyard, backlit cumulus cloud sea, 5-arch cobalt colonnade, emerald mirror atrium, frosted prism gallery, brass observatory, sky-well oculus rotunda, sunset mirror ocean) via AI generation or deterministic headless Chrome CDP Canvas 2D (`Emulation.setDefaultBackgroundColorOverride` alpha `0`) following [canvas-tactile-plates.md](./references/canvas-tactile-plates.md):
   - Use **clip-and-shift arch cutouts** for mathematically seamless 3D recessed masonry thickness (zero polygonal notches).
   - Paint **opaque multi-lobed cloud ridges** via offscreen `source-in` / `source-atop` gradients (never translucent overlapping circles).
   - Add fine monochromatic paper grain (`amplitude 6–15`) and subtle limewash mottling to every painted surface.
   - Use 5-stop wide radial sun blooms (`r ≥ 880`) and 150+ perspective-tapered horizontal wave sparkles for sunset oceans (zero hard gradient rings or flat reflection trapezoids).
   - Proof all rendered plates on a contact sheet and inspect via `read_file` before building AE.
- **Done when**: Every backplate and hero sprite is visually inspected on a proof sheet with aligned horizon/waterlines, zero clipped edges, and zero white premultiplied rings.

### Gate 3 — Silky C²/C∞ Analytical Motion, Fluid Comet Tails & Separate-XY Physics
Import helpers from [ae-extendscript-toolkit.md](./references/ae-extendscript-toolkit.md) and eliminate all keyframe hiccups:
1. **Silky `C∞` Analytical Sweeps (`applySilkyHeroArc` & `applySilkyCubicSpline`)**: For smooth gliding orbs, cloud/canyon weaves, and frosted-glass sweeps, drive `Position` & `Scale` via sub-frame-exact quadratic/cubic Bezier expressions with gentle cosine buoyancy (`u(p) = p + k*sin(2*PI*p)/(2*PI)`, `k = 0.24–0.34`, graceful `~2.0×` entry-to-apex ratio) instead of harsh `6×` mid-screen braking or multi-keyframe Auto-Bezier speed bumps.
2. **Fluid 18-Clone Tapered Liquid-Comet Tails (`attachLiquidCometTail`)**: Replace stiff static PNG ribbon sprites (which cannot bend on curves) and slow uniform-width `ADBE Echo` with **18 time-lagged orb clones (`dt = 0.009–0.010s`)** behind the hero using `valueAtTime(Math.max(0, time - lag))`, tapering scale (`0.97 → 0.32`), opacity (`maxOp * (1-frac)^1.48`), and progressive tail blur.
3. **Real Gravity Bounces (`setGravityY` or Analytical Newtonian Parabolas)**: Separate X & Y (`y = floorY - H * 4*f*(1-f)` paired with single continuous ease-out X drift and smooth Gaussian-bump elastic cushion squash) so bounces feel fluid without horizontal stutter.
4. **2.5D Orbiting & Logarithmic Spirals**: For orbs passing behind & in front of central spheres, use smooth `linear(Math.sin(th), -0.14, 0.14, 0, 100)` opacity crossfades (zero 1-frame snap) and depth-matched scale/blur.
- **Done when**: Every moving orb uses smooth C²/C∞ trajectories or calibrated gravity cusps, curved trails follow the exact path with zero stepping, and all shadows/reflections/lines are mathematically locked.

### Gate 4 — Tactile Surface, Optical Transitions & Non-Clipping Lighting Stack
Layer texture, depth, transitions, and analog imperfection in exact order (parameters in [parameter-bible.md](./references/parameter-bible.md) §4–§8):
1. **Rough Graphite / Dry-Pencil Edges (`addPencilEdge`)**: Apply `ADBE Roughen Edges` (`Edge Type = 1`, `Sharpness = 1.85`, `Complexity = 4.2`, `Scale = 5.5–8.0`, 12fps `Evolution` boil) ONLY to drawn lines, stone/water ripples, onion-skin ghosts, shadows, and flat silhouettes — keeping `Border < 0.55 × strokeWidth`. **NEVER apply `ADBE Roughen Edges` to soft-halo glowing spheres** (it chews jagged spikes into translucent halos).
2. **4-Zone Frosted-Glass & Real-Time Water Reflections**: Leverage AE's *Effects-before-TrackMatte* pipeline for razor-sharp glass seams (`20–40px` frosted diffusion behind glass vs `0px` in open space). For pools/oceans, duplicate the hero comet precomp with `Scale = [100, -76]`, `Gaussian Blur 8–9px`, animated `ADBE Turbulent Displace`, and hard rectangular `TrackMatteType.ALPHA` strictly below the waterline.
3. **Beat-Transition Optical Blur & High-Threshold Glow (`90_BeatTransition_BlurGlow`, ends before silent end-card)**:
   - Pulse `ADBE Motion Blur` (`90°` H-whip / `0°` V-whip, `0 → 42–46px → 0` over `±0.16s`) strictly across directional beat cuts.
   - Pulse `ADBE Gaussian Blur 2` (`0 → 14–18px → 0`) across bloom/portal cuts.
   - Calibrate `ADBE Glo2` at **`86%` threshold, `0.04` quiet rest intensity**, pulsing cleanly to `0.28–0.62` ONLY across beat transitions & 4-stab impacts (keeps mean highlight clipping `< 0.4%` with zero washout on bright travertine/pastel scenes).
   - Always set **`blendingMode = BlendingMode.SCREEN`** on transparent Shape Layers carrying `ADBE Glo2`.
4. **Master Analog Finishing Stack (`Main` comp, layers `95–99`)**:
   - `95_Master_Analog_FilmFlicker`: 12fps `ADBE Exposure2` (`±0.08–0.10 EV`).
   - `96_Master_Cinema_DepthVignette`: `MULTIPLY` `#141016` (`16%` opacity, feathered inverted ellipse).
   - `97_Master_Peripheral_LensDOF`: subtle `Gaussian Blur 3.6–3.8px` inverted ellipse (`rx=740, ry=375, feather=250`).
   - `98_Master_Organic_FilmGrain`: monochrome `ADBE Noise2` (`1.5%`).
   - Terminate layers `90–98` cleanly at the exact cut before any pure-black silent end-card hold.
   - `99a/99b`: Exact pure `#000000` Cinemascope letterbox bars (`108px / 107px`).
- **Done when**: Build completes with `resultJson.ok === true` and `0` AE expression errors.

### Gate 5 — Fast Spot-Check → Full Render → 1080p Visual QA & Clipping Audit
1. **Mandatory Fast 5–8 Frame Spot-Check BEFORE Full Render**: Render 5–8 single hero frames (`startFrame = f, endFrame = f`) spanning new worlds, frosted splits, captions, and the end-seal; inspect every PNG via `read_file` to catch text overlaps, washout, or stepping in ~45s instead of waiting 8 minutes.
2. Render full frames via `aerender.exe -mfr OFF -RStemplate "Best Settings" -OMtemplate "High Quality"` (outputs `.mov` on Windows), then encode 2-pass H.264 `< 20 MB` (`-preset slow -b:v 3600k..4100k -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart`).
3. Run `scripts/audit_tactile_mograph.py` + generate a 24-frame full-film overview contact sheet:
   - Mean highlight clipping `< 1.0%` (`RGB > 250` — ignore intentional single-frame cream iris wipes).
   - Living flicker & motion delta (`mean delta ≥ 1.2`, zero unintended frozen runs before end-hold).
   - Visually inspect `overview_24f.png` and full-res 1080p key frames via `read_file`. Fix any defect and re-render before delivery.
- **Done when**: Every 1080p key frame and 24-frame overview passes with clean typography contrast, silky comet tails, zero over-glow, and balanced analog depth.

### Gate 6 — Dual-Version `.aep` Delivery (AE 2024 + Optional AE 2023)
1. Sync the verified AE 2024 `.aep` via Node `fs.copyFileSync` (never ExtendScript `File.copy()`).
2. Whenever the user requests AE 2023 compatibility, run `scripts/export_ae2023.py --src <2024.aep> --dst <2023.aep> --verify-str <CompName>` to execute Adobe's official **`Save a Copy As 23.x...` (`cmd 4168`)** and verify the saved binary header (`005e0009`) and comp integrity.
- **Done when**: Master MP4 (`< 20 MB`), AE 2024 `.aep`, and (when requested) official AE 2023 `.aep` are all verified on disk and linked cleanly.

---

## Non-Negotiable AE 2024 Guardrails

1. **Always Set `td.baselineShift = 0` in `addText()`**: AE persists Character panel `baselineShift` across sessions, silently shifting all text layers vertically by hundreds of pixels.
2. **Always Use PostScript Font Names & JS Unicode Escapes**: Pass `"SegoeUI"` / `"Georgia-Italic"` / `"ArialMT"` (never space-separated display names) and `"\u2019"` / `"\u00D7"` (ExtendScript reads raw UTF-8 without BOM as Latin-1 mojibake).
3. **Strict Parenting Order**: Create `parent` at rest → parent all children → explicitly set child local `Position`, `Rotate Z`, and `Scale` (especially `[100, 100]` on scaled rigs) → animate `parent` LAST.
4. **Calibrate `ADBE Glo2-0002` Against `(tp.value / 0.60)`**: 16bpc threshold scale is `32768` (not `255`); never touch `ADBE Glo2-0006`.
5. **Fresh Headless Init (`AfterFX.com -noui`)**: Never call `app.project.close()` on a fresh startup session (kills AE with exit code 1 / `resultJson: null`). Use `if (!app.project || app.project.numItems > 0) app.newProject();`.
6. **Integer `shutterPhase` Only**: AE throws `"Unable to set shutterPhase ... is not an integer"` on floats like `-112.5` — always use even `shutterAngle` (`220` / `180`) and `Math.round(-shutterAngle * 0.5)`.
7. **PropertyGroup Handle Invalidation**: Adding multiple `ADBE Slider Control` effects to `ADBE Effect Parade` invalidates earlier JS property handles — always set values/keyframes immediately after each `addProperty()` or re-fetch by name.
8. **Verified MatchNames (`ADBE Geometry2` & `ADBE Motion Blur`)**: On `ADBE Geometry2`, `0011` = Uniform Scale, `0003` = Scale Height, `0007` = Rotation, `0008` = Opacity (guessing `0008` for Rotation turns Opacity to `0%` black!). On `ADBE Motion Blur`, `0001` = Direction, `0002` = Blur Length.
9. **Never Apply `ADBE Roughen Edges` to Soft-Halo Glowing Spheres**: Reserve rough pencil edges for ink/chalk lines, ripples, shadows, and flat silhouettes; soft translucent halos develop jagged spikes under `Roughen Edges`.
10. **Never Kill GUI `AfterFX.exe` During Iterative Builds**: Always build via headless `AfterFX.com -noui -m -s` and render via `aerender.exe -mfr OFF`. Reserve GUI launch strictly for `scripts/export_ae2023.py`, which handles startup/drover modals cleanly and quits via `app.quit()`.
