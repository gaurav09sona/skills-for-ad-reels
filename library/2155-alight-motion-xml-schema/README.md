# Alight Motion XML Schema — Reverse Engineering Reference

> **Comprehensive, community-grade documentation of Alight Motion's XML formats**
> for effects, shapes, scenes, shaders, and project files.

[![Status](https://img.shields.io/badge/status-active-brightgreen)]()
[![License](https://img.shields.io/badge/license-docs--MIT-blue)]()
[![App Version](https://img.shields.io/badge/Alight%20Motion-5.0.273.1028425-orange)]()

## 🎯 What this repo is

This repository documents the **XML file formats** used internally by
**Alight Motion** (Android package: `com.alightcreative.motion`, version
`5.0.273.1028425`, versionCode `1028425`).

It is the result of a **static reverse-engineering pass** of the publicly
distributed Play Store APK using `apktool` and `jadx`. The goal is to enable
**interoperability** — letting external tooling (AI generators, editors,
converters, project validators) read and produce Alight Motion-compatible
XML files without needing the app itself.

## 🚫 What this repo is NOT

- ❌ No APK modding, patching, or redistribution
- ❌ No bypass of any paywall, DRM, or license check
- ❌ No re-hosting of Alight Motion's proprietary shaders, code, or assets
  (only **schema-level excerpts** are quoted under fair-use for documentation)
- ❌ No deobfuscated source code of the app itself — only **XML format
  descriptions** and **illustrative snippets**

If you want to *use* Alight Motion, buy it from the Play Store.
If you want to *generate* Alight Motion XML from your own tooling, this repo
is for you.

## 📊 Findings at a glance

| Asset type | Count | Format |
|------------|-------|--------|
| Effect definitions | 315 | `<effect>` XML with `<params>`, `<shader>` |
| Shape definitions | 20 | `<shape>` XML with `<params>`, `<handle>`, `<script>` |
| Preset packs | 13 | `<scene>` XML — full project files |
| GLSL shaders (shared) | 26 | `.frag` / `.vert` in `assets/shaders/` |
| Blend modes | 29 | All extracted from `BlendingMode.java` |
| Easing classes | 9 | `CubicBezier`, `Bounce`, `Elastic`, etc. |
| Effect categories | 12 | blur, color, distort, procedural, 3d, transform, drawing, matte, opacity, repeat, text, other |

## 📦 Repository layout

```
alight-motion-xml-schema/
├── docs/                     # Schema documentation (start here)
│   ├── 01-effect-xml.md         # <effect> definition format
│   ├── 02-shape-xml.md          # <shape> definition format
│   ├── 03-scene-project-xml.md  # <scene> project/preset format
│   ├── 04-param-types.md        # All <param> element types
│   ├── 05-keyframes-easing.md   # <kf>, easings, cubicBezier
│   ├── 06-shaders-glsl.md       # Shader uniforms & conventions
│   ├── 07-blend-modes.md        # Blend mode constants
│   ├── 08-effect-categories.md  # Effect taxonomy
│   ├── 09-app-internals.md      # Java parser internals (jadx)
│   └── 10-asset-pipeline.md     # How AM loads/caches XML
├── examples/                 # Annotated sample XMLs
│   ├── effects/                 # Custom effect examples
│   ├── shapes/                  # Custom shape examples
│   └── scenes/                  # Scene/project examples
├── catalog/                  # Full catalogs (auto-generated)
│   ├── effects.md               # All 315 effects
│   ├── shapes.md                # All 20 shapes
│   └── presets.md               # All 13 preset packs
├── schemas/                  # XSD schema definitions
│   ├── effect.xsd
│   ├── shape.xsd
│   └── scene.xsd
├── reference/                # Quick-lookup tables
│   ├── param-types.md
│   ├── blend-modes.md
│   ├── easing-types.md
│   ├── shader-uniforms.md
│   └── string-references.md
└── tools/                    # Helper scripts
    ├── validate_xml.py         # Validate XML against schema
    ├── generate_effect.py      # Generate scene XML from JSON spec
    ├── catalog_builder.py      # Rebuild catalog from APK
    └── README.md
```

## 🚀 Quick start

### If you just want to generate an Alight Motion XML

1. **Read** [`docs/03-scene-project-xml.md`](docs/03-scene-project-xml.md) —
   this is the format AM actually exports/imports as a project file.
2. **Skim** [`docs/01-effect-xml.md`](docs/01-effect-xml.md) — only needed if
   you're authoring a brand-new *effect* (rare; most users compose existing
   effects inside a scene).
3. **Copy** a template from [`examples/scenes/`](examples/scenes/) and modify.
4. **Validate** with `python tools/validate_xml.py your-file.xml`.

### If you're building an AI-driven generator

1. Feed [`docs/03-scene-project-xml.md`](docs/03-scene-project-xml.md) and
   [`reference/param-types.md`](reference/param-types.md) to your LLM as
   system context.
2. Use [`examples/scenes/scene-spec.json`](examples/scenes/scene-spec.json)
   as a structured intermediate format.
3. Run `python tools/generate_effect.py --spec spec.json --out out.xml` to
   convert the spec to AM XML.
4. Validate with `python tools/validate_xml.py out.xml`.

### If you're researching AM internals

1. Start with [`docs/09-app-internals.md`](docs/09-app-internals.md) for
   the Java class hierarchy.
2. Cross-reference with [`catalog/effects.md`](catalog/effects.md) for
   the actual XML manifestations.

## 🧬 Reverse-engineering methodology

| Step | Tool | Output |
|------|------|--------|
| 1 | `apktool d` | `AndroidManifest.xml`, `assets/`, `res/`, `smali/` |
| 2 | `jadx` | Java sources for parser logic |
| 3 | Manual XML inventory | 315 effect XMLs, 20 shapes, 13 presets cataloged |
| 4 | Tag/attribute frequency analysis | Schema inferred from real samples |
| 5 | Java parser reading | Confirms semantics of each XML element |
| 6 | XSD synthesis | Machine-validatable schema |

The APK analyzed was downloaded directly from the Google Play Store
(not modded) and is **not redistributed** here. Only schema-level
descriptions and short illustrative excerpts are committed.

## ⚖️ Legal

- **Alight Motion** is a trademark of **Alight Creative, Inc.**
- This project is an **independent interoperability reference** and is not
  affiliated with or endorsed by Alight Creative.
- Reverse engineering for interoperability is generally permitted under
  17 U.S.C. §1201(f) and similar laws in other jurisdictions.
- All trademarks belong to their respective owners.
- The documentation in this repo is released under **MIT** (see `LICENSE`).
  Where short XML excerpts from the APK appear, they are quoted for
  documentation purposes only.

## 🤝 Contributing

Contributions are welcome — especially:
- More example XMLs (especially minimal reproducible projects)
- XSD refinements
- Parser-internals notes from jadx
- Validator improvements

Open an issue first to discuss scope.

---

**Built for tooling authors, by tooling authors.**
