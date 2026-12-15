# Workflow Showcase Mode

Use this mode when the requested video demonstrates how the Skill works, rather than only showing
one finished ink film. Keep the approved visual example as one continuity anchor and make each
workflow stage visible through picture behavior. Do not add explanatory text when `text_policy` is
`none`.

## Required sequence

1. **Style confirmation** — compare two calibrated candidates; let the approved master gain visual
   weight through position, scale, and clarity.
2. **Keyframe generation** — spread close, medium, wide, and scale/detail frames into a coherent
   2×2 family.
3. **Layer Pack breakdown** — extract the real semantic layers from the approved master. For seven
   layers, show all of them simultaneously in the textless 3×3 layout from
   `assets/workflow-showcase-template.json`; hold at least one second.
4. **Dynamic preview** — reassemble the exact layers, then run one approved material event. Keep the
   identity anchor stable.
5. **Local revision** — isolate only the changed layer or region and visibly return it to the revised
   completion state. Do not dim unrelated layers so far that the image appears broken.
6. **Final lock** — remove selection graphics, return to the approved master, settle, and hold.

## Layer breakdown rules

- Use the actual Layer Pack files. Do not fake the breakdown by repeating full-frame thumbnails.
- Put transparent layers over a paper-colored card so their content remains legible.
- Preserve exact dimensions, z-order, and source pixels during reassembly.
- Keep every tile fully inside the frame and reserve the longest readability hold for this beat.
- Generate a QA contact sheet with labels, but keep the video textless when requested.
- Run `validate_layer_pack.py` before building the animation.

## Planning helper

Create the canonical storyboard and strict shot manifest from approved project assets:

```bash
python <skill-dir>/scripts/build_workflow_showcase_plan.py <project> \
  --approved-master <approved.png> \
  --style-candidates <b1.png> <b2.png> \
  --keyframes <close.png> <medium.png> <wide.png> <detail.png> \
  --layers <layer-00.png> <layer-01.png> <layer-02.png> <layer-03.png> \
           <layer-04.png> <layer-05.png> <layer-06.png>
```

Then validate the manifest and build the animation with HyperFrames. The helper plans the workflow;
it does not grant approval for rendering.

## Acceptance

- A viewer can infer style choice, keyframe family, real layer control, preview, revision, and final
  render without reading captions.
- The layer beat shows distinct semantic content and reassembles without holes or seams.
- The local revision changes only the intended layer or region.
- The final frame matches the approved completion master.
