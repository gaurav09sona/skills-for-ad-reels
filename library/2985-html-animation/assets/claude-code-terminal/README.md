# Claude Code terminal

A recreation of a Claude Code session in a macOS terminal window, for animations that show an AI agent working. The colors, font, mascot header, prompt block, tool-call bullets (`●` / `⎿`), spinner and status bar were sampled from real Claude Code screen recordings (`reference/`).

It is seek-driven: `term.render(ms)` sets every element from the timestamp alone (no timers, no CSS animation), so it works with h2v's seek driver at any concurrency. `term.play(ms)` autoplays it for browser preview or play-driver recording.

| File | What it is |
|------|------------|
| `claude-code.css` | Look. Every color is a `--cc-*` custom property. |
| `claude-code.js` | `window.ClaudeCode`: `create()`, the event script, `render()`. No dependencies. |
| `JetBrainsMono-Regular.ttf`, `OFL.txt` | The terminal font (SIL OFL 1.1; keep `OFL.txt` with any copy of the font). |
| `example.html` | A 13 s session at 1920×1080 (open from disk). |
| `reference/*.jpg` | Frames from real recordings, for fidelity checks. Not for shipping. |

## Usage

```html
<link rel="stylesheet" href="claude-code.css">
<div id="term"></div>
<script src="claude-code.js"></script>
<script>
  const term = ClaudeCode.create(document.getElementById('term'), {
    width: 1000, height: 900, fontSize: 18, cwd: '~/Projects/app',
  });
  term.script([
    { at: 0,    type: 'header' },
    { at: 400,  type: 'prompt', text: 'Run the tests and fix what fails.', submitAt: 1600 },  // typed
    { at: 1700, type: 'spinner', verb: 'Pondering', end: 6000, tokens: [0, 2100] },
    { at: 2200, type: 'tool', name: 'Bash', args: 'npm test', resultAt: 3200,
      result: ['Tests: 1 failed, 41 passed'] },
    { at: 4000, type: 'text', text: 'One test expects the old date format. Updating it.' },
    { at: 6000, type: 'done', verb: 'Worked', secs: 43 },
  ]);
  function draw(ms) { term.render(ms); }        // don't call this `seek` (see below)
  window.seek = async ms => { await ClaudeCode.ready; draw(ms); };
  draw(0);
  if (!window.__SCRUB__) ClaudeCode.ready.then(() => term.play(8000));
</script>
```

Don't name your own top-level function `seek` and then assign `window.seek = async ms => { …; seek(ms); }`: a top-level function declaration *is* `window.seek`, so the wrapper calls itself forever and the page hangs.

`term.root` is the window element: position, fade or move it from your own `seek`. Its size is fixed by `width`/`height`; to make it bigger, raise `fontSize` (chrome and spacing scale with it) rather than CSS-scaling it.

### Options (`ClaudeCode.create(container, options)`)

| Option | Default | |
|---|---|---|
| `width`, `height` | `900`, `640` | Window size in px. |
| `fontSize` | `18` | Terminal font size. Line height is `round(fontSize × 1.375)`; the column count (`term.cols`) follows from width. Keep ≥ 18 at 1080p. |
| `title` | `'◐ Claude Code'` | Title-bar text (the terminal tab title). |
| `keys` | `'⌥⌘1'` | Terminal shortcut label in the title bar; `''` hides it. |
| `version`, `model`, `plan`, `cwd` | `'2.1.296'`, `'Opus 5.5 (1M context)'`, `'Claude Max'`, `'~/project'` | Header lines. Set them to what the real session showed. |
| `mode` | `'bypass'` | Status bar: `bypass`, `acceptEdits`, `plan`, `default` (`? for shortcuts`), `none`, or raw HTML. |
| `theme` | `'dark'` | `'light'` exists but is approximated, not sampled. |
| `appear` | `140` | ms a new transcript line takes to fade and grow in; `0` = instant, like a real terminal. |
| `typeCps` | `38` | Typing speed for typed prompts. |

### Events (`term.script([...])`)

Each event has `at` (ms). Optional on transcript events: `id` (target for `highlight`, or `term.find(id)`), and `gap` (blank line before; default `true`, `false` for `lines`).

| `type` | Fields | Draws |
|---|---|---|
| `header` | `version`, `model`, `plan`, `cwd` (override options) | Mascot + "Claude Code vX", model · plan, cwd. |
| `prompt` | `text`, `submitAt`, `mode`: `'type'` (default) / `'paste'` / `'instant'`, `cps`, `pastedLines` | Text in the input box (typed, or `[Pasted text #1 +N lines]` with "paste again to expand"), then at `submitAt` the gray `❯` prompt block. Omit `submitAt` to leave it in the input. Not markdown-rendered. |
| `tool` | `name`, `args`, `result` (lines), `resultAt` (default `at + 700`), `status`: `'ok'` / `'err'` | `● Name(args)`; the bullet blinks gray while running, then turns green (red for `err`) as the `⎿` result lines appear. |
| `tool` (group) | `text`, `textDone`, `resultAt` | A collapsed group: `● Searching for **2** patterns…` while running, then a gray summary (`Searched for 2 patterns, read 1 file`) without a bullet. Same line count for both. |
| `text` | `text`, `bullet` (default `true`) | Assistant message: `●` + word-wrapped prose. `**bold**`, `` `code` ``, `\n\n` paragraphs, `1.` / `-` list items with hanging indent. |
| `summary` | `text` | Gray indented line, e.g. `Called playwright 2 times`. |
| `done` | `verb` (`'Worked'`), `secs`, `suffix`, or `text` | `✻ Worked for 1m 36s · done 3:34 PM`. |
| `lines` | `lines`: HTML strings or `{ html, cls }` | Raw lines, escape hatch for anything else. |
| `spinner` | `verb` or `verbs: [[ms, 'Verb'], …]`, `end`, `elapsed: [s0, s1]`, `tokens: [n0, n1]`, `ease: 'inOut'`, `thinking` | `✻ Verb… (1m 10s · ↓ 5.3k tokens)` above the input box. Without `elapsed` the clock is real time; with it, the clock runs from `s0` to `s1` across `at…end` (a time skip). |
| `title` | `text` | Title-bar text from `at` on (e.g. `◐ Fix login` while working, `✳ Fix login` when done). |
| `mode` | `mode` or `html` | Status bar from `at` on. |
| `highlight` | `target` (an `id`, or `data-cc-id` in your HTML; the header has `model` and `cwd`), `until`, `fade`, `dim` (0–1) | A `--cc-hl` wash on the target, fading in and (at `until`) out; `dim` fades everything else back. |

Tool `result` lines are strings (gray), `{ html }`, or diff rows `{ n, sign: '+' | '-' | ' ', code }` drawn on the diff backgrounds. Result lines don't wrap (they clip, as Claude Code truncates them); pre-wrap long ones yourself.

The transcript grows from the top and scrolls once it fills the window, as the terminal does.

### Colors

Remap any `--cc-*` property on `:root` (or on one `.cc` for a single window). At minimum, a host with its own accent should set `--cc-hl` (the highlight wash), e.g. `--cc-hl: color-mix(in srgb, var(--accent) 34%, transparent)`. Leave the terminal colors alone unless the brief asks for it; they are what makes it read as the real thing.

## Inlining into a single-file animation

Animations are self-contained single files. Paste `claude-code.css` into the `<style>` block and `claude-code.js` into a `<script>`, and replace the font `url(...)` with a data URI:

```bash
D=~/.claude/skills/html-animation/assets/claude-code-terminal
python3 - "$D" <<'EOF'
import base64, sys, pathlib
d = pathlib.Path(sys.argv[1])
font = base64.b64encode((d / 'JetBrainsMono-Regular.ttf').read_bytes()).decode()
css = (d / 'claude-code.css').read_text().replace(
    "url('JetBrainsMono-Regular.ttf')", f"url(data:font/ttf;base64,{font})")
print('<style>\n' + css + '\n</style>\n<script>\n' + (d / 'claude-code.js').read_text() + '\n</script>')
EOF
```

That prints a `<style>` + `<script>` pair (about 380 KB, almost all font) to paste into the animation's `<head>`. Keep a comment in the file crediting JetBrains Mono (SIL OFL 1.1).

## Fidelity rules

- **Copy real output.** Take prompt text, tool names and arguments, result lines, spinner verbs and finish lines from a real session (a recording, a transcript, or a fresh run), and set `version`, `model` and `cwd` to what it showed. Shorten by cutting whole lines, not by rewording them.
- **Don't invent UI.** Use only what Claude Code draws: no progress bars, badges, panels or cards inside the terminal. Annotations go outside the window, or use `highlight`.
- **Legible:** `fontSize` ≥ 18 at 1920×1080 (≥ 12 at 1280×720). For more text, use a bigger window, not a smaller font.
- **No secrets.** Check paths, usernames, hostnames and tokens in anything you copy; `~/...` paths are fine.
- When in doubt, compare a rendered frame against `reference/` side by side.

## Reference frames

`reference/` holds three downscaled frames from real Claude Code recordings (dark terminal, Claude Code v2.1.296): `1-header-prompt-spinner.jpg` (header, submitted prompt, spinner, input box), `2-tool-calls-diff.jpg` (tool calls, `⎿` results, diff rows, gray summaries, spinner with tokens, status bar), `3-finished-status-bar.jpg` (assistant message with list, `✻ Worked for…`, status bar).
