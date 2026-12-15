# Animation category library

Use one primary category per scene. The category is a motion grammar, not a decoration label. Choose the category that makes the scene's claim easiest to understand.

## Contents

1. STEM education
2. Map animation
3. Data visualization
4. 3D animation
5. Hand-drawn animation
6. Text animation
7. Product demo
8. Flowchart animation
9. Loading animation
10. Stick figure animation
11. Interactive animation
12. Line drawing
13. Web mini-game

For every category, use the public SvgAnimate gallery only as reference. Rebuild the composition and movement independently.

## 1. STEM education — `stem`

- Use for physical mechanisms, engineering, medicine, mathematics, computing, and cause-and-effect explanations.
- Build a simplified model with controlled variables, arrows, particles, cross-sections, or state comparisons.
- Animate cause before effect; keep labels attached to the relevant mechanism.
- Reference: [STEM gallery](https://svganimate.ai/en/gallery/stem-knowledge-animation).
- Representative cases: NPN transistor physics, semiconductor behavior, PN-junction energy bands, siphon principle, mathematical logic.

## 2. Map animation — `map`

- Use for location, travel, migration, trade, geographic scale, historical expansion, and spatial networks.
- Use simplified vector geography, progressive route drawing, checkpoints, locator pulses, and staged zoom.
- Preserve directional and geographic truth; label only active places.
- Reference: [map gallery](https://svganimate.ai/en/gallery/svg-map-animation).
- Representative cases: Shanghai-to-Mediterranean voyage, satellite map focus, Silk Road route, historical territorial expansion.

## 3. Data visualization — `data-viz`

- Use when numbers, ranking, change, distribution, conversion, or relationships are the evidence.
- Choose the chart from the claim: bars for comparison, lines for trend, funnel for conversion, treemap for composition, network for relationships.
- Animate from a truthful baseline and expose units or rank changes.
- Read `lieflat-charts.md` and select a real Lieflat template when its data contract fits.
- Reference: [data visualization gallery](https://svganimate.ai/en/gallery/data-visualization-animation).
- Representative cases: monthly vehicle shipments, programming-language trend lines, character networks, SaaS funnel, market treemap.

## 4. 3D animation — `three-d`

- Use for internal structure, assembly, spatial geometry, layered systems, or camera-dependent understanding.
- Prefer SVG isometric projection, perspective planes, depth sorting, parallax, exploded layers, and controlled orbit-like camera moves.
- Keep the focal object readable as a flat exported frame; use depth to explain structure.
- Reference: [3D gallery](https://svganimate.ai/en/gallery/3d-animation).
- Representative cases: neural-network structure, engine cutaway, villa exploded view, DNA helix, PCB structure.

## 5. Hand-drawn animation — `hand-drawn`

- Use for stories, human warmth, informal teaching, mnemonic scenes, and conceptual sketches.
- Reveal fixed imperfect strokes, paper textures, annotation arrows, and simple illustrated characters.
- Use predetermined stroke variants so the same timestamp always produces the same drawing.
- Reference: [hand-drawn gallery](https://svganimate.ai/en/gallery/hand-drawn-animation).
- Representative cases: noise-to-calm sketch, standing long-jump technique, café illustration, cat explaining geometry.

## 6. Text animation — `text`

- Use when a short term, formula, name, number, or contrast is itself the visual subject.
- Animate glyph groups by typing, tracing, assembling, shattering, counting, or changing weight and spacing.
- Keep the narration-subtitle rule: animate only essential keywords or formulas.
- Reference: [text animation gallery](https://svganimate.ai/en/gallery/text-svg-animation).
- Representative cases: Shatter title, staggered fly-in brand text, neon trace, typewriter text, B=MAP formula.

## 7. Product demo — `product-demo`

- Use for software steps, interface states, feature highlights, onboarding, before/after UI, and device workflows.
- Construct a simplified browser, phone, or application mockup; move a cursor or touch point through one operation at a time.
- Use focus rings, zoom, tooltips, and state replacement to direct attention.
- Reference: [product demo gallery](https://svganimate.ai/en/gallery/product-demo-animation).
- Representative cases: opening Chrome on Mac, clicking Analytics in a dashboard, WeChat message/red-envelope flow, minimalist search UI.

## 8. Flowchart animation — `flowchart`

- Use for systems, pipelines, decisions, protocols, operational steps, and causal chains.
- Lay out nodes before animating; reveal connectors in source order and highlight only the active node.
- Use pulses or packets to show transfer; retain prior steps quietly when context is needed.
- Lieflat `G7` may supply a tree structure when the source is hierarchical data.
- Reference: [flowchart gallery](https://svganimate.ai/en/gallery/flowchart-animation).
- Representative cases: data-platform pipeline, SOC alert handling, AI question-answer workflow, Tracert logic.

## 9. Loading animation — `loading`

- Use for waiting, processing, accumulation, synchronization, repeated attempts, or a short transition between semantic states.
- Use a loop whose geometry represents the process: hourglass, orbit, dots, helix, data stream, pendulum, or progress ring.
- For B-roll, let the loop resolve into the next state instead of looping without meaning.
- Reference: [loading gallery](https://svganimate.ai/en/gallery/svg-loading-animation).
- Representative cases: minimalist hourglass, DNA helix loader, neural core, three-dot bounce, Newton pendulum.

## 10. Stick figure animation — `stick-figure`

- Use for human behavior, dialogue, conflict, physical action, workplace situations, and short narrative examples.
- Rig head, torso, upper/lower limbs, and hands as separate groups with stable joints.
- Block readable poses first; then animate anticipation, action, contact, and recovery.
- Reference: [stick figure gallery](https://svganimate.ai/en/gallery/stick-figure-animation).
- Representative cases: two-person combat, historical counterfactual scene, braking-energy explanation, sports and story scenes.

## 11. Interactive animation — `interactive`

- Use when changing an input reveals a rule: parameter controls, experiments, filters, draggable structures, logic gates, or simulated tools.
- Show an input action, immediate state change, and visible consequence.
- HTML preview may accept real input. Capture mode runs a scripted interaction sequence through the master timeline.
- Lieflat `B1–B3` may supply large network or multi-stage flow structures; capture mode remains scripted.
- Reference: [interactive gallery](https://svganimate.ai/en/gallery/interactive-svg-animation).
- Representative cases: orbital-speed experiment, network packet transmission, molecule construction, CPU cycle, logic gates.

## 12. Line drawing — `line-drawing`

- Use when construction order, mechanical structure, handwriting, blueprint logic, or reveal itself carries meaning.
- Prepare paths with fixed lengths and animate `stroke-dashoffset`; add fills only after the outline is understood.
- Reveal parts in assembly or reading order.
- Reference: [line drawing gallery](https://svganimate.ai/en/gallery/svg-line-drawing).
- Representative cases: bicycle drivetrain blueprint, coffee sketch, city skyline, browser blueprint.

## 13. Web mini-game — `mini-game`

- Use for challenge, choice, score, risk, reward, collision, quiz, or repeated attempts.
- Define a visible objective, input, feedback, score/state, and success or failure result.
- HTML preview may be playable. Capture mode uses a seeded, scripted playthrough with identical outcomes at identical timestamps.
- Reference: [web mini-game gallery](https://svganimate.ai/en/gallery/svg-mini-game).
- Representative cases: fruit slicing, Tetris, tank battle, space shooter, billiards.

## Category gates

- Record the chosen category in `scene.visualCategory`.
- Use one primary category per scene; transitions may borrow a technique without changing the category.
- Preserve source meaning and SRT order before visual novelty.
- For `interactive` and `mini-game`, verify capture mode without user input.
- For `data-viz` and `map`, verify factual scales, positions, labels, and direction.
- For `three-d`, verify depth order and readability at the start, midpoint, and end of the scene.
