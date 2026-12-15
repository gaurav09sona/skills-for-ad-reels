---
name: stable-hatch-pet
description: Create or repair high-quality, stable Codex v2 animated pets with deliberate motion design, anchored cross-state placement, strict prop-transition rules, visual QA, and validated packaging. Use for any custom pet, spritesheet repair, animation that pops, drifts, flickers, changes scale, has abrupt prop appearance/disappearance, or needs a reliable 8x11 Codex v2 delivery.
---

# Stable Hatch Pet

Use `$hatch-pet` for its v2 atlas pipeline and `$imagegen` for every visual row. This skill adds the motion-design and quality gates that must be satisfied before packaging.

## Non-negotiable process

1. Read the complete `hatch-pet` and `imagegen` skills, then call `load_workspace_dependencies` before running their scripts.
2. For a repair, inspect the current contact sheet and relevant preview GIFs before changing prompts or extraction.
3. Create `qa/motion-contract.md` before generating or repairing a standard row. Use the template in [references/motion-contract.md](references/motion-contract.md).
4. Generate each new or repaired visual row with `$imagegen` in a lightweight worker. Attach the canonical base and matching layout guide. Never construct a missing row locally.
5. Extract with one shared, feet/lower-torso anchor and one shared scale per row. Then align every standard state to idle's lower-body anchor without removing intentional within-row motion.
6. Rebuild previews and the full v2 atlas, run chroma cleanup once, validate with `--require-v2`, and visually inspect the changed row plus both of its state transitions.
7. Install only after all required gates pass.

## Motion contract

Before generating, record for every changed state:

- runtime row id and fixed frame count;
- actual visual action and whether it deliberately differs from the runtime name;
- entry pose (from the preceding likely state), exit pose, and loop boundary;
- fixed anchor: feet center and baseline, plus fixed apparent body scale;
- prop lifecycle: absent, introduced, held, moved, hidden, or deliberately popped;
- per-frame beats, with no unexplained state changes.

Use the fixed frame budget honestly. Four frames suit a nod, blink, or small greeting; five frames suit a wave; six frames suit a short prop presentation or one simple work cycle. Do not fit “take out, lift, carry, lower, stow, and return” into six frames. Simplify it or use an intentional prop pop.

## Props and state transitions

Choose one transition model explicitly before generation:

- **Staged:** show a readable partial prop pose before and after a held pose. Every adjacent prop change must be small.
- **Intentional pop:** the prop can appear or vanish at a state transition, but the entering frame must preserve idle's body pose, feet, baseline, scale, and horizontal registration. The prop must be the only visible discontinuity.
- **Persistent:** the prop remains visible for the entire row; make frame 1 and the last frame compatible for looping.

For a short row, favor persistent props when the user wants to read a meme or object clearly. Reserve staged transitions for a compact two- or three-beat object change. Never let a large prop disappear between adjacent frames unless the contract calls it an intentional pop.

## Registration and extraction

- Use a lower-body anchor rather than each frame's full bounding-box center; raised arms and wide props must not shift the body sideways.
- Use one shared viewport and scale across a row. Do not independently fit frames.
- Register all standard rows to `idle/00` using the same lower-body target. Measure every changed frame after registration; ordinary states should be within one pixel of the target anchor.
- Preserve intentional vertical motion within a row by applying one state-level cross-state transform, not a different global transform that cancels the animation frame by frame.
- Binarize hard-edged pixel-art alpha after resizing and remove chroma-key-adjacent pixels before promoting them to opaque. Treat visible key-color fringe as a pipeline failure, never as an accepted artifact.

After `$hatch-pet` extracts with `stable-slots`, run the bundled state-level stabilizer when motion previews show cross-state drift or hard-edge alpha flicker:

```bash
"$PYTHON" "${CODEX_HOME:-$HOME/.codex}/skills/stable-hatch-pet/scripts/stabilize_pet_frames.py" \
  --frames-root "$RUN_DIR/frames" \
  --hard-alpha --chroma-key "$CHROMA_KEY" \
  --manifest "$RUN_DIR/qa/stability-registration.json"
```

Use `--check-only` first when diagnosing an existing pet. The script derives one translation from each state's first frame and applies it to that complete state, preserving within-row jumps and bobs. Do not use `--hard-alpha` for soft, painterly, translucent, or anti-aliased pet styles.

## Required review gates

Do not continue through a failed gate.

1. **Source strip:** exact frame count, separated full-body poses, flat chroma background, no guide pixels, no detached effects.
2. **Row motion:** inspect the GIF forward and backward. Verify each beat, stable scale, stable baseline, clear action, and a smooth last-to-first loop.
3. **State transitions:** compare `idle -> changed state` and `changed state -> idle` at normal pet size. State whether any pop is staged, intentional, or a failure.
4. **Cross-state placement:** measure feet/lower-body anchors of idle and every changed frame.
5. **Atlas:** run frame inspection, contact-sheet review, one final chroma cleanup, and v2 validation. No errors are acceptable.
6. **Package:** validate the copied installed WebP, not merely the run artifact.

If a repair fails twice for the same reason, change strategy: simplify the action, change prop lifecycle, strengthen the source prompt, or correct deterministic extraction. Do not repeat the same prompt with cosmetic wording changes.

## Prompt rules

Make the prompt state-specific and list each frame in order. Repeat these invariants: same canonical identity, full body, fixed feet/baseline/scale, flat key background, no text/logos/shadows/effects, and no copied layout guide.

For intentional prop pops, say: “match idle body registration exactly; only the prop may appear.” For staged props, say exactly what is visible in every frame. Ask the worker to return only the selected source path and a one-sentence QA note.

## Repair discipline

Classify the root cause before acting:

- **Source action wrong:** regenerate only that row.
- **Body drift or scale pop:** correct the anchored extraction; do not redraw a good source.
- **Opacity/key-color flicker:** repair the deterministic alpha/chroma path; do not add a second final despill pass.
- **Bad extension assembly:** stop; rebuild the extended atlas from the new standard atlas using the approved row-9 registration file.
- **Runtime-name mismatch:** document the visual remapping in the motion contract; never pretend the fixed Codex row ids changed.

Keep the final run artifacts: motion contract, prompts, source paths, previews, contact sheet, validation JSON, and installed validation JSON.
