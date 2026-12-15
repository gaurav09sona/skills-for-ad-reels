# Fusion Lua (`.comp` & `.setting`), Modifiers & Free-vs-Studio Rules

Distilled from *DaVinci Resolve Reference Manual* (`p.1450–3084`) and verified against **DaVinci Resolve 21**.

---

## 1. Critical Rules for Resolve 21 `.comp` & `.setting` Files

1. **Always set `UseFrameFormatSettings = Input { Value = 1, }`** on `Background`, `TextPlus`, and `Renderer3D` nodes so they automatically match the user's active timeline resolution (e.g., `1920x1080` or `3840x2160`) instead of causing resolution mismatches or black frames.
2. **Use Bundled Fonts Only (`"Open Sans"`):** Unless you verify the exact font family string registered in Fusion, use `Font = Input { Value = "Open Sans" }, Style = Input { Value = "Bold" }` (bundled with DaVinci Resolve). An unregistered font turns `TextPlus` **red** and breaks the entire downstream chain to `MediaOut1`.
3. **`GroupOperator` / `MacroOperator` Output Port is `MainOutput1`:**
   - Inside a `.comp`, when wiring a `Merge` node to a `GroupOperator` (like `LetterSlideUpFadeBounce`), set `Source = "MainOutput1"` (NOT `"Output"`).
4. **`Path` Coordinates are Absolute (`{0.5, 0.5}` = Center):**
   - `PolyPath` points `{ X = 0, Y = 0 }` sit at the **bottom-left corner** of the frame, not relative to center! Always center around `{ X = 0.5, Y = 0.5 }`.
5. **Importing `.comp` Requires an Active Clip:**
   - `File → Import → Fusion Composition...` imports a `.comp` onto a selected **Fusion Composition** (or clip) on the Edit Page timeline. It will error with *"Not a valid clip for importing composition"* if the Media Pool/Timeline is empty.
6. **Macros Directory (macOS):**
   - `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Macros/`

---

## 2. Fusion Spline & Modifier Reference (`p.3041–3068`)

- **Bézier Spline (`BezierSpline`):** Select keyframes → `S` (Smooth) → hold `T` for Ease In / Ease Out dials (SaaS UI snap standard: **Ease In `85–88`**, **Ease Out `12–15`**).
- **B-Spline & Cubic Spline:** Smooth organic camera arcs without sharp velocity corners.
- **Fairlight Animator (`p.3060`):** Drives any Fusion parameter directly from timeline audio amplitude/frequency bands.
- **Simple Expressions:** `sin(time * 2 * pi * freq / 60) * amp + base` for continuous micro-wiggle or hover.

---

## 3. 100% Free-Version Safe vs. Studio-Only Nodes

- **Always Safe in Free:** `Background`, `FastNoise`, `TextPlus`, `Transform`, `Merge`, `Dissolve`, `RectangleMask`, `EllipseMask`, `PolygonMask`, `BSplineMask`, `Blur`, `DirectionalBlur`, `SoftGlow`, `Glow`, `Displace`, `Filter` (`Sobel`), `Shadow`, `ColorCorrector`, `ColorCurves`, `ChannelBooleans`, `Trails`, `sRectangle`, `sEllipse`, `sTransform`, `sRender`, `ImagePlane3D`, `Shape3D`, `Camera3D`, `Merge3D`, `Renderer3D`, `PointLight`, `SpotLight`, `MediaIn`, `MediaOut`.
- **Avoid in Free Macros (Studio-Only / Gated):** `FilmGrain` (some versions), `MagicMask`, `DepthMap`, `Relight`, `CameraTracker3D`, `PlanarTracker` (certain modes), `OpticalFlow` (Speed Warp), `FaceRefinement`.
