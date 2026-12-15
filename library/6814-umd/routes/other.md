# Route: other (any tool, via the route contract)

Use when: the user names a tool (After Effects scripting, HyperFrames, Manim, MoviePy, Three.js directly, an NLE) or nothing above fits. The craft layer is tool-neutral; only the route changes.

## Choose a route
1. Run `node tools/probe.mjs --json` to see what is installed.
2. The **user's named tool wins**. Otherwise pick the route that serves the brief with the least setup, say which and why.
3. If nothing needed is installed, say what is missing and what you can still do; do not fake a render.

## The route contract (fill in all five before building)
**(a)** How do I render a **still** at a given frame, and a short **segment**?
**(b)** How do I render a **full low-fi preview** fast, to a new path?
**(c)** How is **determinism** guaranteed (frame-driven values, seeded randomness, no wall-clock drivers)?
**(d)** How are **assets** referenced, and where do I record them (`assets.md`)?
**(e)** Which evidence checks can I run **from source**, and which fall back to the rendered file?

Write the five answers in a short note in the project. Anything unanswered becomes `unverified`.

## Always available
The file-level evidence pack works on any output: `tools/contact-sheet.mjs`, `tools/motion-energy.mjs`, `tools/deliver-check.mjs`, `tools/report.mjs`, plus `tools/cue_map.py` for audio.

## Cautions
- Renderers that use browser capture can be very slow; start the final render early.
- Tools that animate with wall-clock time are not frame-exact; either avoid them or drive them from the frame.
- A tool you have not verified in this session is `unverified`; run a one-second test render before planning around it.
