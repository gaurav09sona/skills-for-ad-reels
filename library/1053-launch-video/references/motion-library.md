# Motion library

Build a library of motion from videos the user likes, then build every launch video from it. This is the method behind OpenAI's GPT-6.3 Astra launch film: its "motion library" was "a handful of HyperFrames components", and "almost all of them were created by giving the model references to existing motion videos that we created asking it to break them down into individual scene components. Turns out it's a lot easier to show Codex how we've animated a cursor in the past than to describe how I want a cursor to move." (OpenAI, "What it's like to direct a launch video with GPT-6.3 Astra", December 2026.)

The library lives in `~/astra-motion-library/`, shared by every project: one folder per item and an index, `LIBRARY.md`.

## Build it from reference videos

Run this only when the user asks for a library ("build my motion library from these videos"). A film the user gives for one video is read in step 3 of the skill instead (`examples.md` shows how), and that video rebuilds only the moves it needs.

1. **Rights first.** Use only videos the user made or has the right to use. Take each video's motion grammar, never its content: no footage, logos, text, faces or music go into the library (`/hyperframes` references/look.md "From a reference").
2. **Start sparse.** Make a contact sheet, `ffmpeg -i <ref.mp4> -vf "fps=2,scale=480:-2,tile=6x5" lib-review/<ref>-%02d.png`, and read the sound timing with `npx hyperframes audio <ref.mp4> --json` (onsets, beats, sections). Then look closely only at the short ranges around each move you rebuild: watch them natively if your model understands video (GPT-6.3 Astra does), or make close strips around each move.
3. **List every reusable move** as a row in `LIBRARY.md`: a kebab-case name for what it does (`cursor-click-zoom`, `ui-panel-rise`, `typing-prompt-box`, `number-roll`, `match-cut-dot`), the reference file and time range, what moves from where to where, how long, the ease it feels like, what triggers it, and its sound if any. Skip moves that only work with the reference's own content.
4. **Start from the registry when it fits.** Search before writing: `npx hyperframes catalog --query "<the move, in English>" --json`. If an item is close, install it into a scratch project with `npx hyperframes add <name> --json` and retime it to the reference instead of writing from scratch (`/hyperframes-registry`).
5. **Build each move as a HyperFrames item**, by `/hyperframes-registry` references/contributing.md and references/templates.md: a **block** (a scene with its own timeline, size and duration) or a **component** (a snippet with no fixed size that joins the host's timeline). Text, colors, fonts and images are variables, so any brand can fill them. Placeholder content is monochrome (references/placeholder-material.md). A block registers its own paused timeline (references/component-quality-bar.md, X1).
6. **Match it to the reference.** Cut the reference segment with `ffmpeg -ss <start> -to <end> -i <ref.mp4> -c:v libx264 -an lib-review/<name>-ref.mp4`, then `npx hyperframes lint`, `npx hyperframes check --json`, and `npx hyperframes snapshot --at <t,...> --against lib-review/<name>-ref.mp4`. Render a short preview and watch it next to the reference segment. Fix timing, ease, overshoot and spacing until the motion reads the same, two rounds at most. Run the checklist at the end of references/component-quality-bar.md.
7. **Save** `~/astra-motion-library/<name>/`: the item's HTML and assets, `preview.mp4`, one still `preview.png`, and a `README.md` of three lines (what it does, when to use it, duration and variables). Update its row in `LIBRARY.md`.

## Use it in a launch video

- Read `~/astra-motion-library/LIBRARY.md` before you build (step 6 of the skill), so shots can be planned around moves that already exist.
- For each shot, use a library item when one fits: copy its HTML into the project's `compositions/` (block) or `compositions/components/` (component) and wire it as `/hyperframes-registry` references/wiring-blocks.md or references/wiring-components.md says. Set its variables to the site's copy, colors and fonts from `BRIEF.md`.
- No library item fits: search the registry. Neither fits: hand-build it. When a hand-built move turns out good and reusable, offer to add it to the library with steps 5 to 7.
- An empty library is fine: the skill works without it. Tell the user once, at the end, that giving one to three reference videos teaches it their style.
