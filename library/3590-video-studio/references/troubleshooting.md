# Troubleshooting: gotchas hit while building the example video (October 2026)

| Symptom | Cause | Fix |
|---|---|---|
| HyperFrames skills "missing" | They install into a project's `.claude/skills`, not `~/.claude/skills` | Run `npx skills add heygen-com/hyperframes` in the project |
| "Cannot read properties of null (reading 'getAttribute')", then check: "Timeline did not advance under seek", blank snapshots | Plain `<script src>` scene files ran before the root div existed | Scene files only register build functions; an inline script at the end of `<body>` runs them |
| Silent render | An `<audio>` without `id` | Give every audio tag an id |
| Two scenes visible at once for ~0.25 s at every cut | Leaving scene `expo.in`, entering `expo.out` on transparent layers | Same easing both sides. Don't add a solid scene background: it kills a glitch's colour fringing |
| Cards jump at a cut | A scene-wide punch-in lifted them under the corner HUD | Punch smaller (≤1.03) or remove; keep cards below the HUD (top ≥ 15 %) |
| `check` says "0 findings" but layout is broken | Layout/contrast audits are skipped when lint has an error | Clear lint first |
| `hyperframes add motion-blur` "did nothing" | It only writes a snippet in `compositions/components/` | Move its script into `lib/` and load it yourself |
| Logo traced inverted (white page with a mark-shaped hole) | potracer polarity | Pass `~arr` |
| Contact sheet tiles at the wrong times | `fps=2/3,tile` drifts | `select='not(mod(n,45))'`, then compare a few tiles with `-ss` frame grabs |
| Logo blurry at 4K | Small PNG logo | Use an SVG logo |
| Can't tell if a background agent is still working | Status says "running" either way | Check the files it writes (`git status`, `ls -lt renders`) every few minutes; nothing new in 15 min = stuck |
| Pixabay 403 | Plain downloads blocked | Python `curl_cffi`, or a real browser page + curl with browser user-agent and referer |
| `check` fails with `multiple_root_compositions: Multiple root-level HTML files with data-composition-id: index.html, square.html` | The rule greps file text; two root compositions in one folder | Check each page alone: wide via a temp copy, square via `bash tools/square-project.sh` then `check` on that folder. `render -c square.html` works fine |
| Square layout: character covers windows, pans break, headlines clip | Character box sized by height, raw pixels in a scene, `nowrap` headlines | Layout hangs off `AV.aspect` / `AV.isSquare` and the `formats` block in settings.js; square line-break variants; `--u` = 0.8 px in square |
| Closing the browser mid-render | — | Safe: HyperFrames renders with its own `chrome-headless-shell`, not your Chrome |
