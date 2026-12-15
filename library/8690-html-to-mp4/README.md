# html-to-mp4

> **When AI video models fail at precise text rendering or pixel-accurate UI layout, write HTML animations instead.**

<p align="center">
  <img src="docs/hero-chat-wechat.gif" alt="WeChat-style palace-drama group chat demo" width="320">
  <br/>
  <sub><i>14s chat mockup rendered from a single HTML file — precise CJK text, avatars, and a dramatic kick-out punchline. See <a href="./examples/05-chat-wechat-style">examples/05-chat-wechat-style</a>.</i></sub>
</p>

Render HTML + CSS + JS animations to MP4 via Playwright + ffmpeg.
Zero cost per iteration. ~20-second feedback loop. 1080p quality.

Works as a standalone CLI tool, or as a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/).

[中文版 README](./README.zh-CN.md)

## Why this exists

AI video generators (Sora, Veo, Runway, Seedance, Kling) are great at cinematic
footage but fail at two things:

1. **Precise text rendering** — especially non-Latin scripts (Chinese / Japanese / Korean),
   but even English slogans and button labels come out blurry or misspelled.
2. **Pixel-accurate UI mockups** — chat bubbles, product screens, data visualizations,
   anything where "that button must be exactly there" matters.

Both of these are HTML's native habitat. This project records HTML animations
to MP4 in a deterministic, cost-free way.

| Task | Recommended |
|------|-------------|
| Real actors, real locations, cinematic motion | AI video model |
| Precise text, UI mockups, chat screens | **This project** |
| Data visualization (bars growing, numbers counting up) | **This project** |
| Logo / slogan end cards | **This project** |
| 3D product renders | Professional 3D tools |

## How it works

```
index.html (your animation)  →  Playwright headless Chromium  →  .webm
                                                                    ↓
                                              ffmpeg libx264  →  .mp4
```

Playwright opens your HTML page at a fixed viewport, records everything the
browser paints for `DURATION_MS`, then ffmpeg transcodes to H.264 MP4 with
`yuv420p` + `faststart` so it plays everywhere.

## Quick start

Prerequisites: Node.js 18+, ffmpeg, Python 3 (only if you use `overlay_slogan.py`).

```bash
# macOS
brew install node ffmpeg

# 1. Copy the template to a new project folder
cp -r template my-animation
cd my-animation

# 2. Install Playwright + Chromium (first time only)
npm install
npx playwright install chromium

# 3. Edit index.html — change the TIMELINE and styles to what you want
#    (body width/height must match VIEWPORT in record.mjs)

# 4. Record
node record.mjs

# 5. Output: ./out/output.mp4
```

## Iterating

Change `index.html` → run `node record.mjs` → new MP4 in ~20 seconds. That's the
whole loop. No cloud credits, no rate limits, no content moderation false
positives.

## What it costs

One full HTML → MP4 pass (AI drafts the animation, recorder produces the file):

> **~$1.5 – $5.5 per clip (~¥10 – ¥40)** in LLM tokens.

Based on Claude Opus 4.7 pricing ($15/M input, $75/M output) for a typical
20K – 50K input + 5K – 15K output conversation. Claude Code Max subscription
(~$100 – $200/month) caps this at a flat monthly fee if you iterate heavily.

Local compute (Chromium + ffmpeg, ~20s per render) is free. There's no
per-render fee, rate limit, or content-moderation false-positive — unlike paid
AI video stacks where every edit is a fresh paid render.

## Examples

Each example is a standalone project — `cd` in, `npm install`, `node record.mjs`.

| Example | What it shows | Size | Duration |
|---------|---------------|------|----------|
| [`examples/01-chat-mockup`](./examples/01-chat-mockup) | Messenger-style chat with messages appearing one by one and auto-scrolling | 1080×1920 | 14s |
| [`examples/02-data-viz`](./examples/02-data-viz) | Bar chart growing from 0, numbers counting up | 1920×1080 | 10s |
| [`examples/03-slogan-outro`](./examples/03-slogan-outro) | Black background, gold text fading in + subtitle | 1080×1920 | 5s |
| [`examples/04-product-ui`](./examples/04-product-ui) | App UI mock: button click → modal → content load → close | 1080×1920 | 12s |
| [`examples/05-chat-wechat-style`](./examples/05-chat-wechat-style) | WeChat-style group chat with CJK text, avatars, image bubble, dramatic kick-out flash | 1080×1920 | 14s |

## Using with Claude Code

This repo ships with a `SKILL.md` so Claude Code can use it as a skill. Copy
the repo into your Claude Code skills folder:

```bash
cp -r . ~/.claude/skills/html-to-mp4/
```

Then in any Claude Code session, just describe the animation you want — Claude
will scaffold from `template/`, write the HTML, and run the recorder.

## Key file: `record.mjs`

```js
const VIEWPORT = { width: 1080, height: 1920 };   // match your body width/height
const DURATION_MS = 16000;                         // recording length in ms
const OUT_NAME = 'output.mp4';
```

Change these three constants per project. Everything else in the file is plumbing.

## Writing the HTML (pattern)

The template uses a `TIMELINE` array for deterministic sequencing:

```html
<style>
  .item { opacity: 0; transform: translateY(30px);
          transition: opacity .4s, transform .4s; }
  .item.show { opacity: 1; transform: translateY(0); }
</style>

<div class="item" id="m1">First element</div>
<div class="item" id="m2">Second element</div>

<script>
  const TIMELINE = [
    { id: 'm1', at:  500 },   // ms since page load
    { id: 'm2', at: 2000 },
  ];
  window.addEventListener('load', () => {
    setTimeout(() => {
      TIMELINE.forEach(t =>
        setTimeout(() => document.getElementById(t.id).classList.add('show'), t.at));
    }, 300);   // 300ms delay = clean first frame
  });
</script>
```

Other patterns:

- **Scrolling chat**: translate the parent container with `translateY` when a new
  bubble overflows the viewport (see `examples/01-chat-mockup`).
- **Number counter**: `requestAnimationFrame` + linear interpolation
  (`lerp(from, to, t)`).
- **SVG line drawing**: animate `stroke-dashoffset` from `length` to `0`.
- **Growing bars**: animate `height` or `scaleY` with a CSS transition.

## Overlaying a slogan onto existing footage

`template/overlay_slogan.py` composites a Pillow-rendered PNG onto any MP4.
Use this when you have nice AI-generated footage but need a crisp text overlay.

```bash
python3 overlay_slogan.py in.mp4 out.mp4 "YOUR SLOGAN" --style=neon
python3 overlay_slogan.py in.mp4 out.mp4 "YOUR BRAND" --style=classic --sub="TAGLINE"
```

Two built-in styles:
- `neon`: bright yellow text with black stroke, tilted, bottom-aligned.
- `classic`: fullscreen dark overlay, centered gold text with decorative rules.

Edit the Python to tune fonts / colors / positions — iteration is one `python3` run.

## Common pitfalls

| Symptom | Fix |
|---------|-----|
| `Cannot find package 'playwright'` | `npm install && npx playwright install chromium` |
| `ffmpeg: command not found` | `brew install ffmpeg` (macOS) / `apt install ffmpeg` (Linux) |
| First frame is black | `DURATION_MS` too tight — the animation started before recording warmed up. Add a ~300ms delay in your `TIMELINE`. |
| Images missing in the MP4 | Don't remove the `Promise.all(document.images)` block in `record.mjs`. |
| Fonts look wrong | Set `font-family` explicitly. For CJK, include `"PingFang SC"`, `"Hiragino Sans GB"`, `"Noto Sans CJK SC"` in your stack. |
| Recording has scrollbars | Add `overflow: hidden` to `html, body`. |

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md).

## License

MIT — see [LICENSE](./LICENSE).
