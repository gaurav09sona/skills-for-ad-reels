# Replicate a reference (or animate a drawing)

Replicating means learning the **mechanisms**, then rebuilding them in code; not matching pixels. The deliverable
is your understanding applied to the user's subject (or the reference rebuilt when they ask for exactly that).

## 1. Break it down (about an hour for a 15 s clip)

```sh
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate -of default=nw=1 ref.mp4
cd scripts && uv run tools/breakdown.py --video ref.mp4 --out <project>/breakdown/
```

`breakdown.py` writes: 4 fps contact sheets; `diff.npy` (frame-to-frame gray difference); `cuts.json` (cut starts +
beat-grid fit with BPM candidates); `transitions/T??.jpg` (every 2nd frame around each cut: the only place a transition's
mechanism is visible); `motion/heatmap.jpg` (what moves inside each segment and how much); `keyframes.jpg` +
`ref/seg??.png` (the last clean frame before each cut, the right layout reference: take the frame **before** the
transition starts, not the prettiest one). Frame numbers at the source fps are the shared language of the spec.

Read the numbers: still segments diff < 2, transitions 10-40 (tune `--thresh`, `--debounce`). If cut starts fit
`t0 + k x step`, there is a beat grid: write every time as "eighth note n". Spectrum view:
`ffmpeg -i ref.mp4 -lavfi showspectrumpic=s=1600x400:legend=1 spec.png` shows instrument changes, risers, hits.

**The heat map overturns first impressions.** "Each segment is one picture" usually turns out to be 3-30 % of the
area moving: small loops, a main action. Skip this and you build "pictures with transitions in between".

## 2. Name the mechanisms (the five layers that make such pieces work)

1. **A fixed scene skeleton:** key objects keep their positions (± a few %), so the eye has anchors and transitions
   can start from objects in the picture (a mosaic spreading from the cat, an iris opening from the cup).
2. **Every segment is a living picture:** a continuous main action + 2-4 small loops from that world's own motifs.
3. **Transitions speak the incoming scene's language**, with a small camera accent on the beat.
4. **A beat grid that accelerates** by shortening segments on a constant tempo, ending with room for the payoff.
5. **One continuous narrative anchor** (a counter, a character's ongoing action that follows film time) + an ending gag
   acted out with anticipation, squash and stretch, follow-through.

Write a spec: per segment start/end frame, transition mechanism + parameters, in-shot actions, counter curve, layout
coordinates; per track: grid, motif, instrumentation, effect sequence. When delegating, run a storyboard agent and a
sound agent in parallel with complete briefs (paths, known facts, required outputs, "prove with data"), and let them
correct your segment list first.

## 3. Rebuild and compare

- Lock layout with the reference frame (as image-model reference or as a 50 % overlay while placing shapes in code).
- Build shot by shot; compare at the same timestamps:
  `python3 tools/compare.py --a ref.mp4 --b ours.mp4 --times 1.5,2.0,4.2 --out compare.jpg` (also takes still images).
- Measure motion against the reference heat map (`render/qa.mjs` motion % per shot).

## 4. Animate a user's drawing

Users often send a simple drawing and ask to "animate it, don't recreate it". Two honest options; show stills first:

- **Use the exact drawing as cut-out parts** (mask arms, head, legs; rotate around pivot points). Fast and faithful,
  but expect **gaps at joints, broken lines while moving, no knee/elbow bends**, and stray edge pixels when a mask
  catches a neighbour's line (e.g. the chin's bottom edge left on the body). Pad pivots with overlap, mask generously,
  and inspect every extreme pose.
- **Redraw it as a rig** that matches the drawing (route A in [characters-and-rigs](../animation/characters-and-rigs.md)): one continuous outline,
  bends at joints, lines never break. Usually what the user wants after seeing the cut-out version; keep the drawing's
  attitude and proportions and present it side by side with the original.

Either way: slow, readable motion (a full cycle of ~1-1.5 s), whole-number cycles for loops, and zoomed checks of the
extreme poses before the full render.
