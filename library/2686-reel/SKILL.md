---
name: reel
description: Make a short video fast from a topic, idea, URL or text. Pick a library format, write videos/<slug>/reel.json (data, no code), show one plan plus one contact sheet, and on "go" render every export. Use for reels, Shorts, TikToks, LinkedIn, X or WhatsApp videos, quick explainers, launches, listicles, stats, quizzes and quotes. Use video-director instead for custom motion (maps, scale zooms, web hero loops, long explainers) or a new component.
---

# Reel: the express lane

The goal is one stop: a plan and a contact sheet, then "go". Aim for about 15-20k tokens per video.
Claude writes words and picks blocks. Scripts own the timing, layout, music, SFX, loudness and checks.
**Do not read `src/` or write TSX** on this path.

`reel` below means `reel` on PATH when Reelsmith is installed as a plugin, otherwise `./bin/reel` in a
Reelsmith checkout. If there is no workspace, run `reel init ~/reels` once, then work there.

## 1. Pick (2-3 commands, one-line outputs)
- **From a topic:** run `reel ideas --niche <word> --limit 8`, or `--q "<words>"` / `--format <id>`. Then `reel idea <id>` gives its brief.
- **From content** (URL, post, notes): read it once and pull out the claim, every number with its source, and 3-6 points. Then choose from `reel formats` by its "use when" line.
- **Custom formats** are marked `[custom]`. Use the video-director skill for those.

## 2. Write `videos/<slug>/reel.json`
- Run `reel new <slug> --format <id> [--idea <id>]`. It copies the format's example. `reel blocks <type>` gives the fields and their limits.
- Replace every string and number in the copy. The rules:
  - **Words come from the user or their content.** Never invent stats, quotes, names, prices, results or taglines.
  - **Every number needs a source.** Put it in `sources[]` (URL or citation). If a number has no source, ask for one or set `exampleData: true`; the video then labels it on screen.
  - **The hook is the claim or the result.** It must read on its own at frame 0: frame 0 is the feed thumbnail.
  - **Hero:** there is one, chosen automatically (the first stat, poster, race, quiz, chart...). Set `"hero": true` on another scene to move it.
  - **`destinations`** take ids from `presets/render.json`: `shorts`, `linkedin`, `whatsapp`, `x`, `youtube`, `web`. Every aspect they need renders from the same scenes.
- Save the file. A hook validates it on every write. Fix errors exactly as printed: `cut 13` means remove 13 characters.

## 3. Check and look once
- `reel check <slug>` prints the beat table, aspects, music and warnings. Clear the warnings that matter, especially unsourced numbers.
- `reel sheet <slug>` writes `videos/<slug>/sheet.png`: frame 0 plus every beat at 360 px, with the safe box dashed. Look at it once. Check that:
  - frame 0 reads as a thumbnail;
  - nothing sits outside the dashed box;
  - every tile is legible;
  - nothing overlaps or clips.
- In a batch, use the `reel-reviewer` agent instead of opening sheets yourself.
- Fix problems in reel.json: shorter copy, fewer items, or another block. Never touch components.
- Do **at most 2 fix rounds**, then show what is left.

## 4. The one stop
Show a plan of 6-10 lines:
- format and slug;
- length;
- each scene with its words;
- the hero;
- destinations and aspects;
- music;
- sources.

Add the sheet path, then ask: **"Reply go to render, or tell me what to change."**
This one stop replaces CLAUDE.md steps 1-4 for express formats (see "Express lane" in CLAUDE.md). Do not render before "go".

## 5. On "go"
- Run `reel ship <slug>`. It renders the masters (2x for YouTube and web landscape) and masters loudness to -14 LUFS. Then it encodes every preset, runs `scripts/check.sh` on each file and writes `videos/<slug>/README.md`.
- `--fast` skips the 2x scale.
- Report the table it prints. If a check fails, read the log path it names, fix, and ship again.
- `reel draft <slug>` (540p plus flash scan) is only needed after hand-set `seconds` timing.

## Changes after shipping
Edit reel.json, run `reel check`, run `reel sheet` only if the layout changed, then `reel ship`.
Never re-encode an export: every file comes from the master.

## Several videos
Use the reel-plan skill (planner, batches, the idea library).
