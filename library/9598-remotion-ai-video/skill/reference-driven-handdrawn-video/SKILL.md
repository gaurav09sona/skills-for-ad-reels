---
name: reference-driven-handdrawn-video
description: Create a polished Chinese hand-drawn explainer video from either a Douyin/video URL or a full narration script. Use when the user asks to replicate a reference video, distill its frame-by-frame rhythm, make a Remotion or HyperFrames animation, generate matched TTS/BGM, or deliver a reusable horizontal 16:9 tutorial in the warm paper + 小C/hand-drawn style.
---

# Reference-Driven Hand-Drawn Video

Use this skill for the full production loop. The input may be a public video URL, a locally available video, a narration script, or only a topic direction. The default deliverable is one 1920x1080 horizontal MP4; make vertical only when explicitly requested.

## 1. Choose the input route

### URL route

1. Open the URL in the connected browser or a Playwright browser session and wait for the actual video element to report a real duration.
2. Inspect the page transcript, chapter list, visible captions, title, creator text and video dimensions.
3. Do not mistake a tiny `uuu_265.mp4`/loading-gradient response for the content. Douyin often puts the real video in a `blob:` stream. When direct download is unavailable, seek the real video element and capture representative screenshots at fixed times.
4. Capture at least one frame per major narration change. For a 60-180 second video, use 1 fps for broad scanning and extra frames around transitions.
5. Write a `reference-analysis.md` with: exact wording, time range, visual objects, object reveal order, character pose, mark type, caption position, transition and overlap notes.
6. Preserve the reference structure and meaning. Recreate the content with newly drawn or generated assets; do not copy creator watermarks or platform UI.

### Script route

1. Keep the user's important wording in narration. Remove only production instructions and meta notes from visible copy.
2. Split into 6-10 semantic chapters, then into short beat phrases. Each beat owns one caption and one new visual reveal.
3. Draft the storyboard before authoring the scene. Keep captions short enough to read at phone-sized playback even in a horizontal export.
4. Keep the visual style from this skill unless the reference clearly establishes another style.

## 2. Create the storyboard

For every beat record:

- `id`, `chapter`, `stage`, `narration`, `caption`, `target_duration`
- presenter side and action: point, hold book, inspect, think, write, push, walk, celebrate
- new visual elements and their exact target bounds
- arrow/circle/underline path and its target
- whether the previous elements remain on screen

Use progressive accumulation: a new beat must not reset the canvas unless the story deliberately changes chapter. Prefer one large diagram per chapter over a grid of unrelated cards.

## 3. Build visual assets

Use Minimax `image-01` when a custom character or bitmap prop materially improves the shot. Generate poses separately with the same identity prompt. Keep the background flat white or a simple removable chroma color; do not ask the image model to render dense Chinese labels. Put all Chinese text in Remotion/HyperFrames.

Recommended pose set: pointing, holding a book, magnifying, thinking with notes, pushing a manuscript stack, writing on the floor. Generate at least four usable poses and keep them in `public/presenter-minimax/` or the active asset folder.

Run background removal locally, inspect alpha, then boost contrast/alpha only if the ink disappears against the paper. If the API is unavailable, use deterministic SVG/HTML line art as a fallback; never block the entire render on a bitmap endpoint.

## 4. Author the animation

Use Remotion for the final MP4 when the project already uses Remotion. Use HyperFrames concepts and checks for seek-safe motion and storyboard validation.

Non-negotiable motion rules:

- Every beat is seek-safe and deterministic. Use `spring`, `interpolate` or a single paused timeline; never use wall-clock timers or unseeded randomness.
- Keep old elements visible while the new element enters. Use spring pop, side slide, waterfall reveal and SVG `strokeDashoffset` draw-on.
- Animate transforms/opacity/paint, not layout width/height tweens.
- Use authored target boxes. Circles hug the target with a small pad; arrows terminate at the actual object, not an approximate center.
- Keep the presenter in a reserved margin and move her/him between beats. Add a restrained breathing/lean/hand motion; do not rely on one global shake.
- Keep a fixed bottom caption strip. Use large outlined type, dynamic font sizing and a fixed safe height. Never put production directions, prompt text or generation notes in the video.
- Check every chapter for overlaps before rendering the full video.

## 5. Generate and sync audio

Use `zh-CN-XiaoyiNeural` by default with `rate=+8%`, `pitch=+8Hz`. Generate one MP3 per beat, probe each duration with `ffprobe`, add a small tail, and derive the scene duration from the audio. If the reference is faster, use one documented playback-rate multiplier consistently for both the audio and beat durations. Never reuse an old audio directory silently.

Use the fixed local BGM at `volume=0.08`, loop it under the narration, fade in/out over a few frames, and verify the final AAC mix with `ffprobe` and `volumedetect`/`ebur128`.

## 6. Validate before delivery

1. Bundle/list the Remotion composition.
2. Render representative stills at chapter starts, late-stage reveals and scene transitions.
3. Inspect type size, clipping, alpha halos, character bounds, caption safe area, arrow endpoints, circles and duplicated marks.
4. Render the full MP4 with `NODE_OPTIONS=--max-old-space-size=8192` and `--concurrency=1` for stable memory use.
5. Run `ffprobe` and a black-frame scan. Check that the video has one video stream and the expected AAC audio stream.
6. Create a contact sheet at 8-10 second intervals and inspect it as one continuous storyboard.
7. Copy only the accepted MP4 to the final directory. Keep source assets and the active timing data; remove temporary renders from a teaching copy.

## Failure modes to avoid

- Reusing the previous job's narration or `audio-chatgpt-beginner` folder.
- Treating a platform placeholder video as the reference.
- Making one static image per scene instead of staged drawing.
- Letting the generated character cover the diagram or captions.
- Asking an image model to render Chinese labels inside a diagram.
- Rendering before checking the late-stage frame, where text overlap usually appears.
- Claiming the source audio was downloaded when the local reference has no audio; generate a fresh narration and state that clearly.
## Fixed character assets

The host "小C" is locked to the six hand-drawn watercolor girl poses stored locally at `public/presenter-minimax/`: book / think / write / push / magnifier / point (each `-strong2.png` variant is transparent-background). 任何新作品都必须复用这六张图，**不要在 outline / caption / 角色动作里指定其他形象**，也不要让 image 模型重新生成。如果需要新姿态，先用同一份 prompt 在这套图风格里加一张新的 `-strong2.png`，再回到 SkillGuide.tsx 的 `PRESENTER_BY_CHAPTER` 里登记。

## Why this matters

- 多条作品之间的视觉一致性靠的就是同一份角色资源；不同步就会出现"小人在变"的违和感。
- 资源是本地的，不依赖任何在线 API，断网或 endpoint 挂了也能渲染。
- 学员上手时只改 `PRESENTER_BY_CHAPTER` 这个映射表，姿态图永远不动。

## BGM 响度（重要约定）

BGM 的响度**靠文件本身保证**，不要靠渲染时的 `volume` 系数。

- 标准 BGM 文件：`public/bgm/default-tutorial-bgm.mp3`（已经在仓库里）。
- 文件已用 `loudnorm I=-30 LUFS` 处理，物理响度：
  - `mean_volume ≈ -32 dB`
  - `max_volume ≈ -17 dB`
- 渲染时 `<Audio src={...} loop volume={fn} />` 的 `fn` 只返回 `[0,1]` 的淡入淡出曲线（`Math.min(fi, fo)`），**不要再乘 `0.08` 这类系数**。
- 出片后再用 `ffmpeg -af volumedetect` 验证：目标 `mean_volume ≤ -25 dB` 且 `max_volume ≤ -3 dB`（语音峰值不削波）。

如果学员想换 BGM，新文件必须先经过同等 `loudnorm` 处理再放到 `public/bgm/`，否则要么被语音压住，要么盖过语音。

