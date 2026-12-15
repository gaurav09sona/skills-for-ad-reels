# Animation and render

Read this when you build the film page and render it.

## The film page

- One HTML page with one 1080x1920 canvas.
- The function `window.seek(t)` draws the whole frame from the time alone. Nothing carries over from the frame before, so any second can be drawn in any order.
- Use a fixed hash for every random-looking value, such as `fract(sin(n * 127.1 + 311.7) * 43758.5453)`. A jitter of `(hash(floor(t * 12)) - 0.5) * amp` steps 12 times a second, which reads as lag.
- Animate values with time keys and named easings: linear, in-out, out, in, back (it overshoots a little, then settles), a stronger back and elastic.
- Wait for the font before the first draw, then call `seek(0)` and set a ready flag the renderer can wait for.

## Scenes

Each scene is `{t0, t1, cam, world(ctx, t), over(ctx, t)}`. The `world` function draws under the camera. The `over` function
draws in screen space, for glitches, stamps and confetti. Then the interface and captions draw last.

Never type a scene time by hand. Read anchors from the timeline: an anchor is the start of a given
word of a given line, and a cut sits 0.04 to 0.12 s before its anchor. A twist reveal can start about
0.38 s before its word. When the voice changes, the picture moves with it.

## Camera

- Keys are `[t, cx, cy, zoom]`. Draw with translate(540 + shake x, 960 + shake y), then scale by zoom, then translate by minus the centre.
- Push in on every scene, usually from 1.0 to 1.12, more on close-ups. A snap from 1.04 to 1.22 in 0.2 s marks a turn.
- Shake on every impact: a list of `[time, amplitude]` with 9 to 12 px for light beats and 22 to 36 px for slams. Each hit lasts 0.35 s with decay `(1 - d / 0.35) ^ 2`, offset `x += a * f * sin(d * 95)`, `y += a * f * cos(d * 77)`. Hits add up.
- Change the image every 1 to 3 seconds, and never hold a frame still for more than 1 second.

## Length

The film ends 0.15 s after the voice ends, then rewinds for 0.55 s. In the worked script the voice
ends at 39.7 s, the film at 39.85 s and the rewind at 40.40 s. The rewind draws the film at
`(end - 1 / 120) * (1 - k²)`, where `k` runs from 0 to 1 across the rewind, slightly before the end so
it never looks past the last scene. The frame count is `round(total * 60)`, and the sound must last exactly frames / 60 seconds.

## Render inside the browser

Render with a headless Chromium-based browser through Playwright, run from Python with uv:

1. Launch branded Chrome with `channel="chrome"` and `--ignore-gpu-blocklist`, because Playwright's own Chromium build may not encode H.264. Serve the film folder locally and open the page at 1080x1920.
2. Wait for the ready flag.
3. Configure WebCodecs `VideoEncoder` with `{ codec: "avc1.640033", width: 1080, height: 1920, bitrate: 40_000_000, framerate: 60, hardwareAcceleration: "prefer-hardware", avc: { format: "annexb" }, latencyMode: "quality" }`. Annex B is the raw H.264 layout where each piece starts with a start code. Without `avc.format: "annexb"` the chunks lack the start codes a raw `.h264` file needs. Check the config with `await VideoEncoder.isConfigSupported(config)`, then try `"prefer-software"`, then level 4.2 (`avc1.64002A`). Stop with the result if none is supported.
4. For each frame `i` at 60 fps, draw `seek(t)` at full alpha on an accumulation canvas, then `seek(t + 0.5 / 60)` at half alpha on top. That gives a light motion blur.
5. Make a `VideoFrame` from that canvas with `timestamp: Math.round(i * 1e6 / 60)` and `duration: Math.round(1e6 / 60)` in microseconds, encode it with `encoder.encode(frame, { keyFrame: i % 120 === 0 })`, then call `frame.close()`.
6. While `encoder.encodeQueueSize` is above 8, wait for the encoder's `dequeue` event.
7. Get the chunks out of the page in order, never in parallel: expose a function with Playwright's `page.expose_function("saveChunk", fn)` and pass base64 batches of about 8 MB, or post them to a small local handler written in Python with uv. Append them to one `.h264` file. Call `await encoder.flush()` before the last batch.
8. For a long render, encode 10-second parts that each start on a keyframe into `part-NN.h264`. Annex B parts join by simple concatenation, so a stopped render repeats only the missing parts.
9. Wrap the video in MP4: `ffmpeg -framerate 60 -i master.h264 -c copy master.mp4`.
10. Add the sound: `ffmpeg -i master.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart final.mp4`.

## Contact sheets

Draw the chosen times with `seek(t)`, screenshot each at 270x480 and lay them out 4 across with the
time in yellow. Print page and console errors. Look at 12 to 16 key moments:

- A caption over a face or set text
- A cut-off character
- A card over a head
- An empty corner
- A pose that reads wrong at small size

Include every beat start, each day card, the subscribe press, the counter landing at one million, the
second-turn reveal and the first and last rewind frames.

## Final checks

Check with `ffprobe` for 1080x1920, 60 fps, duration and an AAC stream. Watch it once with sound and once muted,
and let it loop once to check that the rewind joins the first frame.
