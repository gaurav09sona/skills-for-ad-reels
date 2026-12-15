<div align="center">

# Apple Notes Ad

**A Claude skill that turns ad copy into an Apple Notes typing-animation video ad.**

A note title and body get typed out on an iOS keyboard, then the note settles into a title card for the finish.<br>
One self-contained HTML file, a seeded timeline, and a one-command MP4 export. No video model, no API cost.

[Quick start](#quick-start) &nbsp;·&nbsp; [Use it with Claude](#use-it-with-claude) &nbsp;·&nbsp; [How it works](#how-it-works) &nbsp;·&nbsp; [Record to MP4](#record-to-mp4)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
![Claude skill](https://img.shields.io/badge/Claude-skill-d97757?style=flat-square&logo=anthropic&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-capture-2ead33?style=flat-square&logo=playwright&logoColor=white)
![ffmpeg](https://img.shields.io/badge/ffmpeg-H.264-007808?style=flat-square&logo=ffmpeg&logoColor=white)
[![Stars](https://img.shields.io/github/stars/neomorrison/apple-notes-ad-skill?style=flat-square)](https://github.com/neomorrison/apple-notes-ad-skill/stargazers)

</div>

## Why

"Notes to self, 3:14am" style ads work because they look like someone thinking out loud on their phone. Recording one for real means retyping the copy until the timing is right; asking a video model for it gets you smeared text. This skill renders the note in HTML from a short config, so the copy is exact, the pace is a single number and every render is identical.

## Features

- **iOS 17 Notes screen.** Status bar, gold nav bar with a live Done button, date line, bold title and body text, optional Dynamic Island, light theme (dark is a best-effort extra).
- **A full iOS keyboard.** Letter and numeric/punctuation layouts, shift to uppercase, key-pop balloons and the accessory toolbar.
- **Human typing rhythm.** Inter-key jitter plus punctuation, thinking and newline pauses, all from a seeded PRNG.
- **Seekable rendering.** The ad is `render(t)`, a function of milliseconds. Seek anywhere, forward or backward, and get the exact frame.
- **Intro and outro.** The keyboard slides up to start, slides down when done, and the note glides up and scales into a title card with an optional caption.
- **No network requests.** Inline SVG icons and the system font stack. Open the file and it plays.
- **MP4 export.** A Playwright recorder steps the timeline frame by frame and encodes with ffmpeg.

## Quick start

Open `assets/template.html` in a browser (double-click it or drag it into a tab). It ships with a demo ad and plays on load.

For your own ad, copy the template to a campaign file and edit only the `CONFIG` object at the top of its `<script>`. Everything below the `END CONFIG` marker is engine.

```bash
cp assets/template.html campaigns/my-launch.html
```

## Use it with Claude

Put the repo in a skills folder:

```bash
git clone https://github.com/neomorrison/apple-notes-ad-skill.git ~/.claude/skills/apple-notes-ad
# or, for one project only:
git clone https://github.com/neomorrison/apple-notes-ad-skill.git .claude/skills/apple-notes-ad
```

Then ask:

> Make me a 20-second Apple Notes style ad for my app Lunaria. It's a smartwatch, $249, ships Sept 12, hook: "notes to self, 3:14am".

Claude reads the `CONFIG` contract in the template, copies it to a new campaign file, fills in the copy, estimates the runtime and offers to preview it or record an MP4. The workflow it follows is in [`SKILL.md`](SKILL.md).

## Record to MP4

```bash
npm install
npx playwright install chromium
ffmpeg -version          # ffmpeg must be on PATH

npm run record -- --in examples/demo.html --out demo.mp4
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--in` | `assets/template.html` | Ad HTML file to record |
| `--out` | `ad.mp4` | Output MP4 path |
| `--fps` | `60` | Frames per second to capture |
| `--scale` | `3` | Device pixel scale (higher is crisper and slower) |

## CONFIG reference

| Key | Type | Description |
| --- | --- | --- |
| `seed` | number | PRNG seed. Same seed and config, same output. |
| `paceMultiplier` | number | Typing speed, see the guide below. |
| `title` | string | The note's title, typed first in bold. |
| `bodyLines` | string[] | Body lines typed in order with a return-key beat between each. `""` is a blank line. |
| `dateText` | string | Gray date line under the nav bar. Static, so recordings stay reproducible. |
| `endHold` | ms | Hold on the finished note before the outro. |
| `outro` | `{ text, sub }` or null | Fading caption at the end. `null` skips it. |
| `loop` | boolean | Restart after finishing. For preview only; keep `false` when recording. |
| `showDynamicIsland` | boolean | Show the pill at the top of the stage. |
| `theme` | `'light'` or `'dark'` | Light is the fidelity target; dark is best effort. |

| `paceMultiplier` | Feel |
| --- | --- |
| `0.75` | Relaxed, for longer and more thoughtful copy |
| `1` | Realistic human typing (default) |
| `1.5` | Snappy, fits most launch teasers |
| `2.5` | Fast, for social-first cuts under 15 seconds |

**Duration.** Roughly `total characters × 0.15s ÷ paceMultiplier + ~5.5s intro/outro + punctuation and newline pauses`. The exact figure is exposed at runtime as `window.__duration` (milliseconds).

**Copy tips.** Make the title the hook, not a label. Keep one idea per line. Aim for 15 to 30 seconds.

## How it works

**Compile once.** Every keystroke, pause, keyboard slide and caption fade is compiled up front from `CONFIG` into a flat, time-sorted event array. All randomness comes from a seeded `mulberry32` PRNG, so a config always produces the same timeline.

**Draw from time alone.** `render(t)` rebuilds the exact visual state for any millisecond by replaying events up to `t`. No wall-clock CSS transitions can drift out of sync, so the page can jump straight to any frame with `window.__seek(ms)`.

**Capture by stepping, not watching.** The recorder pauses the page's own animation loop, calls `window.__seek(t)` for each frame timestamp, screenshots the stage and stitches the frames with ffmpeg (`libx264`, `yuv420p`, `crf 18`, `+faststart`). The result is the same on a slow machine as on a fast one.

## Project structure

```
SKILL.md              skill instructions Claude follows (workflow, pacing, duration)
assets/template.html  the engine plus a demo CONFIG; copy it per campaign
examples/demo.html    second worked example
scripts/record.mjs    Playwright frame capture + ffmpeg encode
```

## Contributing

Ideas and pull requests are welcome. Good first additions: checklists and bulleted lists, a finished dark theme, pasted images, an iPad layout, a 9:16 safe-area overlay, and keyboard click audio in the export.

If this saved you a few takes in a screen recorder, a ⭐ helps other people find it.

Sister skill: [imessage-ad-skill](https://github.com/neomorrison/imessage-ad-skill) renders an iOS Messages conversation the same way.

## Disclaimer

This is an independent recreation of the Apple Notes interface for ad mockups. It is not affiliated with, endorsed by or sponsored by Apple Inc. "Apple" and "Notes" are trademarks of Apple Inc.

## License

[MIT](LICENSE)
