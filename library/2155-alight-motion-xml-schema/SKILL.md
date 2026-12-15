# SKILL.md — Creating Mistake-Free Alight Motion XML

> **Purpose**: This is the canonical process document for generating
> Alight Motion XML files (scenes, effects, shapes) that **parse cleanly**,
> **render correctly**, and **match the app's stylistic conventions**.
>
> Read this end-to-end before generating any XML. Every rule here was
> derived from the reverse-engineering pass documented in `docs/`.

---

## 0. Mental model

Alight Motion's XML format is **three nested schemas**:

```
scene.xml  (project file — what users import/export)
  └─ references → effect.xml  (definitions in assets/effects/)
  └─ references → shape.xml   (definitions in assets/shapes/)
```

You almost always generate **`<scene>` XML**. Generating custom
`<effect>` or `<shape>` definitions is rare and should only be done
when no built-in option fits.

**Rule 0.1**: Default to `<scene>` XML. Compose built-in effects and
shapes; do not author new effect/shape definitions unless absolutely
necessary.

---

## 1. Pre-flight checklist (BEFORE writing any XML)

Before generating, you MUST have answers to all of these:

### 1.1 Project parameters
- [ ] **Canvas dimensions** (e.g. 1080×1920 for vertical, 1920×1080 for horizontal, 1080×1080 for square)
- [ ] **Export dimensions** (often same as canvas; can differ)
- [ ] **FPS** (30 is safe; 24 for cinematic; 60 for ultra-smooth)
- [ ] **Total duration in ms** (1 second = 1000ms)
- [ ] **Background color** (`#AARRGGBB` format, alpha-first)

### 1.2 Content parameters
- [ ] **List of layers** in z-order (background first, foreground last)
- [ ] **For each layer**: type (shape/text/etc.), start/end time, fill, position
- [ ] **For each animated property**: list of keyframes with easing
- [ ] **For text**: literal content, font, size, wrap width, alignment
- [ ] **For shapes**: which built-in shape (`.rect`, `.circle`, `.star`, etc.)

### 1.3 Style parameters
- [ ] **Color palette** (3–5 colors max, all in `#AARRGGBB` format)
- [ ] **Typography** (one font family, 2–3 sizes max)
- [ ] **Easing style** (one consistent easing family throughout)
- [ ] **Animation density** (how many simultaneous animations)

**If any of these is unknown, stop and ask.** Generating XML without
these answers produces garbage.

---

## 2. Hard rules (NEVER violate these)

### 2.1 XML well-formedness

- ✅ Always start with `<?xml version='1.0' encoding='UTF-8' ?>` (single quotes are AM's convention)
- ✅ Every opening tag must have a matching close tag
- ✅ All attribute values must be quoted (single OR double quotes work)
- ✅ Use `&amp;` for `&` in attribute values (e.g. `font="googlefonts?name=Roboto&amp;weight=400"`)
- ✅ Use `&lt;` `&gt;` for `<` `>` inside CDATA if needed (rare)
- ❌ Never use bare `&` in attributes or text
- ❌ Never leave trailing content after the root close tag

### 2.2 Color format — `#AARRGGBB` (alpha FIRST)

This is the #1 mistake newcomers make. Alight Motion uses **alpha-first**,
opposite to CSS's `#RRGGBBAA`.

| Wrong (CSS-style) | Right (AM-style) | Meaning |
|--------------------|------------------|---------|
| `#FF8800FF` | `#FFFF8800` | Opaque orange |
| `#FFFFFF80` | `#80FFFFFF` | 50% transparent white |
| `#000000FF` | `#FF000000` | Opaque black |

**Rule 2.2.1**: Every color in your XML MUST be 8 hex digits, alpha-first.
**Rule 2.2.2**: Use UPPERCASE hex (`#FFFF8800`), not lowercase.
**Rule 2.2.3**: When in doubt, fully opaque = `FF` prefix.

### 2.3 Keyframe rules

- ✅ `t` values must be **strictly increasing** within a single `<property>`
- ✅ First keyframe should be `t="0.000000"`, last should be `t="1.000000"`
- ✅ `t` is **normalized** to the layer's `startTime`–`endTime` window
- ✅ Use 6 decimal places for `t` and `v` (AM convention)
- ❌ Never have two keyframes with the same `t`
- ❌ Never have `t` outside `[0.0, 1.0]`
- ❌ Never mix `value="..."` attribute AND `<kf>` children on the same `<property>`
- ❌ Never leave a `<property>` empty (no value, no kf)

### 2.4 Layer timing rules

- ✅ `startTime` and `endTime` are integers in **milliseconds**
- ✅ `startTime < endTime` (always strictly less)
- ✅ For the whole scene: total span ≤ scene `totalTime`
- ❌ Never have `startTime >= endTime`
- ❌ Never have layer timing extend beyond scene `totalTime`

### 2.5 Scene element ordering

The `<scene>` element must contain children in this order:
1. `<media>` elements first (if any)
2. `<bookmark>` elements next (if any)
3. Layer elements (`<shape>`, `<text>`, `<drawing>`, `<color>`, `<group>`, `<audio>`, `<camera>`, `<null>`) in any order

Within a layer, the order is:
1. `<transform>` (optional, first)
2. `<fillColor>` / `<fillImage>` / `<gradient>` (one of, based on `fillType`)
3. `<blendMode>` (optional)
4. `<content>` (text layers only)
5. `<path>` (optional shape override)
6. `<property>` and `<effect>` elements (any order, any number)

### 2.6 Shape reference rule

- ✅ Shape layers use `s=".shapeName"` (e.g. `s=".rect"`, `s=".circle"`)
- ✅ The short name maps to `com.alightcreative.shapes.<name>`
- ✅ Use only shapes from the catalog: see `catalog/shapes.md`
- ❌ Never invent a shape short-name not in the catalog
- ❌ Never use the full ID in `s` (use `.rect`, not `com.alightcreative.shapes.rect`)

### 2.7 Effect reference rule

- ✅ Effect applications use `<effect id="com.alightcreative.effects.<name>">`
- ✅ Use the full reverse-DNS ID (not a short form)
- ✅ Use only effects from the catalog: see `catalog/effects.md`
- ❌ Never invent an effect ID not in the catalog
- ❌ Never use a `<property name="...">` that doesn't exist on the referenced effect (consult `catalog/effects.md` for valid param names per effect)

### 2.8 Property type rules

When applying a value to a property inside `<effect>` or as a shape
`<property>`, the `type` attribute must match what the effect/shape
definition declares. Use this table:

| Effect/shape param element | `<property type="...">` |
|----------------------------|------------------------|
| `<spinner>` | `float` |
| `<slider>` | `float` (or `int` if `type="integer"` in def) |
| `<switch>` | `bool` (value `0` or `1`) |
| `<point>` | `vec2` |
| `<color>` | `color` (value `#AARRGGBB`) |
| `<selector>` | `float` (the chosen int value as float) |
| `<int>` | `int` |

For scene-level transform properties:
- `<location>` → `vec2`
- `<scale>` → `vec2`
- `<rotation>` → `float`
- `<opacity>` → `float`

---

## 3. Process for generating a scene XML

Follow these steps **in order**. Do not skip ahead.

### Step 1 — Lock the brief

Write down (literally, in a comment at the top of the file):
- Title
- Canvas W×H
- FPS
- Total duration
- Background color
- List of layers with one-line description each

### Step 2 — Pick the palette

Choose 3–5 colors. Convert each to `#AARRGGBB`:
- Solid color → prefix `FF`
- 50% transparent → prefix `80`
- 25% transparent → prefix `40`

Write them down as constants you'll reference.

### Step 3 — Pick the easing family

For consistency, choose ONE easing for primary motion and ONE for
secondary motion. Examples:

| Style | Primary easing | Secondary easing |
|-------|---------------|------------------|
| Apple (smooth, slow) | `cubicBezier 0.42 0.0 0.58 1.0` (ease-in-out) | `cubicBezier 0.0 0.0 0.58 1.0` (ease-out) |
| Energetic | `cubicBezier 0.34 1.56 0.64 1.0` (overshoot) | `cubicBezier 0.42 0.0 0.58 1.0` |
| Snappy UI | `cubicBezier 0.0 0.0 0.2 1.0` (decel) | `cubicBezier 0.4 0.0 1.0 1.0` (accel) |
| Cinematic | `cubicBezier 0.25 0.1 0.25 1.0` (gentle) | `cubicBezier 0.25 0.1 0.25 1.0` |

**Rule 3.1**: Do not mix easings randomly. Pick a family and stick to it.

### Step 4 — Storyboard the timeline

Draw a horizontal timeline (on paper or in a comment). Mark:
- Each layer's `[startTime, endTime]` window
- Key transitions (where animations start/end)
- Overlaps where multiple layers are visible

**Rule 4.1**: Every visible transition should have a keyframe at `t=0.0`
and `t=1.0` of its own beat (not the whole scene).

**Rule 4.2**: For 20s scenes, plan 4–6 "beats" of 3–5s each. Don't try
to cram 20 beats into 20s — viewers can't follow that.

### Step 5 — Compute normalized keyframe times

For each animated property, convert real-time ms to normalized `t`:

```
t = (desired_ms - layer_startTime) / (layer_endTime - layer_startTime)
```

Example: layer window is 0–10000ms. You want a keyframe at 3000ms:
```
t = (3000 - 0) / (10000 - 0) = 0.300000
```

**Rule 5.1**: Always compute `t` to 6 decimal places.
**Rule 5.2**: Double-check your arithmetic — wrong `t` values are the
most common silent bug.

### Step 6 — Verify canvas positioning

For each layer, compute its on-canvas position:
- `<location value="x,y">` is the center of the layer
- For text: `wrapWidth` must be ≤ `canvas_width - 2*margin` (use margin ≥ 80px)
- For shapes: size must keep the shape fully on-canvas

For 1080×1920 vertical canvas:
- Horizontal center: `x = 540`
- Vertical center: `y = 960`
- Safe zone: `x ∈ [80, 1000]`, `y ∈ [80, 1840]`

**Rule 6.1**: No layer may extend beyond canvas bounds.
**Rule 6.2**: No two text layers may visually overlap at any time.

### Step 7 — Write the XML

Use this skeleton:

```xml
<?xml version='1.0' encoding='UTF-8' ?>
<scene title="TITLE"
       width="W" height="H"
       exportWidth="W" exportHeight="H"
       bgcolor="#AARRGGBB"
       totalTime="DURATION_MS"
       fps="FPS"
       modifiedTime="1700000000000"
       amver="106"
       ffver="101"
       am="com.alightcreative.motion/5.0.0"
       amplatform="android">

  <!-- Layer 1: background -->
  <shape id="1" label="..." startTime="0" endTime="DURATION" fillType="color" s=".rect">
    <transform>
      <location value="CENTER_X,CENTER_Y" />
      <scale value="1.000000,1.000000" />
    </transform>
    <fillColor value="#AARRGGBB" />
    <property name="size" type="vec2" value="W.000000,H.000000" />
  </shape>

  <!-- More layers... -->

</scene>
```

### Step 8 — Self-review

Before validating, re-read your XML and check:
- [ ] All colors are 8-hex-digit `#AARRGGBB` (uppercase)
- [ ] All keyframe `t` values are strictly increasing within each property
- [ ] All `startTime < endTime`
- [ ] All `<effect id="...">` references exist in `catalog/effects.md`
- [ ] All `s=".xxx"` references exist in `catalog/shapes.md`
- [ ] All shape `<property name="...">` exist on the referenced shape (check `catalog/shapes.md`)
- [ ] All effect `<property name="...">` exist on the referenced effect (check `catalog/effects.md`)
- [ ] No text layer extends beyond canvas
- [ ] No two text layers overlap in time AND space

### Step 9 — Validate

Run the validator:
```bash
python tools/validate_xml.py --type=scene your-file.xml
```

Fix ALL errors before delivering. Warnings can be reviewed case-by-case.

### Step 10 — Sanity-check values

Manually verify (the validator can't check these):
- [ ] Colors look right (not accidentally inverted)
- [ ] Easings produce the intended motion (test in AM)
- [ ] Timing feels right (no awkward pauses, no rushed beats)
- [ ] Total duration matches the brief

---

## 4. Style guide — Apple-like elegance

When the brief calls for "smooth, rich, elegant" (Apple-style), follow
these constraints strictly.

### 4.1 Color palette (banned: neon, bright saturated colors)

**Banned colors:**
- ❌ Pure RGB primaries (`#FFFF0000` red, `#FF00FF00` green, `#FF0000FF` blue)
- ❌ Neon hues (`#FF39FF14` radioactive green, `#FFFF00FF` magenta, etc.)
- ❌ Saturated rainbow gradients
- ❌ CMYK primaries (`#FFFF00CC`, `#FF00FFFF`, etc.)

**Approved palette (Apple-style):**
| Role | Color | Hex |
|------|-------|-----|
| Deep background | Space gray | `#FF1D1D1F` |
| Soft background | Cloud white | `#FFF5F5F7` |
| Primary text (on dark) | White | `#FFFFFFFF` |
| Primary text (on light) | Black | `#FF000000` |
| Secondary text | Apple gray | `#FF86868B` |
| Tertiary text | Light gray | `#FFD2D2D7` |
| Subtle accent | Apple blue (use sparingly) | `#FF0071E3` |
| Soft silver gradient start | Silver light | `#FFE8E8ED` |
| Soft silver gradient end | Silver dark | `#FF86868B` |

**Rule 4.1.1**: Maximum 4 distinct colors per scene.
**Rule 4.1.2**: No gradient may use neon or saturated endpoints.
**Rule 4.1.3**: Background and primary text must have ≥7:1 contrast ratio.

### 4.2 Typography

- Use **Roboto** or **Inter** from Google Fonts (closest free SF Pro equivalent)
- Specify as: `font="googlefonts?name=Roboto&amp;weight=300"` (light) or `weight=400` (regular)
- Sizes: 48–96px for primary, 32–48px for secondary, 24–32px for tertiary
- Alignment: `center` for hero text, `left` for body, `right` rare
- Wrap width: leave ≥80px margin on each side

**Rule 4.2.1**: One font family per scene.
**Rule 4.2.2**: Maximum 3 distinct font sizes per scene.

### 4.3 Motion

- **Slow in, slow out**: use `cubicBezier 0.42 0.0 0.58 1.0` for primary motion
- **Decel for entrances**: `cubicBezier 0.0 0.0 0.2 1.0`
- **Accel for exits**: `cubicBezier 0.4 0.0 1.0 1.0`
- **No bouncy/elastic easings** (they feel cheap; not Apple-like)
- **No back-overshoot** easings

**Rule 4.3.1**: Animation duration ≥ 400ms (nothing feels snappy)
**Rule 4.3.2**: Animation duration ≤ 3000ms (nothing feels sluggish)
**Rule 4.3.3**: Hold keyframes for ≥ 500ms between transitions

### 4.4 Composition

- **Negative space**: 30–50% of canvas should be empty
- **Single focal point**: one element draws the eye at a time
- **Layer count**: ≤ 6 visible at any moment
- **Effect count**: ≤ 2 per layer (transform + maybe one visual effect)

### 4.5 Pacing (for a 20s Apple-style intro)

| Beat | Time | Content |
|------|------|---------|
| 1 | 0–3s | Fade in background, single subtle element appears |
| 2 | 3–7s | Primary shape grows, first text appears |
| 3 | 7–11s | Text changes (fade out → fade in) |
| 4 | 11–15s | Text changes again |
| 5 | 15–20s | Final reveal, slow fade out |

**Rule 4.5.1**: Each beat is 3–5 seconds. No beat < 2s or > 6s.
**Rule 4.5.2**: Cross-fades between text layers take 400–600ms.
**Rule 4.5.3**: Holds (static moments) take ≥ 800ms.

---

## 5. Common pitfalls (and how to avoid them)

### Pitfall 5.1 — Color format inverted

**Symptom**: Colors look wrong (e.g. supposed orange looks blue).

**Cause**: Used `#RRGGBBAA` (CSS-style) instead of `#AARRGGBB`.

**Fix**: Always prefix with 2-digit alpha. Uppercase.

### Pitfall 5.2 — Keyframe time not normalized

**Symptom**: Animation happens at wrong time or doesn't happen at all.

**Cause**: Used absolute ms instead of normalized 0–1 `t` values.

**Fix**: Compute `t = (desired_ms - startTime) / (endTime - startTime)`.

### Pitfall 5.3 — Text overflows canvas

**Symptom**: Text gets cut off at edges.

**Cause**: `wrapWidth` too large, or `location.x` too close to edge.

**Fix**: For 1080-wide canvas, `wrapWidth ≤ 920`, `location.x ∈ [80, 1000]`.

### Pitfall 5.4 — Text layers overlap

**Symptom**: Two texts visible at same position, hard to read.

**Cause**: Two text layers with overlapping time windows AND overlapping positions.

**Fix**: Either stagger timing (no time overlap) OR offset positions (no spatial overlap).

### Pitfall 5.5 — Effect param name wrong

**Symptom**: Effect doesn't apply the value you set; uses default instead.

**Cause**: `<property name="...">` doesn't match the effect's declared param `id`.

**Fix**: Look up the effect in `catalog/effects.md` and use the exact param `id`.

### Pitfall 5.6 — Wrong property type

**Symptom**: Property ignored or value parsed wrong.

**Cause**: `<property type="...">` doesn't match what the effect expects.

**Fix**: Use the type table in §2.8.

### Pitfall 5.7 — Missing first/last keyframe

**Symptom**: Animation jumps at start or end of layer.

**Cause**: First kf `t > 0.0` or last kf `t < 1.0`.

**Fix**: Always include `t="0.000000"` and `t="1.000000"` keyframes.

### Pitfall 5.8 — Unescaped `&` in font

**Symptom**: XML parse error.

**Cause**: Used `font="googlefonts?name=Roboto&weight=400"` instead of `&amp;`.

**Fix**: Always escape `&` as `&amp;` in attribute values.

### Pitfall 5.9 — Shape size zero

**Symptom**: Shape invisible.

**Cause**: Forgot `<property name="size" type="vec2" value="...">` for rect/circle/etc.

**Fix**: Always set `size` property (and any other required shape params).

### Pitfall 5.10 — Wrong easing direction

**Symptom**: Animation feels backwards (fast start when should be slow).

**Cause**: Used ease-out when you meant ease-in.

**Fix**: `e` on a `<kf>` controls the curve INTO the NEXT keyframe. So:
- `e="cubicBezier 0.0 0.0 0.58 1.0"` on kf1 = decel INTO kf2 (slow at end)
- `e="cubicBezier 0.42 0.0 1.0 1.0"` on kf1 = accel INTO kf2 (slow at start)

---

## 6. Quality checklist (final review)

Before delivering the XML, run through this list:

### Structural
- [ ] Starts with `<?xml version='1.0' encoding='UTF-8' ?>`
- [ ] Root element is `<scene>`
- [ ] All required scene attributes present (`width`, `height`, `totalTime`, `fps`)
- [ ] `amver="106"` (for max compatibility)
- [ ] `ffver="101"`
- [ ] `am="com.alightcreative.motion/5.0.0"`
- [ ] `amplatform="android"` (or `"ios"` if targeting iOS AM)

### Layers
- [ ] Each layer has unique `id`
- [ ] Each layer has `startTime < endTime`
- [ ] Each shape layer has `s=".xxx"` referencing a real shape
- [ ] Each text layer has `font`, `size`, `wrapWidth`, `align`, and `<content>`
- [ ] Each shape layer has `<property name="size">` (or other required params)

### Transforms
- [ ] `<location>` values are within canvas safe zone
- [ ] `<scale>` defaults to `1.000000,1.000000` if not animated
- [ ] `<opacity>` defaults to `1.000000` if not animated

### Keyframes
- [ ] All `t` values strictly increasing within each property
- [ ] All properties have `t="0.000000"` and `t="1.000000"` if animated
- [ ] All `e` values are valid (`linear`, `cubicBezier x y x y`)
- [ ] No `e` on the last keyframe of a property (it's ignored but wasteful)

### Colors
- [ ] All colors are `#AARRGGBB` (8 hex digits, uppercase)
- [ ] No CSS-style `#RRGGBBAA` colors
- [ ] No 3-digit shorthand (`#FFF` is invalid)
- [ ] No named colors (`red`, `white` are invalid)

### Effects
- [ ] All `<effect id="...">` are real effect IDs from `catalog/effects.md`
- [ ] All `<property name="...">` match the effect's declared params
- [ ] All `<property type="...">` match the param's expected type
- [ ] `<effect>` has `locallyApplied` attribute (`true` or `false`)

### Style
- [ ] Color palette is consistent (≤5 colors)
- [ ] One easing family throughout
- [ ] No neon/saturated colors (if brief calls for "rich/elegant")
- [ ] No text overflow beyond canvas
- [ ] No text overlapping (in time AND space)

### Validation
- [ ] `python tools/validate_xml.py --type=scene your-file.xml` passes
- [ ] Manual review of every `<kf>` `t` value (recompute one by one)
- [ ] Manual review of every `<location>` (does it fit on canvas?)

---

## 7. Workflow integration (for AI-driven generation)

If you're using an LLM to generate AM XML, follow this pipeline:

### 7.1 Input contract

The LLM should receive as input:
1. This SKILL.md (system prompt)
2. `docs/03-scene-project-xml.md` (format reference)
3. `reference/param-types.md` (type reference)
4. `reference/easing-types.md` (easing reference)
5. `catalog/effects.md` (valid effect IDs)
6. `catalog/shapes.md` (valid shape IDs)
7. The user's brief (what to create)

### 7.2 Output contract

The LLM should output:
1. A comment block at the top with the brief recap, palette, easing choices
2. The complete `<scene>` XML
3. A self-review comment at the bottom noting any trade-offs

### 7.3 Post-generation

Always run:
```bash
python tools/validate_xml.py --type=scene output.xml
```

If validation fails, the LLM should re-read the failing rule in SKILL.md
and regenerate the affected portion (not the whole file).

### 7.4 Iterative refinement

For complex scenes, generate in passes:
1. **Pass 1**: Static layout (all layers visible at t=0, no animation)
2. **Pass 2**: Add timing (correct `startTime`/`endTime` per layer)
3. **Pass 3**: Add keyframes for opacity (fade in/out)
4. **Pass 4**: Add keyframes for transform (location, scale, rotation)
5. **Pass 5**: Add effects (shake, glow, etc.)
6. **Pass 6**: Refine easings and timing

Each pass validates before moving on.

---

## 8. Reference: common shape properties

Always include these `<property>` elements when using each shape:

### `.rect`
```xml
<property name="size" type="vec2" value="W.000000,H.000000" />
```

### `.circle`
```xml
<property name="size" type="vec2" value="W.000000,H.000000" />
```

### `.star`
```xml
<property name="pointCount"  type="float" value="5.000000" />
<property name="outerRadius" type="float" value="200.000000" />
<property name="innerRadius" type="float" value="100.000000" />
<property name="offsetAngle" type="float" value="0.000000" />
```

### `.triangle`
```xml
<property name="size" type="vec2" value="W.000000,H.000000" />
```

### `.roundrect`
```xml
<property name="size" type="vec2" value="W.000000,H.000000" />
<property name="cornerRadius" type="float" value="20.000000" />
```

(Check `catalog/shapes.md` for the full list and exact param names per shape.)

---

## 9. Reference: common effect properties

### `com.alightcreative.effects.shake2`
```xml
<property name="angle" type="float" value="0.000000" />
<property name="mag"   type="float" value="0.000000" />   <!-- can be keyframed -->
<property name="seed"  type="float" value="0.080000" />
<property name="slack" type="float" value="1.000000" />
<property name="speed" type="float" value="4.000000" />
```

### `com.alightcreative.effects.transform`
```xml
<property name="alpha"   type="float" value="1.000000" />   <!-- or keyframed -->
<property name="fill"    type="float" value="1.000000" />
<property name="scale"   type="float" value="1.000000" />
<property name="anchor"  type="vec2" value="0.000000,0.000000" />
```

### `com.alightcreative.effects.textprogress` (typewriter)
```xml
<property name="progress" type="float">
    <kf t="0.000000" v="0.000000" />
    <kf t="0.500000" v="1.000000" e="linear" />
</property>
```

### `com.alightcreative.effects.counter`
```xml
<property name="value" type="float">
    <kf t="0.000000" v="0.000000" />
    <kf t="1.000000" v="100.000000" />
</property>
```

(For the full list, see `catalog/effects.md` and the per-effect param details.)

---

## 10. When in doubt

- Consult `docs/03-scene-project-xml.md` for the scene schema
- Consult `docs/01-effect-xml.md` for the effect schema
- Consult `docs/02-shape-xml.md` for the shape schema
- Consult `catalog/effects.md` to verify an effect ID exists and what params it takes
- Consult `catalog/shapes.md` to verify a shape ID exists and what params it takes
- Consult `reference/param-types.md` for type mappings
- Consult `reference/easing-types.md` for easing values
- Consult `reference/blend-modes.md` for blend mode strings
- Run `python tools/validate_xml.py` as a final check

**The single most reliable test**: import the XML into Alight Motion on
a real device. If it loads without warnings and renders as expected, it's
correct. The validator catches structural errors; only human/AM review
catches semantic errors.
