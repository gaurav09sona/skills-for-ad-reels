# pptx-animation

A Claude skill for emitting PowerPoint animation XML that actually plays
at slideshow time — not just XML that parses as valid OOXML.

PowerPoint's parser accepts many XML shapes that its playback engine
silently drops. `<p:anim attrName="fill.opacity">` parses fine,
round-trips cleanly, and animates nothing. Generating PPT animations
from ECMA-376 alone (or by plausibly guessing at element shapes)
produces broken output that looks correct but does not play.

This skill ships a library of empirically verified PowerPoint animation
shapes, a negative catalog of silently-dropped dead paths, and CLI
scripts that Claude can invoke to emit working `<p:par>` XML for any
combination of effects.

## What makes this different

Every slot in this skill has been **visually verified** in Microsoft
PowerPoint — opened in slideshow, screen-captured frame-by-frame,
and confirmed to animate as expected. The negative catalog
(`oracle/dead_paths.xml`) records the XML shapes that look plausible
but silently fail at playback, with replacement guidance pointing at
the verified alternatives.

As far as we know this is the only public source of empirically
falsified PowerPoint animation paths. If you're wondering why your
`<p:anim>` on `stroke.weight` doesn't animate — it doesn't animate
for anyone; PowerPoint's rendering engine drops it.

## Install

```bash
# Clone into your Claude skills directory
git clone https://github.com/BramAlkema/pptx-animation-skill \
  ~/.claude/skills/pptx-animation

# Install the svg2ooxml package the skill's scripts depend on
pip install svg2ooxml
```

Restart Claude Code and the skill is available. Claude will invoke it
automatically when you ask about PowerPoint animation XML, SMIL to PPT
conversion, or debugging "animations that don't play".

## What's inside

```
pptx-animation/
├── SKILL.md                       # Entry point Claude reads on invocation
├── scripts/                       # CLI scripts
│   ├── emit_entrance.py           # entr/filter_effect + 16 filters
│   ├── emit_exit.py               # exit/filter_effect + same vocab
│   ├── emit_compound.py           # universal compound + behavior fragments
│   ├── emit_motion.py             # path/motion
│   ├── validate.py                # walks XML, flags dead paths
│   └── query_vocabulary.py        # lookups across all 3 SSOTs
├── references/                    # Progressive-disclosure docs
│   ├── oracle_overview.md         # two-layer architecture summary
│   ├── filter_vocabulary.md       # auto-generated from XML
│   ├── attrname_vocabulary.md     # auto-generated from XML
│   ├── dead_paths.md              # auto-generated from XML
│   ├── compound_api.md            # behavior fragment catalog
│   └── examples.md                # recipe collection
└── oracle/                        # vendored SSOT files
    ├── filter_vocabulary.xml      # 29 filter strings (17 verified)
    ├── attrname_vocabulary.xml    # 17 valid <p:attrName> values
    ├── dead_paths.xml             # 7 empirically falsified shapes
    ├── emph/                      # emphasis slot templates
    │   ├── compound.xml           # universal compound slot
    │   └── behaviors/             # 10 behavior fragments
    ├── entr/filter_effect.xml     # universal entrance slot
    ├── exit/filter_effect.xml     # universal exit slot
    └── path/motion.xml            # motion path slot
```

## Usage examples

Once installed, Claude can invoke scripts directly. You can also run
them from the command line yourself:

### Entrance effect

```bash
python scripts/emit_entrance.py --shape 2 --filter "wipe(down)" --duration 1500
```

Output: a `<p:par>` element with the correct preset metadata and
`<p:animEffect transition="in" filter="wipe(down)">` shape. Drop it
into your timing tree's `mainSeq` childTnLst.

List all 16 verified filters:

```bash
python scripts/emit_entrance.py --list-filters
```

### Compound emphasis — 4 effects on one click

```bash
python scripts/emit_compound.py --shape 2 --duration 3000 \
  --behaviors '[
    {"name": "transparency", "tokens": {"SET_BEHAVIOR_ID": 10, "EFFECT_BEHAVIOR_ID": 11, "TARGET_OPACITY": "0.5"}},
    {"name": "fill_color",   "tokens": {"STYLE_CLR_BEHAVIOR_ID": 20, "FILL_CLR_BEHAVIOR_ID": 21, "FILL_TYPE_BEHAVIOR_ID": 22, "FILL_ON_BEHAVIOR_ID": 23, "TO_COLOR": "C81010"}},
    {"name": "rotate",       "tokens": {"BEHAVIOR_ID": 30, "ROTATION_BY": "21600000"}},
    {"name": "motion",       "tokens": {"BEHAVIOR_ID": 40, "PATH_DATA": "M 0 0 L 0.2 0.1 E"}}
  ]'
```

On a single click PowerPoint plays all four behaviors simultaneously:
the shape moves along a diagonal path while rotating 360°, changing
fill color to red, and fading to 50% opacity. See
`references/compound_api.md` for the full behavior fragment catalog.

### Validate untrusted XML

```bash
cat some_timing.xml | python scripts/validate.py
```

Empty output + exit 0 means the XML is oracle-clean. Non-empty output
means the XML contains a dead path — each issue names the offending
element, the verdict (`silently-dropped` / `requires-compound` / …),
and the replacement slot to use instead.

```
line 42: p:anim {attrName='fill.opacity'} — DEAD PATH (silently-dropped)
  id:          anim-fill-opacity
  replacement: emph/transparency
  note:        Use preset 9 Transparency — p:set style.opacity + ...
```

### Look up a filter, attrName, or dead path

```bash
python scripts/query_vocabulary.py filter wipe
python scripts/query_vocabulary.py attrname style.visibility
python scripts/query_vocabulary.py dead fill.opacity
```

## The verified filter vocabulary (16 entries)

Entrance and exit effects are all expressed as a single
`<p:animEffect transition="in|out" filter="X">` where `X` comes from a
fixed vocabulary. All 16 entries below are empirically verified:

```
fade             dissolve
wipe(down)       wipe(up)        wipe(left)         wipe(right)
wedge
wheel(1)         wheel(2)
circle(in)       circle(out)
strips(downLeft)
blinds(horizontal)
checkerboard(across)
barn(inVertical)
randombar(horizontal)
```

Run `python scripts/emit_entrance.py --list-filters` for the full
list including preset IDs and verification state.

## The 17 valid attrName values

PowerPoint's parser accepts many additional attrName values (see
`oracle/dead_paths.xml`) but its playback engine only honors these 17:

- **Geometry:** `ppt_x`, `ppt_y`, `ppt_w`, `ppt_h`
- **Rotation:** `r`, `style.rotation`
- **Visibility:** `style.visibility`
- **Color:** `fillcolor`, `stroke.color`, `style.color`
- **Fill primers:** `fill.type`, `fill.on`
- **Stroke primers:** `stroke.on`
- **Text formatting:** `style.fontWeight`, `style.textDecorationUnderline`, `style.fontSize`
- **Opacity:** `style.opacity`

If the attribute you want to animate isn't in this list, it is not
natively animatable in PowerPoint. Fall back to EMF rasterization.

## Empirically falsified paths

XML shapes that look valid but silently drop at playback:

| Shape | Replacement |
|---|---|
| `<p:anim>` on `fill.opacity` | `emph/transparency` slot |
| `<p:anim>` on `stroke.opacity` | EMF rasterization fallback |
| `<p:anim>` on `stroke.weight` | EMF rasterization fallback |
| `<p:anim>` on `line.weight` | EMF rasterization fallback |
| `<p:anim>` on `style.fontSize` in isolation | requires full preset 28 compound |
| `<p:animEffect filter="image">` outside preset 9 | pair with `<p:set>` on `style.opacity` |
| `<p:anim>` on `style.opacity` with tavLst | `emph/transparency` (partial range) |

Full details in `oracle/dead_paths.xml`.

## How it was built

The oracle was generated by:

1. Authoring reference animations in PowerPoint for Mac, saving as
   `.pptx`, and extracting the timing XML from `ppt/slides/slide*.xml`.
2. Running each candidate shape through an AppleScript-driven tune loop
   that opens PowerPoint, enters slideshow, captures frames with
   `screencapture`, and measures pixel deltas against expected
   animations.
3. Recording the results (visually-verified vs silently-dropped) in
   structured XML SSOT files with per-entry provenance.

See [the research note in svg2ooxml][research] for the full methodology
and the 7 key empirical findings from the April 2026 oracle-restructure
session.

[research]: https://github.com/BramAlkema/svg2ooxml/blob/main/docs/research/animation-oracle-empirical-findings.md

## Relationship to svg2ooxml

This skill is built from the animation oracle inside the
[svg2ooxml][svg2ooxml] repository via `tools/build_skill.py`. The
svg2ooxml Python package is the runtime dependency — the skill's
scripts import `svg2ooxml.drawingml.animation.oracle` directly.

Updates to the oracle (new slots, new dead paths, etc.) land in
svg2ooxml first and are then rebuilt into this skill as a
release-time artifact. The skill follows svg2ooxml's release cadence.

[svg2ooxml]: https://github.com/BramAlkema/svg2ooxml

## Requirements

- Python 3.13+
- `svg2ooxml` package (installs `lxml` and other deps transitively)
- Claude Code or another skill-aware Claude client

## License

AGPL-3.0-only, matching the parent svg2ooxml repository.

## Contributing

Bug reports and new empirical findings (especially verified new
animations or newly falsified dead paths) are welcome. Open an issue
or PR against the [svg2ooxml repo][svg2ooxml] — the oracle is
maintained there and the skill is regenerated from it.
