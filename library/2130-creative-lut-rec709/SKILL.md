---
name: creative-lut-rec709
description: >-
  Generate and improve creative look .cube 3D LUTs for DaVinci Resolve that sit after a
  CST Out to Rec.709 or sRGB, and convert .cube LUT packs into Adobe Lightroom / Lightroom
  Mobile .xmp presets. Covers film emulations, stylised looks and strength or flavour
  variants per look, with validation and preview sheets. Use when the user wants a new LUT
  look, a LUT pack, a film emulation LUT, Lightroom Mobile presets from .cube files, or to
  tweak or extend the existing 23-look pack.
---

# Creative LUT Generator (Rec.709 / sRGB, after CST Out)

Focused extract of the original `color-grade` skill. It keeps only what is needed to
**create new look LUTs**. Frame analysis, shot matching, log detection, video export and
correction fitting were removed.

This exact setup produced the 143-LUT pack (23 looks). Rebuilding with unchanged recipes
gives byte-identical files.

## Where the LUT sits

```
Camera Log -> [CST: Log to Rec.709 Gamma 2.4 or sRGB] -> [Creative Look LUT] -> Output
                                                         ^ every LUT made here
```

- Input and output are **display-referred** Rec.709 / sRGB, range 0..1.
- Never apply to log footage. A look LUT on log looks flat and wrong; that is a missing CST.
- Rec.709 and sRGB share primaries. LUTs are authored for Gamma 2.4 (BT.1886) and work on
  sRGB with a negligible tone difference.

**Resolve setup:** Colour Science DaVinci YRGB, Timeline Rec.709 Gamma 2.4,
Project Settings > Color Management > 3D LUT interpolation = Tetrahedral.
Node chain: `Node 1 CST Out` -> `Node 2 balance/exposure` -> `Node 3 look LUT`.
Dial the amount with **Key > Key Output Gain**.

## Folder layout

```
creative-lut-rec709/
  SKILL.md              this file
  PACK_README.md        README copied into the pack root (user-facing install guide)
  package.json          optional: installs sharp for preview sheets
  scripts/
    lut-engine.mjs              colour ops, .cube writer, .cube parser and trilinear sampler
    looks.mjs                   the 23 look recipes and their variants (config only)
    build-pack.mjs              writes folders, LUTs, per-look README, previews, _validation.json
    build-lightroom-mobile.mjs  converts .cube packs into Lightroom Mobile .xmp presets + bulk .zip
```

## Quick start

```bash
cd creative-lut-rec709
npm install            # optional, only for preview PNGs (sharp)

# Build every look: 33-point cubes, previews, validation
node scripts/build-pack.mjs --out ../Lancea_LUT_Pack_Rec709

# Build one look only (id = folder name in looks.mjs)
node scripts/build-pack.mjs --out ../Lancea_LUT_Pack_Rec709 --only 03_Portra_400

# Larger grid, no previews
node scripts/build-pack.mjs --out ../Lancea_LUT_Pack_65 --size 65 --no-previews
```

Then copy `PACK_README.md` to the pack root as `README.md` and zip:

```powershell
Copy-Item PACK_README.md ..\Lancea_LUT_Pack_Rec709\README.md
Compress-Archive -Path ..\Lancea_LUT_Pack_Rec709 -DestinationPath ..\Lancea_LUT_Pack_Rec709.zip -Force
```

Requirements: Node 18+. No other dependency for the LUTs themselves.

## Output

```
Lancea_LUT_Pack_Rec709/
  01_Kodachrome_64/
    Lancea_Kodachrome64_01_StandardRec709.cube
    Lancea_Kodachrome64_02_SoftRec709.cube
    ...
    README.md            variant list for this look
  ...
  23_Fujifilm_Simulations/
  _Previews/<look-id>.png  every variant on a test chart
  _validation.json         per-file validation result
```

File naming: `Lancea_<short>_<NN>_<Variant_Name>Rec709.cube` (and `Lancea_<short>_<NN>_<Variant_Name>.xmp` for Lightroom Mobile), NN follows variant order in `looks.mjs`.

## Converting `.cube` LUTs to Lightroom Mobile presets (`.xmp`)

`scripts/build-lightroom-mobile.mjs` converts all `.cube` LUTs across `Lancea_LUT_Pack_Rec709`
(143 LUTs) and `Lancea_LUT_Pack_2_Rec709` (101 LUTs) into **244 Adobe Lightroom / Lightroom Mobile
presets (`.xmp`)** inside a unified output folder (`Lancea_LUT_Pack_LightRoomMobile`).

### Usage (run from repo root)

```bash
# Default: reads Pack 1 & Pack 2 -> writes Lancea_LUT_Pack_LightRoomMobile
node creative-lut-rec709/scripts/build-lightroom-mobile.mjs

# Custom input/output paths
node creative-lut-rec709/scripts/build-lightroom-mobile.mjs \
  --out Lancea_LUT_Pack_LightRoomMobile \
  --pack1 Lancea_LUT_Pack_Rec709 \
  --pack2 Lancea_LUT_Pack_2_Rec709
```

### How `.cube` -> `.xmp` conversion works

Lightroom Mobile does not import `.cube` files directly, and hides `PresetType="Normal"` XMP
files whose outer `<rdf:Description>` has no develop sliders and relies solely on an
unregistered inline `crs:RGBTable` creative profile. Instead, `build-lightroom-mobile.mjs`
analyses each 3D `.cube` LUT via tetrahedral sampling and decomposes its colour and tonal
response into native **Adobe Camera Raw / Lightroom Mobile PV2012 develop settings**
(`crs:Version="11.3"`, `crs:ProcessVersion="11.0"`, `crs:HasSettings="True"`, `<crs:Look crs:Name=""/>`),
so every preset appears reliably under **Presets > Yours > User Presets** and works on both
**JPG/HEIC** and **RAW/DNG** images:

- **Orthogonal tonal & neutral-axis decomposition (zero double-counting):**
  1. Samples 65 neutral grey points `L(t, t, t)` and extracts proportional **Basic 2012**
     controls (`Exposure2012`, `Contrast2012`, `Highlights2012`, `Shadows2012`,
     `Whites2012`, `Blacks2012`), then maps the exact residual luma curve into a 7-point
     `<crs:ToneCurvePV2012>` (`0..255`), preserving lifted matte blacks and creamy rolled
     highlights to 1 code value.
  2. Extracts mid-grey warmth and green/magenta shift into `crs:IncrementalTemperature` and
     `crs:IncrementalTint` (`crs:WhiteBalance="Custom"`), subtle shadow/highlight tinting
     into `SplitToningShadowHue/Saturation` and `SplitToningHighlightHue/Saturation`, and
     fits the exact remaining per-channel shadow/highlight crossover into 7-point
     `<crs:ToneCurvePV2012Red>`, `<crs:ToneCurvePV2012Green>`, and `<crs:ToneCurvePV2012Blue>`.
- **Selective 3D colour decomposition (8-band HSL + Camera Calibration):**
  1. Evaluates the 1D neutral-curve baseline on chromatic test swatches across Lightroom's
     8 HSL hue bands (`Red 0`, `Orange 30` with extra skin-tone weights, `Yellow 60`,
     `Green 120`, `Aqua 180`, `Blue 225`, `Purple 270`, `Magenta 315`) and compares it
     against the full 3D `.cube` output `L(r, g, b)`.
  2. Fits global `Saturation` and low-chroma `Vibrance`, shares ~25% of primary R/G/B corner
     shifts with **Camera Calibration** (`ShadowTint`, `RedHue/Saturation`,
     `GreenHue/Saturation`, `BlueHue/Saturation`), and writes the band-specific residuals to
     `HueAdjustment*`, `SaturationAdjustment*`, and `LuminanceAdjustment*`.
  3. Automatically detects monochrome / B&W LUTs (e.g. `Lancea_Fujifilm_11_Acros_MonoRec709.cube`,
     `Lancea_Cine_Film_Noir_BWRec709.cube`), setting `crs:Saturation="-100"` while keeping per-band
     `LuminanceAdjustment*` channel filtering intact.

### Lightroom Mobile output layout

```
Lancea_LUT_Pack_LightRoomMobile/
  00_IMPORT_SEKALIGUS_ZIP/
    Lancea_LUT_Pack_1_Rec709_ALL.zip   all 143 Pack 1 .xmp presets for one-step mobile import
    Lancea_LUT_Pack_2_Rec709_ALL.zip   all 101 Pack 2 .xmp presets for one-step mobile import
  Lancea_LUT_Pack_1_Rec709/
    01_Kodachrome_64/Lancea_*.xmp      appears in User Presets as Lancea_<LookName>
    ...
    23_Fujifilm_Simulations/Lancea_*.xmp
  Lancea_LUT_Pack_2_Rec709/
    01_Dark_Aesthetic/Lancea_*.xmp
    ...
    13_LanceaLUT/Lancea_*.xmp
  _daftar_preset.json                  conversion manifest (244 presets, parameter summary, 0 failures)
```

## Tone model

- **Light-like ops run in linear light.** `exposure` and `wb` decode with BT.1886
  (gamma 2.4), apply gains, re-encode. Gains above 1 use a shoulder
  `x*g / (1 + x*(g-1))`, so white stays at 1.0 instead of clipping one channel and skewing hue.
- **Luma ops keep chroma.** `lumaCurve` and `contrast` with `mode:'luma'` move Rec.709 luma
  and add the same offset to R, G and B, so hue and saturation do not drift.
- **Hue and saturation ops run in HSV or luma-chroma space**, where perceptual behaviour
  is wanted.
- **Every op takes a strength `k`** that interpolates its *parameters* from neutral (0) to
  authored (1). Variants scale parameters; they never blend the result with the original.
- Every op clamps to 0..1 after it runs.

## Op reference (`lut-engine.mjs`)

| Op | Helper in looks.mjs | Params | Use |
|---|---|---|---|
| `exposure` | `EXP(stops)` | `stops` | Brightness in linear light |
| `wb` | `WB(temp, tint)` | `temp` (+warm), `tint` (+magenta) | White balance, luma-normalised. 0.1 is subtle, 0.3 strong |
| `contrast` | `C(amount, pivot, mode)` | `amount` (-0.5..0.4), `pivot`, `'rgb'` or `'luma'` | Smooth S-curve, slope `1+amount` at pivot. `rgb` also adds saturation |
| `lumaCurve` | `LC(pts)` | `[[x,y],...]` | Tone curve on luma only (monotone cubic spline) |
| `curve` | `CURVE({m,r,g,b})` | point lists per channel | Custom curves, cross-process, channel tints |
| `matte` | `MATTE(black, white, soft)` | lift blacks, pull whites, knee width | Faded / matte look, mids untouched. Negative black crushes |
| `splitTone` | `SPLIT(shHue, shSat, hiHue, hiSat, mid)` | hue in degrees, sat 0.02..0.12 | Zero-luma tints by tonal range. Shadow tint fades toward pure black |
| `hsl` | `HSL({band:{h,s,l}})` | bands `red orange yellow green aqua blue purple magenta`; `h` degrees, `s` and `l` -1..1 | Lightroom-style HSL mixer, neutrals protected |
| `sat` | `SAT(amount, {vibrance, shadowSat, highSat})` | multiplier and range modifiers | Saturation around Rec.709 luma |
| `cdl` | (none, use `{op:'cdl', ...}`) | `slope[3] offset[3] power[3] sat` | ASC CDL, Resolve-compatible maths |
| `lgg` | (none, use `{op:'lgg', ...}`) | `lift[3] gamma[3] gain[3]` as offsets from neutral | Lift / gamma / gain wheels |
| `mixer` | `MIX(m)` | 3x3, rows = output R, G, B | Mono conversion, redscale, channel swaps |

HSL band centres: red 0, orange 30, yellow 60, green 120, aqua 180, blue 225, purple 270,
magenta 315. Neighbouring bands cross-fade, so weights always sum to 1.

## Colour science rules

- **Desaturating warm tones in HSL gives brown or sepia.** Move warm hues with hue shift
  or `wb` instead.
- **Skin lives at H 10-35, S 0.08-0.45, L 0.25-0.75.** Keep `orange` hue shifts within
  about +-5 degrees and prefer `l` over `s` for skin glow.
- **Protect neutrals.** `hsl` fades out on low-saturation and near-black pixels.
- **Large hue shifts tear.** Shifting one band by more than ~60 degrees while its neighbour
  stays put creates a visible seam in gradients. Spread big shifts across adjacent bands
  (see `Purple Chrome` in Lomography).
- **3D LUTs allow cross-channel work** (R output can depend on G and B).
- **LUTs have no spatial awareness**: no grain, halation, vignette, sharpening or noise
  reduction. Film stocks are approximated by tone and colour response only.

## Look recipe format (`looks.mjs`)

```js
{
  id: '24_My_Look',            // folder name, keep the NN_ prefix for sort order
  short: 'MyLook',             // file name prefix
  title: 'My Look',            // shown in .cube TITLE and previews
  desc: 'One line describing the look.',
  base: [                      // the look at 100%
    C(0.15, 0.45),
    WB(0.1),
    SPLIT(190, 0.06, 35, 0.04),
    HSL({ green: { h: 20, s: -0.3 } }),
    SAT(0.95),
  ],
  variants: STD(               // adds Standard (k 1), Soft (k 0.6), Strong (k 1.3)
    V('Warm', [WB(0.15)]),           // V(name, extraOpsAfterBase, k, preOpsBeforeBase)
    V('Bright', [], 1, [EXP(0.3)]),
  ),
}
```

A variant with `ops: [...]` replaces the base completely (used by the Fujifilm sims):
`{ name: 'Classic Chrome', ops: [C(0.15), SAT(0.8), ...] }`.

Recipe order that behaves well: exposure -> contrast / curves -> white balance ->
split tone -> HSL -> matte -> global saturation.

## Current pack (23 looks, 143 LUTs)

| id | Base character | Extra variants |
|---|---|---|
| 01_Kodachrome_64 | contrast 0.25, warm, punchy red/yellow, deep blue | Warm Sun, Faded Slide, Deep Blue Sky |
| 02_Palm_Springs | +0.15 EV, warm, cyan sky/water, light matte | Pastel, Golden Hour, Pool Teal |
| 03_Portra_400 | soft luma curve, peach skin, muted greens/blues | Overexposed +1, Cool Shade, Golden |
| 04_Portra_800 | warmer, richer, teal shadows | Low Light, Pushed +1, Warm Wedding |
| 05_Fashion_Film | luma contrast, glowing skin, others desat | Cool Editorial, Warm Glow, Muted |
| 06_Nomad | earthy olive, dusty blues, matte | Desert, Highland, Dusty Matte |
| 07_Filmmaker | gentle contrast, highlight roll-off | Teal Orange, Warm Drama, Neutral Clean |
| 08_Portrait_160 | low contrast, quiet colour | Bright Airy, Studio Neutral, Warm Skin |
| 09_Road_Runner | contrast 0.3, vivid, crisp blacks | Asphalt, Sunset Drive, Night Neon |
| 10_Moody_Aqua | -0.2 EV, greens to aqua, cool matte | Deep Ocean, Mint Fade, Warm Skin Aqua |
| 11_Lomography | cross-process curves, sat 1.25 | Redscale, Purple Chrome, X-Pro Green |
| 12_Kodak_Portra_Standard | warm gold highs, faded blacks | Faded, Sunny, Cool |
| 13_Elite_Chrome | vivid slide, cool-neutral | Warm Chrome, Vivid Nature, Cross Chrome |
| 14_Brooklyn | cool steel, muted warms | Concrete, Night Street, Warm Brick |
| 15_Hollywood | teal and orange, rolled highlights | Action Blockbuster, Drama Desat, Golden Epic |
| 16_Creatives | matte, indigo shadows, peach highs | Pastel Dream, Indie Teal, Magenta Mood |
| 17_Vintage_Fox | milky shadows, warm faded | 70s Sepia, Faded Polaroid, Rusty Orange |
| 18_Fast_Film | grit contrast, greenish lifted blacks | Pushed, Low Light Cool, Doc Neutral |
| 19_Dusk | -0.15 EV, blue to violet, peach skin | Blue Hour, Pink Dusk, Night Fall |
| 20_Portrait | skin-first soft look | Bright Clean, Warm Golden, Moody Portrait |
| 21_Lightroom_Aesthetic | bright matte pastel | Cream Beige, Clean White, Peach Pastel |
| 22_Dark_Aesthetic | -0.3 EV, faded, desat, warm skin | Dark Teal, Dark Brown, Noir |
| 23_Fujifilm_Simulations | 11 standalone sims | Provia, Velvia, Astia, Classic Chrome, Classic Negative, Eterna, Eterna Bleach Bypass, Pro Neg Hi, Nostalgic Neg, Reala Ace, Acros Mono |

## Improving a look (workflow)

1. Open `_Previews/<id>.png` and decide what is off (skin hue, too dark, greens, etc.).
2. Edit the recipe in `scripts/looks.mjs`. Change one op at a time.
3. Rebuild only that look: `node scripts/build-pack.mjs --out <pack> --only <id>`.
4. Re-check the preview and the console validation line.
5. When happy, rebuild everything and re-zip.

Common fixes:

| Symptom | Change |
|---|---|
| Skin too red | `HSL({ red: { h: 5 }, orange: { h: 2 } })` or lower `wb` temp |
| Skin too orange or flat | `HSL({ orange: { s: -0.05, l: 0.06 } })` |
| Blacks too milky | lower `MATTE` black, or add `LC([[0,0],[0.06,0.04],[0.5,0.5],[1,1]])` |
| Highlights clip | add `LC([[0,0],[0.8,0.8],[0.95,0.93],[1,0.97]])` |
| Variant looks same as Standard | increase its extra ops; the base `SAT` can flatten small tints |
| Gradient seam | reduce large `hsl` hue shifts or spread them over neighbouring bands |

## Variant strategy

Every look ships at least **Standard**, **Soft** (k 0.6, for bright or already-graded
footage), **Strong** (k 1.3), plus 2-3 flavours (warmer, cooler, faded, brighter, darker).

## .cube spec written

```
TITLE "Look - Variant"
# comments
LUT_3D_SIZE 33
DOMAIN_MIN 0.0 0.0 0.0
DOMAIN_MAX 1.0 1.0 1.0
r g b            <- red index changes fastest, then green, then blue
```

33 points is the Resolve standard for looks. Use 65 for mastering if file size allows
(about 8x larger).

## QA checklist (build-pack does 1-3)

1. All values finite and inside 0..1.
2. Grey-axis luma is monotonic (no tonal inversions).
3. Preview sheet per look (ColorChecker, skin swatches, grey ramp, hue sweep).
4. In Resolve: apply on a correctly exposed Rec.709 clip, check skin on the vectorscope
   skin-tone line, check the parade for clipped channels, check gradients for banding.
