---
name: davinci-resolve-master
description: Master-level DaVinci Resolve (Free & Studio) skill distilled from the 4,444-page official DaVinci Resolve Reference Manual. Covers Edit Page, Fusion Page (2D/3D/Shapes/Modifiers/Expressions/Lua .comp & .setting), Fairlight sound design & mixing, Color node architecture, Deliver, FCP7 XML / OTIO / AAF conforming, DCTL LUTs, and Python/Lua scripting.
---

# DaVinci Resolve Master Skill (4,444-Page Official Manual)

End-to-end engineering and creative mastery of **Blackmagic DaVinci Resolve 21** (Free & Studio), grounded in the official 4,444-page *DaVinci Resolve Reference Manual*.

---

## 1. Core Architecture Across All 7 Pages

| Page | Primary Role | Key Mastery Workflows |
|---|---|---|
| **Media** | Ingest, Sync, Metadata | Smart Bins, Clip Attributes, Audio/Video Waveform & Timecode Sync (`p.452`), XML/AAF/OTIO Conforming (`p.476–548`). |
| **Cut** | High-speed assembly | Source Tape, Dual Timeline, Sync Bin Multicam, Ripple Trimming (`p.654–812`). |
| **Edit** | Precision NLE & Motion | Three- and Four-Point Editing (`p.988`), Inspector Keyframes & Spline Curves, Speed Ramps / Optical Flow, Compound & Adjustment Clips (`p.813–1450`). |
| **Fusion** | Node-based Motion & VFX | 2D/3D Compositing (`ImagePlane3D`, `Camera3D`, `Merge3D`, `Renderer3D`), Shape Nodes (`sRectangle`, `sBSpline`, `sRender`), Spline Modifiers (`BezierSpline`, `StyledTextFollower`, `AnimCurves`), **Lua `.comp` / `.setting` generation** (`p.1450–3084`). |
| **Color** | Color Management & Grading | DaVinci YRGB Color Managed / ACEScct (`p.225`), Serial / Parallel / Layer Nodes (`p.3472`), Qualifiers, Power Windows, Resolve FX (`p.3085–3813`). |
| **Fairlight** | Sound Design & Mixing | Track/Bus Signal Path (`p.4011`), Subtractive EQ, Dynamics/Compressor/Limiter, Fairlight FX, Mix Automation (`p.3814–4175`). |
| **Deliver** | Mastering & Round-Trip | H.264/H.265/ProRes/DNxHR, DCP/IMF, FCP7 XML / AAF / OTIO Export (`p.4176–4252`). |

---

## 2. Programmatic Languages Used Inside DaVinci Resolve

1. **Fusion Lua (`.comp` & `.setting` Macros):**
   - Plain Lua tables defining `Composition { Tools = { ... } }` or `{ Tools = ordered() { GroupOperator { ... } } }`.
   - See [references/fusion_lua_and_macros.md](references/fusion_lua_and_macros.md) for exact Resolve 21 rules (`UseFrameFormatSettings = 1`, `MainOutput1` wiring, `Open Sans` safe font, `Path` absolute `{0.5, 0.5}` coordinates, Free-vs-Studio node list).
2. **FCP7 XML (`xmeml v4`) / FCPXML / OTIO / AAF:**
   - Timeline exchange & programmatic assembly. Every `<clipitem>` requires valid `<rate>`, `<timecode>`, and `<file><pathurl>...</pathurl></file>` metadata.
   - See [references/fcp7_xml_and_conforming.md](references/fcp7_xml_and_conforming.md).
3. **Fusion Simple Expressions & Frame Render Scripts:**
   - Single-line Lua expressions on any parameter (e.g. `time * 0.5`, `sin(time * 0.1) * 0.05 + 0.5`, `Text1.StyledText`).
4. **DCTL (DaVinci Color Transform Language, `.dctl`):**
   - C-like GPU shader language (`__DEVICE__ float3 transform(...)`) for custom LUTs and Resolve FX (`p.4421`).
5. **DaVinci Resolve Scripting API (Python 3 / Lua):**
   - External automation via `DaVinciResolveScript` (`resolve.GetProjectManager()`, `timeline.ImportIntoMediaPool()`, `fusion.GetCurrentComp()`).

---

## 3. Deep-Dive Reference Guides & Builders

- **Fusion Lua, `.comp`, `.setting` Macros & Modifiers:** [references/fusion_lua_and_macros.md](references/fusion_lua_and_macros.md)
- **FCP7 XML, OTIO & Timeline Conforming:** [references/fcp7_xml_and_conforming.md](references/fcp7_xml_and_conforming.md)
- **Fairlight Sound Design & Color Node Pipeline:** [references/fairlight_and_color_mastery.md](references/fairlight_and_color_mastery.md)
- **Programmatic Generator:** [scripts/resolve_lua_comp_builder.py](scripts/resolve_lua_comp_builder.py) — Generates valid Resolve 21 `.comp` compositions and FCP7 XML timelines.

---

## 4. Resolve 21.1+ Free Live Automation Pipeline (Lua + XML + `.comp` + `osascript`)

On **DaVinci Resolve 21.1+ Free**, external Python scripting and `.py` files in `Workspace → Scripts` are gated to Studio, while **`.lua` scripts**, **FCP7 XML**, **Fusion `.comp`/`.setting`**, and **`osascript`** remain fully supported:

1. **Native Lua Scripts (`Workspace → Scripts`):** Place `.lua` scripts in `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility/` (e.g., `Antigravity_Auto_Builder.lua`) to access `resolve:GetProjectManager()`, `project:GetMediaPool()`, and `mediaPool:ImportMedia(...)` natively inside Resolve Free.
2. **Deterministic Timeline Creation:** Import a valid `xmeml v4` FCP7 XML (`File → Import → Timeline…`) so clips are placed on `V1` before importing Fusion compositions.
3. **Fusion Composition Injection:** Switch to `Workspace → Switch to Page → Fusion` and run `File → Import → Fusion Composition…` (`osascript`) with `UseFrameFormatSettings = 1` and `Open Sans` fonts.
4. **Asset Format Guard:** Always convert WebP downloads to **8-bit RGBA PNG** or **baseline JPEG** before importing into Resolve (Resolve does not decode WebP).
