<p align="center"><img src="docs/images/icon.png" width="112" alt="Stick Figure Explainer app icon"></p>

<h1 align="center">Stick Figure Explainer</h1>

<p align="center"><strong>Turn any topic into a short narrated stick-figure video.</strong></p>

<p align="center">Free · works with your AI coding assistant</p>

![The preview window showing a stick figure beside a task list and a lamp, with a play button for the narration](docs/images/preview.jpg)

## Say what you want to explain

Tell your assistant a topic. Together you agree on the script, then it draws the scenes: a hand-drawn figure who walks, carries, points and reacts, with captions to match.

## Check it, then export

Play it in your browser, pause, scrub and replay any scene. When you like it, export a vertical MP4 ready for Reels or Shorts. See finished examples in [`examples/`](examples/).

## Get started

In a terminal, run `npx skills add thiernoyunus/stick-figure-explainer --skill stick-figure-explainer`. Then ask your assistant:

> Use $stick-figure-explainer to make a narrated Reel about this topic. Let's agree on the script first.

## Build it yourself

You need [Node.js 22 or newer](https://nodejs.org/en/download) and [FFmpeg](https://ffmpeg.org/download.html). Run `npm ci` and `npx playwright install chromium`. Then `node scripts/render.mjs examples/focus` makes a video and `node scripts/preview.mjs examples/focus` opens the preview. More detail is in [`references/`](references/).

## Credit and license

MIT. Built on [Kamran Ahmed's stick-scene](https://github.com/nilbuild/stick-scene), which is kept with its original license. Fonts keep their own licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
