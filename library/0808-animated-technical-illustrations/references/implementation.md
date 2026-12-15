# Implementation guide

## Starter files

The scaffold produces:

```text
index.html          semantic shell and controls
illustration.css    tokens, layout, motion, responsive styles
content.js          topic, sources, chapters, nodes, edges, notes
illustration.js     renderer and interaction engine
```

Edit `content.js` first. Each chapter contains `id`, `short`, `title`, `description`, source keys, a takeaway, optional HTML notes, steps, positioned SVG nodes, and edges between node IDs.

Coordinates use a 1000 × 560 SVG viewBox. Place nodes within its bounds and leave room for connector labels. Node types must use semantic categories defined in the CSS.

## Data versus custom drawing

Use the data renderer for boxes, containers, labels, lanes, and arrows. Add a chapter-specific renderer only when the topic needs a meaningful visual primitive the data schema cannot express. Keep the chapter data as the source of titles, captions, sources, notes, and navigation even when its stage is custom.

## State model

One integer `activeStep` controls the chapter. Every visible change must derive from it. Do not coordinate the same story with unrelated timeouts; scrubbing and stepping will break.

For an object introduced at step `n`, keep it visible for later steps unless the story explicitly replaces it. For repeated activity, use a `flow` array of beat indexes. Persistent state changes should be monotonic unless the chapter explains a reset.

On chapter change, update the URL, rebuild the stage, reset progress, update sources/notes/caption/takeaway, and preserve reduced-motion behavior.

## Existing projects

Match the project's framework and tokens. Port the state model rather than embedding the entire vanilla starter. Keep data separate from rendering when possible so factual edits do not require touching animation code.

## Safety and accessibility

- Escape text inserted into HTML or SVG. Treat fetched or user-provided content as data.
- Do not use `innerHTML` with untrusted text. If notes intentionally accept HTML, make that boundary explicit and keep authored content local.
- Provide SVG `role="img"` and a chapter-level accessible label.
- Make inspectable nodes keyboard reachable or provide equivalent text outside the SVG.
- Use `aria-live` for the current beat caption without announcing decorative frames.
- Respect `prefers-reduced-motion`; reveal the stable end state and keep manual stepping available.
- Never rely on color alone for ownership or status. Use labels, grouping, shape, or line style too.

## Performance

Animate transforms and opacity where possible. Reuse one animation loop. Avoid one timer per node or large DOM grids when a canvas would be more appropriate. Pause work when the page is hidden. Keep the starter dependency-free unless the topic needs a specialist library.
