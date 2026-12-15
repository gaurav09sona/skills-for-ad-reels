---
name: "why-studio-video-tw"
description: "Make a finished AI2Cash Why Studio stick-figure explainer video in Taiwan Mandarin with subtitles and keyword animations that never cover the characters. Use instead of ai2cash-why-studio:make-video for Chinese or handout-based videos."
---

# Why Studio video, Taiwan Mandarin edition (evolved make-video)

This is `ai2cash-why-studio:make-video` plus what two finished videos taught us (Robinson 1950 and
"Is group data a hero or a liar?", 2026-12). It delivers a finished **~3-minute, 16:9, 1080p** MP4 with Taiwan Mandarin
narration, word-by-word subtitles and keyword animations, plus thumbnail and publish pack.

**Read first** (from the installed `ai2cash-why-studio` plugin): `skills/plan-video/references/style-bible.md`,
`script-formula.md`, `video-prompts.md`, `thumbnail-and-title.md`, and `skills/make-video/references/generators.md`.
Tools: `skills/make-video/tools/align.py`, `assemble.py`. If the user also asks for the motion-graphics style, read
the `motion-video-6-steps` skill for the overlay engine details.

## Fixed settings (never ask)
- Length ~3 minutes (23 clips x ~8 s). Change only if the user states another length.
- 16:9, 1080p, the locked stick-figure style, still-picture clips (characters frozen, only the camera moves).
- Every title and thumbnail is a question.
- Chinese source or user: Traditional Chinese text, **Taiwan Mandarin** voice.
- **Overlays (subtitles, stickers, keyword animations, thumbnail text) never cover the main character's face or body,
  or the key object of the shot.** See Stage 9b.

## How to behave
- Run straight through. State topic, tools and length in one line, then keep going until the MP4 is delivered.
- Stop only for a real blocker (not signed in, no credits, tool unreachable). Say what is blocked and what is done.
- **No invented facts.** Every number, name, date and quote is checked against a real source (web search, the
  original paper or book, the user's handout) and written to `plan/facts.md` with its URL. If a fact cannot be
  checked, cut it.
- **Reuse before you generate.** If an earlier video in `why-studio/` has a clip that fits a new clip's narration,
  copy it (prompt `REUSE <slug> clipNN`) instead of spending credits.
- Files are the truth: everything lives in `why-studio/<slug>/` so a stopped run can resume.

## Project folder
```
why-studio/<slug>/
  plan/topic.md          question, thesis, 3 clues, sources
  plan/facts.md          each checked fact + source URL
  plan/characters.json   [{name, role, prompt, clips}]
  plan/clips.json        {title, clips:[{id, section, narration, references, prompt, subject:[x0,y0,x1,y1]}]}
  plan/voiceover.txt     clean narration (subtitle version)
  plan/narr_spoken.json  spoken version (numbers as words)
  plan/kw.json           keyword animations: [clip, anchor phrase, style, params]
  plan/timing.json       clip start times from the aligned voice
  plan/publish.md        titles, thumbnail texts, description + chapters, sources, 15 tags, pinned comment
  characters/  clips/  audio/  thumbnail/  final/
```

## Stages

### 1. Topic and facts
Use the user's topic (or the handout's case) and phrase it as a question. Write `topic.md` and `facts.md`. Open the
primary source for every number you will say.

### 2. Script
- 23 clips in the 13-section structure from `script-formula.md`.
- Chinese: about 30-45 characters per clip. Keep two versions: subtitle text (Arabic numerals, English names) and
  spoken text (numbers in words, e.g. 「負零點五二六」) so the voice reads them right.

### 3. Cast
3-6 short-NAMED characters (the modern "you" person, the expert, the era characters), prompts from `style-bible.md`.
In Google Flow, character images with Nano Banana cost 0 credits.

### 4. Video prompts
- Format from `video-prompts.md`: style block, 2-3 shots with mixed sizes, one slow camera move per shot, max 3
  references.
- Video models draw text badly. Never put hex colour codes in a prompt (they get painted as text). For charts, signs
  and maps add "no axis labels, no numbers or letters, blank signs". Numbers and labels go in the overlay.
- **Leave room for the overlay:** keep the main character and key object in the middle or lower two thirds, with
  plain space (sky, wall) in the top ~20% of the frame. Say so in the prompt.

### 5. Voiceover and alignment
- Chinese: Google AI Studio speech generation, single speaker, voice **Sulafat**, direction "Taiwan Mandarin teacher
  explaining to students, gentle and lively", fed the spoken version in one take. Same voice for the whole series.
- Align with faster-whisper word timestamps, then match script to transcript character by character (difflib on CJK
  characters only, punctuation ignored) and snap each clip start to the end of the nearest silence
  (`ffmpeg silencedetect`). Write `timing.json`. Subtitle lines break at the script's punctuation.
- If a clip runs over ~10 s, shorten its words and regenerate.

### 6. Character references
Generate, check against the style bible, regenerate any that break the look.

### 7. Clips
- Default: Google Flow, Veo (Lite 720p is enough; it is upscaled in the edit), 8 s, 16:9, silent output.
- Contact-sheet every clip and look. Regenerate (max 2 retries) for style breaks, wrong character, single shot,
  moving/talking characters, garbled text, nudity.
- **Fix in the edit instead of regenerating** when only part is wrong: if the clip opens on the reference image, or
  the end contradicts the narration (wrong chart slope, an object that vanishes, a scene from another story), trim to
  the good part and hold its last frame with a slow zoompan push-in.
- For each clip record where the main character and key object are: `"subject": [x0, y0, x1, y1]` (0-1 frame
  coordinates, from the middle frame) in `clips.json`. Stage 9b uses it.

### 8. Thumbnail
- Question title + 2-4 word thumbnail text ending in "?!".
- Use a strong frame (a character with an empty thought bubble works well) or generate one with the main character.
- Put the text with a real font (Noto Sans CJK TC Black) **in empty space: the thought bubble, sky or plain wall,
  never over the face or body**. Check at 640x360 that no letter runs off the bubble or frame. 1280x720.

### 9. Base cut
Trim each clip to its narration (hold or slow when narration runs long), drop clip audio, add the voice, normalise
loudness, fade out. **No burned-in text cards** in the base cut. Contact-sheet it.

### 9b. Subtitles and keyword animations
Build an HTML/GSAP overlay page with a transparent background. Render frame by frame with Playwright
(`page.screenshot({omitBackground:true})` -> PNG -> `ffmpeg -c:v qtrle` .mov), split frames over parallel workers,
concat, then `overlay=0:0:eof_action=pass` onto the base cut (crf 19, audio copied). Font: Noto Sans CJK TC.
One subtitle line at a time; words light up as spoken.

Keyword styles: tag, source (author + year), versus (A vs B), count (number counts up), stamp, chips (3-item list),
title (big concept word). Each event starts on its anchor phrase in the voice.

**Placement rules: never block the main character or the content.**
1. Subtitles sit in the bottom band (bottom ~12%) on a solid pill. If the clip's `subject` box reaches into that band,
   keep the pill narrow and off the subject, or pick another take.
2. Every other overlay goes in that clip's **free zone**: the top band by default, otherwise the left or right third
   that does not overlap `subject`. Never centre an overlay over a face or body.
3. Big centred cards (title, big count, versus) only on concept shots with no character (plain or dark background).
   On a character shot, put them in the top band and shrink to fit (max ~25% of frame height).
4. All overlay text uses `white-space: nowrap` and a size that fits its box. A word split over two lines is a bug.
5. Do not stack an overlay on text or a chart the clip itself shows.
6. **QC every event:** grab the frame where each keyword is fully shown (not mid-animation) from the composited video,
   put them on one sheet and look. If an overlay touches a face, body or key object, or wraps, move or shrink it,
   re-render only the affected frame range, re-composite and check again before delivering.

### 10. Publish pack
3 question titles, 3 thumbnail texts, description (hook, summary, chapters from `timing.json`, sources with URLs,
3 hashtags), 15 tags, pinned comment with a question and the next episode.

## Cloud sessions (no local media access)
If the session cannot reach the generator CDN or Google directly, do all media work inside the Higgsfield
`sandbox_exec` sandbox:
- Send scripts as plain-text heredocs (never base64). Keep foreground calls under ~55 s. One background job at a
  time (15-minute limit); poll a status file. Use `size: "xl"` for renders.
- Move Flow clips: get presigned URLs from `media_upload`, open a popup on the Flow site at
  `https://flow.google.com/asb/<id>=m22#<queue JSON>` and in it fetch the clip and PUT it (header
  `If-None-Match: *`), then jump to the next id; one JS call per clip (no batching across googlevideo hosts), ~3 s
  apart; retry "Security check failed" errors. The sandbox then curls from the CDN.
- AI Studio audio: capture the TTS response in the page, build a WAV (l16, 24 kHz), and PUT it from a popup on the
  upload host via postMessage.
- Upload the final MP4, contact sheet and thumbnail the same way and deliver links. A presigned URL with
  `If-None-Match: *` works once; get a new one for a re-render.
- Chrome may have two connected browsers; ask once which to use.

## Deliver
The MP4 and thumbnail links, then a short message: title and thumbnail text, length, which tools made what, clips
retried / trimmed / reused, which facts were checked against which source, where `publish.md` is. Ask the user to
watch once for sync and volume.