---
name: reel-herramienta
description: Duke's vertical reel for presenting an AI tool / GitHub repo / product (IG Reels, TikTok, Shorts), built in Remotion on top of Split Crema. Adds a persistent original mascot that carries the stage, a full-frame takeover on the climax mechanism, a dark "value" block, stamp/banner slams with stage recoil, in-take punch cuts, and a "Comenta KEYWORD → te envío la guía" CTA. Ships the full Harvey reel source as a template plus scripts for segment-aligned transcription, cut verification and final loudnorm. Load when Duke drops a talking-head about a tool or repo, says "como el de Harvey", "reel de herramienta", or sends Spanish tech-tool reels as references. Pair with guia-pdf-dukethropic when the CTA promises a guide.
---

# Reel de herramienta

First used and approved on 2026-10-22: "Claude Harvey", `edits/claude-harvey/` (render `renders/claude-harvey.mp4`, notes in `BRIEF.md`). The refs were two Spanish reels about the Harvey repo plus Duke's own Split Crema reel.

**This extends `split-crema`. Load that skill first.** It owns the look (palette, split at y=780, seam captions, cut-the-curve LEFT seams, speaker framing, prep script) and its Workflow. This file only adds what differs. Load `motion-doctrine` before animating; its rules win.

## Edit as an editor (from `edits/CLAUDE.md`)

- Respond in Spanish and talk like an editor (beat, seam, punch-in, J/L-cut).
- Propose the cut and the beat plan, and wait for the go-ahead before building.
- Duke's new references win. Say where they clash with house rules.

## What this format adds

| Element | Spec (template file) |
|---|---|
| **Mascot carrier** | An original character made from SVG (`Mascot.tsx`, `Bat`). It enters on the tool's name with a drop and pop, then lives in the stage's bottom-left corner (`CORNER` x120 y748 s0.72) while scenes change around it. It moves on the nudge curve (0.5 s inOut), and **only toward the LEFT** (the current). To feature it on a beat, grow it in place; never send it right. Arm raises are reactions fired on the cause's frame ("YA!", "una joya", "gratis", "comenta"). Keep stage content at x ≥ 230 at the bottom so it doesn't collide. |
| **Mascot IP** | If Duke asks for a famous character (Batman, Mario…), build an evocative original instead: Harvey became a bat vigilante with a cowl, cape and an orange "H" emblem, with no DC symbol and no name. Tell him why: a reel that promotes something can get a strike. |
| **Full-frame takeover** | The mechanism's climax (Harvey: pipeline → "reuniones"). It is an overlay Sequence above the speaker (zIndex 12) whose height grows 780 → 1920 over 0.45 s inOut on the key clip. The board rides into the lower half (~y 930) and a big payoff ("Reunión" plus a calendar card with a ding) lands in the top half, with the seam caption between them. Exit is the normal LEFT seam. Use it once per reel (`scenes/Pipeline.tsx`). |
| **Dark block** | One beat where the ground flips to night (`#151412`, radial). Use it for the "lo que más me gustó / value" line (subscription, price, the gem). Enter it with a switch SFX. Use it once (`Close.tsx → Suscripcion`). |
| **Slams** | `Stamp` (rubber stamp: 1.6× → 1, back ease) and `Banner` (a diagonal black band that enters from the right) in `ui.tsx`. Use them for GRATIS / OPEN SOURCE / YA / UNA JOYA. |
| **Recoil** | Each slam kicks the stage with a decaying cosine (amp 8–14 px, e^(−14t), 0.4 s), fired on the impact frame (`IMPACTS` in `Reel.tsx`). This is causal motion, not idle shake. |
| **Punch cuts in a take** | `punches: [[srcSec, scale]]` in `cut.json`: hard framing changes inside a long take while the audio runs on, so there's a cut every 2–3 s like the refs. Never let two consecutive shots share a framing. Use 1.18–1.2 for punch lines. A hard punch on a split-off punch line ("te quedas loco") beats an animated zoom; pair it with a Z-push of the stage (`scale 1→1.07`, 0.3 s out) on the same frame. |
| **Camera with intent** | Maps and boards establish wide, then push (`scale 1→1.16`) toward the chosen items on the keyword. |
| **Staged headlines** | Never leave 2 s with only an eyebrow on screen. Waterfall the line word by word on the VO timestamps, then nudge and shrink it to make room for the payoff card. |
| **CTA** | Comments sheet ("📌 Comenta "KEYWORD"" plus generic commenters), then a dark DM card "Guía para instalar X" with 3 ticked steps, then the full-frame end card "Comenta / "KEYWORD" / Y TE ENVÍO LA GUÍA". Use one CTA only and drop alternates like "te dejo el link en la descripción". |
| **Facts on screen** | Read the tool's real README first (`curl` the raw `README.md`). Commands, prices, "sin API key"-type claims and repo names come from there. Mock data (lead names, sites, emails) is generic. |

## Workflow (deltas from split-crema)

1. **Refs:** `python3 -m yt_dlp -o "refs/ref%(autonumber)s.%(ext)s" <ig urls>` (WebFetch can't see reels). Contact-sheet them (`fps=1,scale=180:-1,tile=8x5`) and say what each one adds.
2. **Transcribe by segments:** `scripts/segment-transcribe.sh raw.mp4 .work`. Full-file Parakeet put words 7 s inside silences on the Harvey take, so never cut on its times.
3. **Prep:** `split-crema/scripts/prep-speaker.sh raw.mp4 reel/public/speaker.mp4`. **Put the real file in `public/`, not a symlink.** The bundler doesn't follow links (404 at render).
4. **Cut plan:**
   - Use head = silence_end − 0.07 and tail = silence_start + 0.08.
   - For cuts inside a sentence, read `scripts/strip.py <media> <transcript> <start> <dur>`, then confirm with `scripts/check-head.sh <media> <start> <end>`: the intended word must be first, at ~0.08 s.
   - Split clips at internal pauses over 0.3 s, except a deliberate 0.3–0.4 s comma before a climax ("Y es… una joya").
   - Present the plan and wait for the OK.
5. **Scaffold:** split-crema step 5, then copy `template/src` and `template/tsconfig.json` from this skill. The template scenes are Harvey's: reuse the components (`ui.tsx`, `Mascot.tsx`, `lib.tsx`) and rewrite the beats in **source seconds** via `sceneClock(firstClip)`. If you insert a clip, every later `clipF`/`spanF`/`sceneClock` index shifts by +1; regex-renumber them.
6. **Captions:** filter dropped words out of the transcript first (retakes, "para y no", stray "¿ah?"), then fix ASR spellings ("Cloud Got" → "Claude Code"). Edit `fix` and `KEY` at the top of `scripts/captions.mjs` and run `node scripts/captions.mjs <clean transcript> reel/src/data/cut.json reel/src/data/captions.ts`. Patch any false keyword hit (e.g. "ya te dije" ≠ "YA").
7. **SFX:** list them in `SFX` as `[group, file, frame, vol]`, with lengths in `LEN` from ffprobe. `LANES` auto-assigns each one to a free `<Track>`. **Remotion Studio throws on overlapping items in one Track**; the CLI render doesn't check, so you only see it in Studio.
8. **Verify:**
   - Run `npx tsc --noEmit`.
   - Render stills with **`--port=3123`**. Port 3000 belongs to Studio, and stills against it fail with "not a valid Remotion project".
   - Contact-sheet the stills and fix overflow (big headlines at ≥100 px clip at 1080 wide with left 230).
   - Render the audio only and run `silencedetect`; expect −14 LUFS.
   - Open Studio with `npx remotion studio --no-open --port 3000` in the background.
9. **Render (only when asked):** `npx remotion render Reel renders/<name>.raw.mp4 --codec=h264 --crf=16 --port=3123`, then `scripts/final-loudnorm.sh raw out` and delete the raw file.

## Don't

- Don't move the mascot rightward or ping-pong it. Don't make it idle-float.
- Don't use more than one takeover or one dark block per reel; they're reserved vectors.
- Don't copy the refs' illustrations or mascots, and don't impersonate the tool's brand. Use generic glyphs.
- Don't trust full-file transcript timestamps for cuts.
