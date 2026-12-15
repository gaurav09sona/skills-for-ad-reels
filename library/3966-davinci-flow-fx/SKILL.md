---
name: davinci-flow-fx
description: >-
  DaVinci Resolve 20 Flow-style editing, transitions, and Fusion effects guide
  based on sauc3_75's Flow Effects and Transitions tutorial. Use whenever the
  user invokes /davinci-flow-fx or asks how to build Flow timeline settings,
  Optical Flow speed ramps, directional swipe/blur/erode/brightness/wipe/flash
  transitions, or scanlines/pop-glitch/jitter-bar/soft-edge-mask effects in
  DaVinci Resolve.
---

# DaVinci Resolve 20 — Flow Effects & Transitions

Actionable runbook for building **Flow-style edits** in **DaVinci Resolve 20** (from `sauc3_75` — *FLOW Effects and Transitions For Beginners*).

When the user invokes `/davinci-flow-fx`:
- If they ask for a specific transition or effect, jump straight to that section with exact node names, parameters, and spline shapes.
- If they are starting a new Flow edit, walk them through **1. Project & Speed Ramp Setup** first, then help them pick and layer **2. Transitions** and **3. Effects**.

---

## 1. Basics: Timeline, Optical Flow & Speed Ramps

### Project Settings
1. Open **Project Settings** (`Shift + 9`) → **Master Settings** → **Timeline Format**.
2. Set **Timeline resolution** to `Custom`: **`1440 x 1080`** (4:3 Flow aspect ratio).
3. Set **Timeline frame rate** and **Playback frame rate** to **`24 fps`** (recommended range: `22–24 fps`).

### Smooth Retime Interpolation (Per Clip)
In the **Edit** page **Inspector** → **Retime and Scaling**:
- **Retime Process**: `Optical Flow`
- **Motion Estimation**: `Enhanced Better`

### Flow Speed Ramp (`Fast → Slow → Fast`)
1. Right-click clip → **Retime Controls** (`Cmd/Ctrl + R`).
2. Add speed points so the clip enters fast, slows down for the focal moment, and speeds up into the outgoing cut.
3. Open the clip's **Keyframe Editor** (diamond/curve icon on the Edit page), expand it full-screen, and show **Retime Speed**.
4. Select both speed-change keyframes, click the **Ease/Smooth** curve button, and pull the bezier handles inward to create a smooth S-curve dip.

---

## 2. Flow Transitions

### #1 — Directional Swipe Transition (+ Motion Blur)
Use two ~10-frame **Adjustment Clips** (one at the end of Clip A, one at the start of Clip B):

1. **Outgoing Adjustment Clip (~10 frames, end of Clip A)** → Open in **Fusion**:
   - Add `Transform` (`XF`).
   - On the **start/middle frame** (5 frames before the cut): keyframe defaults (`Center: 0.5, 0.5`, `Pivot: 0.5, 0.5`, `Size: 1.0`).
   - On the **last frame** (at the cut):
     - `Center X`: `0.25` (or `0.75` for opposite direction)
     - `Size`: `1.1`
     - `Pivot X`: `0.1`
     - `Edges`: **`Mirror`** (prevents black borders)
   - **Spline Editor**:
     - `Size`: select keyframes → press `S` (smooth).
     - `Pivot` & `Center` (`Displacement`): press `S`, then pull handles into a steep **ease-in** curve accelerating into the cut.
   - `Transform` → **Settings** tab → enable **Motion Blur**.

2. **Incoming Adjustment Clip (~10 frames, start of Clip B)** → Open in **Fusion**:
   - Add `Transform` (`XF`).
   - On the **first frame** (at the cut):
     - `Center X`: `0.75`
     - `Size`: `1.3`
     - `Pivot X`: `0.1`
     - `Edges`: **`Mirror`**
   - **5 frames forward**: keyframe defaults (`Center: 0.5, 0.5`, `Size: 1.0`, `Pivot: 0.5, 0.5`).
   - **Spline Editor**: `S` on `Size`, and steep **ease-out** curve on `Pivot` & `Center`.
   - Enable **Motion Blur** in `Transform` → **Settings**.

3. **1-Frame Directional Blur Bridge** (optional polish):
   - Place a **1-frame Adjustment Clip** over the cut (duplicate onto the adjacent frame if needed).
   - Fusion: add `DirectionalBlur` → `Type: Linear`, `Length: 0.5 – 0.6` (e.g. `0.54`), match `Angle` to swipe direction, and optionally add a subtle `Glow`.

---

### #2 — 1-Frame Blur + Erode/Dilate Bridge (Simple Cut Transition)
For a fast, clean transition without a swipe:
1. Place a **1-frame Adjustment Clip** over the cut.
2. Fusion node chain: `MediaIn1` → `DirectionalBlur` → `ErodeDilate` → `MediaOut1`.
   - `DirectionalBlur`: `Length` ~`0.55`.
   - `ErodeDilate`: increase `Amount` slightly (e.g. `0.008–0.015`) to thicken/smear highlights.
   - Optional: add `Glow` after `ErodeDilate`.

---

### #3 — Brightness & Contrast Dip Transition
Best for bright or midtone clips (avoid already-dark clips):
1. Place an **Adjustment Clip** spanning across the cut between Clip A and Clip B.
2. Fusion: add `BrightnessContrast` (`BC`).
3. Keyframe `Low` at 3 points:
   - Start of adjustment clip: `Low = 0.0`
   - Middle (at the cut): `Low = 0.4`
   - End of adjustment clip: `Low = 0.0`
4. **Spline Editor**: select keyframes, press `S`, and pull handles inward to form a sharp bell peak at the cut.
5. Optional: stack the 1-frame `DirectionalBlur` Adjustment Clip on V3 at the cut.

---

### #4 — Masked Soft-Edge Rectangle Wipe
1. Place an **Adjustment Clip** over the transition area.
2. Fusion node chain: `Background` (masked by `Rectangle`) → `MediaOut1`.
3. Configure `Rectangle`:
   - Increase `Height` to cover the full frame; narrow `Width` into a thin bar.
   - Tilt `Angle` slightly (e.g. `-10°` to `-15°`) and increase `Height` if corners clip.
   - Increase `Soft Edge` for a smooth feathered wipe.
4. Keyframe `Center X` across 3 points (off-screen → center at cut → off-screen opposite side) and smooth in **Spline Editor** (`S`).

---

### #5 — Solid Color Flash + Split-Frame Crop Pop
1. **Flash**: Place **Effects → Generators → Solid Color** (white or black, 1–3 frames) on V2 at the cut.
2. **Split-Frame Crop Pop**:
   - Duplicate 1 frame of the incoming clip onto V2 right after/over the flash.
   - In **Edit Inspector**: `Crop Right` (e.g. `0.5`) on V2, or `Zoom` in and shift `Position X/Y` so a cropped/zoomed slice pops in for 1–2 frames before the full frame resumes.

---

## 3. Flow Effects

### #1 — Animated Vertical Scanlines
1. Place an **Adjustment Clip** over the target clip.
2. Fusion: add `ScanLines`.
   - Set `Line Angle`: **`90`** (vertical bars).
   - `Composite Type`: `Overlay`.
   - Keyframe `Line Frequency` and `Line Width`:
     - Start: `Line Frequency = 1.16`, `Line Width = 0.56`
     - End: `Line Frequency = 1.0`, `Line Width = 0.5`
   - **Spline Editor**: smooth (`S`) the keyframes.
3. On the **Edit** page, drag the Adjustment Clip's top-right **opacity fade handle** to fade the scanlines out smoothly.

---

### #2 — Pop Glitch (Polygon Subject Cutout Zoom)
1. Cut/duplicate **1 frame** of your clip onto V2 (repeat at 1–2 additional beats if desired).
2. Open the V2 frame in **Fusion**:
   - Add a `Polygon` mask connected to `MediaIn1`.
   - Temporarily **disable** the `Polygon` node so you can see the full image.
   - Roughly trace around the main subject, then **re-enable** `Polygon`.
3. Back on the **Edit** page, increase `Zoom` (e.g. `1.15–1.3x`) on the V2 cutout frame so the subject pops forward over the background for a single frame.

---

### #3 — Animated Jitter Bar (Equalizer / Waveform Overlay)
1. Drag an **Effects → Fusion Composition** onto V2 for the duration of the clip.
2. Open in **Fusion** and build this exact Shape node chain:
   `sRectangle` → `sGrid` → `sJitter` → `sMerge` → `sRender` → `MediaOut1`
3. Configure nodes:
   - **`sRectangle`**: `Width = 0.002`, `Height = 0.02`.
   - **`sGrid`**: `Cells X = 30`, `Cells Y = 1`; tighten `Offset X` so the bars sit close together in a horizontal row.
   - **`sJitter`**:
     - `Jitter Mode`: **`Random`** (required—`Fixed` will not animate).
     - `Random Seed`: e.g. `2580`.
     - Adjust `Shape X Offset`, `Shape Y Offset`, and `Shape Y Size` for lively vertical bar jitter.
4. On the **Edit** page, position (`Position Y`) near the bottom of the frame and scale to taste.

---

### #4 — Soft-Edge Subject Isolation Flash & Dynamic Crop
- **Soft-Edge Subject Isolation**: Duplicate 1 frame onto V2, mask the focal subject with `Polygon` in Fusion, and raise `Soft Edge` so only the glowing/feathered subject flashes over a dark/blank background (pairs well with a 1-frame white flash).
- **Dynamic Crop**: On a short segment of a static shot, keyframe or cut in `Cropping` (`Crop Left` / `Crop Right`) to create a quick framing pulse so the clip never feels stale.
