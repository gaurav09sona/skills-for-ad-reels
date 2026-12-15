---
name: paint-a-plate-comfyui-vfx
description: "Paint on the first frame of a VFX plate and let ComfyUI do the rest with Paint a plate (AINVFX, Apache 2.0): a node pack plus a page ComfyUI serves, fitting 16 GB VRAM by loading one model family at a time, with every step exported as a chained ComfyUI graph (fluid shot, edits, Finish SDR-to-HDR plus SeedVR2 upscale). Trigger when a plate shot must start from paint and stay exportable to ComfyUI. PARTIAL: post and comments plus 12 frames read directly from the downloaded 1-hour deep dive on 2026-12-01; no transcript exists."
---

# Paint a Plate: Painted VFX Plates in ComfyUI

## Purpose

This skill reconstructs the exact workflow the developer discloses, step by step, so another agent can follow the same process. Every phase has three parts: **Do** (the action), **Check** (how the human verifies it), and **Why** (the principle). The project's core method is: paint on the first frame of a plate and let ComfyUI do the rest, with every step exportable as a real ComfyUI graph so the app never locks the artist inside a black-box UI.

## Source

- Post: "Paint a plate 1.12 is out: runs on 16 GB of VRAM, exports a ComfyUI graph for every step, and comes with a 1-hour deep dive" by xCaYuSx (the developer), https://www.reddit.com/r/comfyui/comments/1y86les/ (score 267, 23 comments retrieved). Video: https://v.redd.it/ns6fuj4wkh4i1. Scout audit 2026-11-30, audit 3.
- Repo: https://github.com/AInVFX/ainvfx-paintaplate (Apache 2.0). Deep dive (1 hour): https://youtu.be/6uVHvw6gsC8, metadata extraction was bot-walled on 2026-11-30 ("Sign in to confirm you're not a bot", oEmbed metadata only, no captions, no duration); no sign-in or cookie bypass was attempted. On 2026-12-01 the deep dive was downloaded (98 MB, 3,778 s by ffprobe) and 12 frames were read directly, with no transcript. Frame-read facts from that review are added in Phases 2 and 3 below and in the Depth status; no spoken wording is quoted. Article: https://www.ainvfx.com/blog/ai-for-vfx-in-comfyui-paint-a-plate-1-12-and-its-one-hour-deep-dive/ (not opened in this run).
- Second post by the same author: "FX artist here: I spent the last weeks making my open-source ComfyUI paint tool more usable on real plates", https://www.reddit.com/r/vfx/comments/1y98d9f/fx_artist_here_i_spent_the_last_weeks_making_my/ (score 113, 201 comments, 25 retrieved). Scout audit 2026-12-01, audit 2. This post names LTX 2.5 as the model that carries the edit, states the three matte strategies and the X-ray check, states the EXR/ProRes delivery and the comp rebuild formula, and states the licence caveat (LTX 2.5 paid agreement above 10M USD yearly revenue).

## Tools used

ComfyUI 0.45.3+; Paint a plate node pack plus a page ComfyUI serves; LTX 2.5 (carries the edit through the shot, named in the 2026-12-01 r/vfx post); SAM (matte tracking; version not stated); SeedVR2 upscale; OCIO colour management; RunPod (mentioned as a deep-dive topic). App version 1.11.32 is visible in the title bar of the frame-reviewed deep dive. No model names are stated beyond LTX 2.5 and SeedVR2. The video credits name music ("Dangerous" by Liborio Conti) and robotic-arm footage (CC, Blender Foundation, mango.blender.org).

## Phase 1: Fit the run into 16 GB of VRAM

**Do**
1. Load one model family at a time and free memory as needed. The author: "The page loads one model family at a time and frees memory as needed to keep it manageable."
2. On a laptop NVIDIA RTX 4090 with 16 GB of VRAM (laptop version), run everything up to HD 5 seconds, "thanks to model offloading and tiling" (author's words, in a comment answering which card the 16 GB workflow was tested on).

**Check**
- A commenter (Tobia96) notes "the laptop 4090 detail helps a lot, 16 GB by itself can hide a big difference in actual card performance." The check is therefore the card plus the resolution plus the duration, not the VRAM number alone.

**Why**
A VRAM number without a card, a resolution, and a duration is not a requirement; it is a hope. Loading one model family at a time plus offloading and tiling is the mechanism that makes 16 GB a real target instead of a headline.

## Phase 2: Paint the first frame, chain three exported graphs

**Do**
1. Paint on the first frame of a plate in the served page.
2. Run the fluid shot as its own ComfyUI graph, then the edits as a second graph, then Finish (SDR to HDR and the SeedVR2 upscale) as a third. Per the author: "They chain, and each reads the output from the previous one."
3. Export any step as a ComfyUI graph and continue in ComfyUI for complex shots. The author, in a comment: "I still expect you'll need to finish in ComfyUI for complex shots." A commenter (Federal_Signature708) calls this out as the real value: "love that every step still exports as a real ComfyUI graph instead of locking you inside a black-box UI."

**Check**
- Each graph's output is the next graph's input, so a broken step is visible at the step boundary instead of inside a monolith. No graph contents, node names, or settings are stated in the retrieved text.
- Frame-read run evidence (2026-12-01, deep-dive frames): a fluid shot log reads "Fluid shot: 1 keyframe, 1 plate, 2 steps. About 17 s." and "Fluid shot: done in 16.9 s (12 nodes, 18 from ComfyUI's cache, 8 previews). Render: 49 frames." The plate in that frame is 960 x 512, 25 fps, 49 frames, 8-bit movie, sRGB Encoded Rec.709. The log also records "Memory freed before the model family at a time" and "This GPU holds one model family at a time."
- Frame-read export evidence: the export folder contains `composite_full_size`, `input`, `layer_full_size`, `matte`, `shot_full_size`, `source`, a `*_comfy_graph.json` file, and a `*_models.md` file. That folder layout is the export-as-graph evidence: the graph and the model list ship with the outputs.

**Why**
Exportable graphs are the anti-lock-in design: the app is a way to start a shot or run a simple one-off, and ComfyUI remains the finishing environment. Chaining on previous outputs makes the pipeline inspectable and re-runnable step by step.

## Phase 3: Work the plate types the deep dive covers

**Do**
1. Follow the deep dive's coverage, in the author's order: the install, the models, a fluid shot from a blank plate, a paint on an EXR sequence, the matte, the export, OCIO, Runpod, layers, upscale, and relight. The deep dive itself was not retrieved, so no step in this list has parameters beyond the post text.
2. Import any plate as a source plate. Paint brush strokes cannot currently be imported from another program: "you cannot import the paint brush strokes. It's on my list of feature request to add in the next version" (author, in a comment). The workaround is to export the Paint a plate workflow as a ComfyUI graph and replace the image loader there.
3. Do not expect H3 support: the author has "no intention to add support for H3 at this stage due to their highly restrictive licensing requirements", and points to the Apache 2.0 code on GitHub for anyone who wants to fork and adapt it.
4. Choose a matte strategy per paint, and check it with X-ray (author, 2026-12-01 r/vfx post): the three strategies are the object, the object with its smoke and light, or the whole shot. The matte follows what SAM can track; if it breaks, try one of the 3 matte strategies, or patch it in comp. Frame-read: the History panel shows "Matte strategy: Auto: Object and effects" for a robotic-arm EXR plate, with the Render panel listing "Edited first frame", "Shot, Track the paint, full size", "Layer, full size", and "Composite, full size".
5. Deliver plate, layer, matte, and composite in the plate's own format (author, 2026-12-01 r/vfx post): EXR in, EXR out, and ProRes 4444 XQ for movies. Untouched pixels stay identical, and "plate x (1 - matte) + layer x matte rebuilds the comp". Frame-read plate formats: an EXR sequence plate at 960 x 506, 24 fps, 121 frames, Linear Rec.709; a square plate at 1080 x 1080, 121 frames, sRGB Encoded Rec.709; a studio shot at 1024 x 1024, 24 fps, 121 frames, sRGB Encoded Rec.709. Fluid shots support multiple keyframes; plate shots support only a single start keyframe. There are no utility passes beyond the matte at the moment.

**Check**
- The import limitation is checked at the boundary: plates in, strokes not yet. The H3 decision is checked against licensing, not capability.

**Why**
A paint tool that cannot import existing paint strokes is honest about its boundary, and the graph-export workaround keeps the boundary from becoming a wall. Refusing H3 on licensing grounds, with the code open for forking, is a licence decision stated as a licence decision, not dressed up as a technical one.

## Phase 4: Respect the 4K limits

**Do**
1. Expect 4K to hit limits first in the plate workflow: processing EXR plates at 4K through the workflows needs a lot of VRAM, and without enough VRAM the run "will rely heavily on tiling/chunking to make it work which leads to seam issues" (author, in a comment). The author: "I tried my best to optimise it but it remains challenging at that resolution."
2. Expect the SeedVR2 upscale to be the second 4K limit: "the model was trained at HD, not 4K, so while I'm still using it as a 4K upscaler here, the quality output is not guaranteed at that resolution" (author, in a comment).
3. Work at HD on 16 GB; "if you want to work at 4k you definitely need more VRAM" (author, in a comment).

**Check**
- Seams from tiling/chunking and unguaranteed upscale quality are the two named 4K failure modes. No seam threshold or quality metric is stated.

**Why**
Two different limits hide behind "4K doesn't work": a memory limit (tiling seams) and a training-resolution limit (upscale quality). Naming them separately tells the artist which one they are hitting and what would fix it (more VRAM vs. a different upscaler).

## Failure modes

- **VRAM headline without a card.** "16 GB" alone hides card performance differences. Fix: always state card, resolution, and duration together (laptop RTX 4090, HD, 5 seconds).
- **Tiling seams at 4K.** Heavy tiling/chunking on EXR plates at 4K leads to seam issues. Fix: work at HD on 16 GB, or add VRAM; do not expect the tiling to be invisible.
- **SeedVR2 at 4K.** The model was trained at HD; 4K upscale quality is not guaranteed. Fix: treat 4K upscale output as unguaranteed and inspect it, rather than assuming the upscale only adds detail.
- **Strokes cannot be imported (yet).** Plates import; paint brush strokes from another program do not. Fix: export the workflow as a ComfyUI graph and replace the image loader there, until the feature lands.

## AAA studio practice

No named AAA studio was found publishing this exact Paint a plate workflow, and none is claimed here. The practices below are the production-grade versions of its three moves: a plate that stays in a real graph, a shared colour pipeline from plate to finish, and a clean-plate discipline that borrows real plate pixels before painting new ones.

- **The graph is the deliverable, not the app around it.** Foundry's Nuke Stage links pre-production through final pixels in one pipeline, using open standards (OpenUSD, OpenEXR, OpenColorIO) and a node-graph compositing environment consistent with Nuke, so content transitions from pre-production to real-time iteration on set and into post without being rebuilt. Paint a plate's export of every step as a real ComfyUI graph is the same contract at indie scale: each step's output must be loadable and re-runnable outside the served page, or the step is not finished. Sources: https://www.foundry.com/news-and-awards/foundry-announces-nuke-stage and https://www.foundry.com/products/nuke-stage
- **One colour pipeline, recorded once, from plate to wall to post.** Nuke Stage provides a linear workspace with full OpenColorIO and HDR support, and a colour pipeline that blends real and virtual elements with precise colour matching on set and carries creative decisions into post. The discipline to borrow is to record the OCIO configuration name beside every graph in the chain, and to fail a run whose graphs disagree on it. No OCIO configuration value is stated in this skill's source, and none is invented here; the gate is that the configuration is recorded and identical, not that it takes a particular value. Source: https://www.foundry.com/products/nuke-stage
- **Final-pixel discipline means deciding on set, with the plate still available for post.** ILM StageCraft on *The Mandalorian* Season 1 filmed over 50 percent of the season in camera on a 20-foot-high, 270-degree LED volume, with the camera tracked in real time so Unreal environments rendered with correct perspective and parallax, giving in-camera composites and interactive light on actors and practical sets. The parallel is Paint a plate's Finish step: SDR to HDR plus upscale is a finishing decision made on the plate, and the chained graphs must preserve the pre-Finish output so the finish can be re-decided without re-running the fluid shot or the edits. Source: https://postperspective.com/ilms-virtual-production-platform-used-on-mandalorian/
- **Paint borrows plate pixels first; invented pixels are the last resort.** The standard clean-plate method is to stabilize the shot, take still frames from frames where the background is revealed, and paint them together to remove the foreground, with a garbage matte and frame blending automating the first pass before hand painting. That order (revealed plate data, then projection or cloning, then paint) is the check on any Paint a plate stroke: a painted area that could have been sourced from another frame of the same plate is recorded as a paint choice, not as the only option. Source: https://www.nukepedia.com/knowledge/general-tutorials/written-tutorials/auto-cleanplate-for-nuke/

**Agent automation**

Write `paint-a-plate-run-manifest.json` beside every run, before declaring the run done, with exactly these fields: card name, resolution, duration in seconds, VRAM peak in MB, OCIO configuration name, the exported graph file hash for each of the three chained graphs (fluid shot, edits, Finish), tiling on or off, and the seam verdict and upscale verdict. Fail the run if any field is empty. Then run these gates in order: (1) card-plus-resolution-plus-duration gate, the manifest must name all three together, because "16 GB" alone is not a requirement; (2) chain-boundary gate, each graph's output file must exist and be the next graph's recorded input, so a broken step is visible at the boundary; (3) colour gate, the OCIO configuration name must be identical across all three graphs, or the run is not colour-consistent and is not declared done; (4) seam gate at 4K, inspect tiled EXR plate boundaries at full size and record seam pass or fail per boundary, and treat a failed boundary as a resolution or VRAM decision, not as a setting to tweak blindly; (5) stroke-import gate, record whether any brush stroke was imported from another program (currently impossible, per the author) or recreated, and if a stroke was recreated, record the graph-export plus image-loader replacement used, so the limitation leaves a reproducible workaround. No model name beyond SeedVR2, node name, or OCIO value may be written into this manifest unless it was read from the graph actually used.

## The human method, distilled

1. **Fit the headline number to a card, a resolution, and a duration.** "16 GB" only means something once the laptop 4090, HD, and 5 seconds are attached.
2. **Never lock the artist in.** Every step exports as a real graph, and the complex shot is expected to finish in ComfyUI.
3. **Name the two 4K limits separately.** Tiling seams and a model trained at HD are different failures with different fixes.
4. **State licence decisions as licence decisions.** H3 is refused on licensing, with the open code offered for forking.
5. **Ship the workaround with the limitation.** Strokes cannot be imported yet, but the graph export plus image-loader replacement is given in the same answer.

**Depth status:** PARTIAL, expanded 2026-12-01. The VRAM mechanism, the three-graph chain, the plate/stroke import boundary, the H3 licensing decision, and both 4K limits are stated exactly by the author in the post and comments. The 2026-12-01 frame review of the downloaded deep dive adds the app version, the fluid-shot timing and node counts, the plate formats, the matte-strategy panel, and the export folder layout. No transcript exists (no captions), so no spoken wording is quoted. No model names (beyond LTX 2.5 and SeedVR2), graph contents, node settings, OCIO configuration, or RunPod setup are stated. What would reach FULL: the deep-dive transcript or the repo's graph definitions. Do not invent model names, node settings, or OCIO values: none is stated.
