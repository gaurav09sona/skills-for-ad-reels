# Layout, Collision, and Safe-Area Design

Read this before building a diagram-heavy scene or adding subtitles. The purpose is to prevent the common failure where each object looks acceptable alone but the assembled frame contains overlaps, crossed labels, clipped content, or competing text regions.

## 1. Define zones before placing objects

Express the layout in normalized frame proportions so it survives resolution changes:

- **edge-safe margin:** keep critical content at least 4% of frame width from the left/right edges and 4% of frame height from the top edge;
- **title lane:** reserve approximately the top 12–16% for a title and divider only;
- **subtitle lane:** reserve the bottom 16–20% when subtitles will be burned in;
- **content lane:** place diagrams, equations, labels, braces, conclusions, and annotations only in the remaining central area;
- **inter-object gap:** keep a visible gap between unrelated bounding boxes; for a standard Manim 16:9 frame, start around 0.12–0.20 scene units and increase it around large text.

Treat those numbers as collision clearance, not finished visual spacing. For prominent text and mixed-size hierarchies, start with larger optical gaps:

- small annotation to its icon, chart, or node: about 0.16–0.24 scene units;
- annotation row to a separate large conclusion row: about 0.30–0.45 scene units;
- two independent cards or semantic columns: about 0.28–0.45 scene units;
- text to the inside edge of a panel: about 0.22–0.32 scene units.

Increase the gap when both elements are bright, bold, large, or horizontally aligned. These values are starting points; rendered appearance at delivery resolution is authoritative.

Treat these as starting values, not permission to squeeze dense material into the remaining area. Split a scene or reveal details sequentially when the content cannot fit legibly.

### Separate semantic bands, not only bounding boxes

Assign stacked content to explicit horizontal bands such as:

```text
title | context | primary objects | local annotations | main conclusion | subtitles
```

Do not let a local annotation visually merge with the main conclusion merely because their bounding boxes do not overlap. The conclusion should read as a separate tier at a glance. If the annotation repeats the conclusion, remove it rather than compressing both.

Near-collision is a blocking defect when any of these are true:

- two text baselines appear to belong to the same line although they express different hierarchy levels;
- a small annotation touches or nearly touches the cap height of a larger headline;
- an icon label sits in the visual corridor of a neighboring conclusion or arrow;
- a panel edge, brace, bar, or matrix is close enough to text that antialiasing makes the gap look closed;
- the layout passes geometry checks only because transparent glyph or stroke bounds are narrow.

Use `assert_min_gap` or `assert_axis_gap` from `scripts/manim_layout.py` for important neighboring objects. Apply the assertion to the maximum-density state and use a larger threshold between semantic bands than between elements belonging to one object.

### Budget simultaneous semantic groups

Whitespace cannot rescue a panel that carries too many independent ideas. Count semantic groups, not raw Manim objects. A formula with its label is one group; a three-card state stack is one group; a separate matrix diagram and its explanation are another group.

- A compact side panel should normally show one primary group and at most one short auxiliary group, excluding its fixed heading.
- Three or more independent groups in one panel are a redesign signal even when every pair passes overlap and gap checks.
- If the narration discusses the groups sequentially, make the visual states sequential too: fade or transform the prior group before introducing the next.
- Do not preserve old content merely to make the final frame look full. The maximum-density frame should be intentional, not an accumulation artifact.
- Use `assert_semantic_group_budget` for declared panel states. Pair it with rendered review because group declarations require author judgment.
- Record each stable state as a separate list of visible semantic groups. Never validate only the union of all objects created in the scene; that can hide an overloaded final state or reject objects that never coexist.
- Align state transitions with narration beats. A staged layout is not successful if all stages flash during the first few seconds and the densest state remains for the rest of the narration.
- Avoid simultaneous `FadeOut(old)` and `FadeIn(new)` for unrelated dense groups sharing the same panel. The midpoint contains both groups and can look more crowded than either endpoint. Use a short exit, an optional clean hold, then the entrance.
- Declare intended visibility intervals and use `assert_visibility_budget` when a compact panel changes semantic states. Include fade intervals, not only stable holds.

The subtitle lane is part of the design from the beginning. Do not place a conclusion at the bottom of the animation and later shrink the whole video to make room for subtitles. That preserves the collision inside a smaller picture and harms legibility.

## 2. Use a stage-column layout for architecture diagrams

Assign each operation a distinct column or row before drawing edges. A typical left-to-right architecture uses:

```text
input | routing/projection | expert bank | aggregation | output
```

Shared or residual paths receive a separate horizontal lane below the main path. Labels and formulas receive a separate annotation lane; they do not float across arrows or modules.

Rules:

- A router must not occupy a cell in the expert grid.
- A projection block must not overlap the compressed vector it produces.
- An aggregator must sit outside the expert grid, with enough room for incoming arrows and its full label.
- Braces and dimension labels must be placed on a side not already used by an arrow or another annotation.
- A shared path must not pass through its own label, the compression-ratio formula, or subtitle territory.
- If a node label is wider than its box, enlarge the box or shorten the label; never rely on overflow.

Use rows for semantic layers: control/routing above, token flow through the center, residual/shared flow below, and captions outside all three.

## 3. Separate nodes, connectors, and annotations

Maintain three explicit object sets for each dense scene:

1. **nodes:** modules, vectors, matrices, plots, cards;
2. **connectors:** arrows, curves, braces, leader lines;
3. **annotations:** labels, formulas, badges, legends.

First validate node-to-node and annotation-to-node bounding boxes. Then validate connectors against all unrelated nodes and annotations.

Connectors should:

- begin and end at object boundaries, not object centers;
- approach a target from a visually clear side;
- remain behind nodes but still avoid crossing their interiors;
- use elbow or curved routes when a direct segment intersects another object;
- avoid passing behind text even if the text remains technically readable;
- leave enough clearance for arrowheads and stroke width.

Dimmed or dashed edges still count as visible geometry. A low-opacity line running through a label is still a defect.

## 4. Define an explicit z-order contract

Spatial separation is not enough. A translucent panel drawn above its own labels can make them look disabled, and a connector above node text can remain ugly even when bounding boxes are valid. Assign layers deliberately and keep them consistent across every scene. A practical stack is:

```text
-20  ambient texture or grid
-10  panel backgrounds and section fills
 -2  connectors, arrows, braces, routes
  1  node bodies, chart tracks, images
  2  data fills and highlights
  3  node labels, formulas, legends, annotations
 10  scene titles and deliberate foreground callouts
```

Rules:

- A panel background must be below every item visually contained in that panel.
- Bar fills must be above their track or panel, while numeric labels must be above both.
- Connectors normally sit behind nodes and text. Only a deliberate foreground trace may rise above them.
- Setting a z-index on a parent group is not sufficient evidence that every child has the intended order; set or inspect child layers explicitly when a group mixes backgrounds, fills, and labels.
- For a meter or chart row, keep the track and fill in one positional container but do not use an arrange operation that treats the fill as a sibling beside the track. The fill belongs geometrically inside the track and above it in z-order.
- Any animation that transforms or replaces a group can alter effective draw order. Recheck the maximum-density frame after the transformation.
- Pulse, scale, or emphasis animations should target foreground content, not the translucent panel background. Animating a panel group can temporarily cover or dim its own contents.
- Low opacity does not make an incorrect layer acceptable. If text looks muted because a translucent panel covers it, the scene fails.

Use `assert_layer_order` from `scripts/manim_layout.py`, or an equivalent check, for important background/content and connector/node relationships.

## 5. Validate the maximum-density state

Do not validate only the first or final frame. For each scene identify:

- the first stable layout;
- the moment with the largest number of visible objects;
- the midpoint of every transform, rearrangement, or camera move;
- the frame with the longest on-screen label or formula;
- the frame with the widest or two-line subtitle;
- the final hold before transition.

Run geometry assertions on static maximum-density arrangements before animating them. For Manim, use `scripts/manim_layout.py` or an equivalent local helper. Assertions should cover:

- all critical objects are inside their assigned safe bounds;
- unrelated solid objects have non-overlapping padded bounding boxes;
- annotations do not intersect nodes or other annotations;
- sampled connector points do not enter unrelated protected bounding boxes.
- neighboring semantic bands retain their chosen minimum optical gap, even when nothing technically overlaps.
- each compact panel stays within its declared simultaneous semantic-group budget.
- transition midpoints obey the same semantic-group budget as stable frames.

Some intended relationships legitimately overlap: text centered inside its own box, a highlight surrounding its target, or an arrow entering its source/target. List these explicit exceptions instead of disabling collision checks globally.

## 6. Subtitle composition rules

Review subtitles on the final composited frame, not only in an SRT file.

- Use at most two lines per cue.
- Keep the complete subtitle block within roughly 14–16% of frame height when possible.
- Limit subtitle width to about 82–86% of the frame.
- Break at semantic or punctuation boundaries; protect Latin terms such as `routed path`, `top-k`, model names, and formulas from mid-token wrapping.
- Maintain a visible gap between the top of the subtitle block and the bottom of authored content.
- Avoid duplicating the same sentence as both a large in-scene conclusion and a subtitle at the same time. Shorten or temporarily fade the in-scene text when necessary.
- Verify the real font and outline at delivery resolution. Font size values are renderer-specific; judge the rendered pixels, not the numeric setting.

## 7. Visual review gate

Before a full-quality master:

1. render the densest scene at final resolution;
2. composite real subtitles using the intended finishing pipeline;
3. inspect several original-resolution frames, not only thumbnails;
4. fix geometry in the scene source;
5. rerender that scene until it passes;
6. only then render the full video.

After the full render, generate a contact sheet across the timeline and open every suspicious frame at original resolution. Use `scripts/make_contact_sheet.py` as an index. Review additional frames around every chapter boundary and every detected black/freeze interval.

## 8. Blocking defects

Any of the following blocks delivery:

- two unrelated boxes or labels visibly overlap;
- two unrelated labels or hierarchy levels are so close that they visually merge, even without pixel overlap;
- a compact panel carries three or more independent messages that should have appeared as successive states;
- a background panel or translucent overlay is drawn above its labels, bars, diagrams, or numbers;
- a label crosses a box boundary;
- an arrow or brace cuts through unrelated text or a node;
- a formula occupies the same region as a data-flow path;
- critical content crosses the edge-safe or subtitle-safe boundary;
- a subtitle is clipped, spans more than two dense lines, or obscures authored text;
- post-processing scaling makes labels too small to read;
- the maximum-density frame was never reviewed at original resolution.

When fixing a defect, prefer this order: simplify the information shown at once, move objects into distinct lanes, reroute connectors, shorten labels, reduce local scale slightly, then split the scene. Whole-frame scaling is the last resort.
