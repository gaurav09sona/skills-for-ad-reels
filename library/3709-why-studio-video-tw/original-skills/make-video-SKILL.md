---
name: make-video
description: "Use this when the user wants a finished 3-minute curiosity-question explainer video made automatically in the AI2Cash Why Studio style (flat 2D stick figures with big round white heads, 16:9), e.g. \"make a video about why humans started cooking\", \"make the full video\", \"run the whole pipeline\", \"make a why video using Google Flow\", \"make today's video\". It runs straight through with no questions: topic, script, voiceover, character references, multi-shot Veo clips, thumbnail, final MP4, title, description and tags. The user names the generation tools in the request (default: Google Flow in the browser).\n"
metadata:
  version: "1.0.0"
  author: Divine Okwong (AI2Cash)
---

# AI2Cash Why Studio: make the whole video, no questions

The user asks for a video (with or without a topic, maybe naming the tools). You deliver a finished **3-minute, 16:9**
MP4 plus its thumbnail, title, description and tags.

**Fixed settings. Never ask about these:**
- Length: **3 minutes** (23 clips × 8 seconds, ~450 words). Only change it if the user's request states another length.
- Aspect ratio: **16:9**. Resolution: 1080p.
- Look: the locked stick-figure explainer style.
- Format: curiosity question, 13-section structure, still-picture clips (characters frozen, only the camera moves) with 2–3 shots each and mixed shot sizes.
- Every title and thumbnail is a question.

**References** (paths relative to this skill's base directory). Read all of them before starting:
- `../plan-video/references/style-bible.md`
- `../plan-video/references/script-formula.md`
- `../plan-video/references/video-prompts.md`
- `../plan-video/references/thumbnail-and-title.md`
- `references/generators.md`: which tools to use and how (Google Flow in the browser by default).

**Tools** (in `tools/`): `align.py` (voiceover timing per clip) and `assemble.py` (final cut).

## How this skill behaves
- **Run straight through. Do not stop to ask questions.** State the topic, tools and length in one line at the start,
  then keep going until the MP4 is delivered.
- Stop only for a real blocker: not signed in to the generation tool, no credits left, or a tool that cannot be reached.
  Then say exactly what is blocked and what is already done.
- Track progress with a task list (one item per stage). Keep narration between tool calls very short.
- Files are the truth: everything for a video lives in `why-studio/<slug>/`, so a stopped run can resume.

## Project folder
```
why-studio/<slug>/
  plan/topic.md          the question, thesis, 3 clues, sources
  plan/characters.json   [{"name": "MAYA", "role": "...", "prompt": "...", "clips": [1, 4, ...]}]
  plan/clips.json        {"title": "...", "clips": [{"id": 1, "time": "0:00-0:08", "section": "Cold open",
                           "narration": "...", "references": ["MAYA"], "prompt": "...",
                           "overlay": {"text": "3 CLUES", "pos": "top"}  (optional)}]}
  plan/voiceover.txt     clean narration, no labels
  plan/progress.json     which characters/clips are done
  plan/publish.md        titles, thumbnail text, description, tags
  characters/NAME.png
  clips/clip01.mp4 …
  audio/voiceover.wav
  thumbnail/thumbnail.png
  final/<slug>.mp4
```

## Stages

### 0. Setup (first run on a machine)
- Check `ffmpeg` and `python3`. Install what is missing.
- Create a virtual environment for the tools and install `faster-whisper` and `numpy` into it
  (`python3 -m venv why-studio/.venv && why-studio/.venv/bin/pip install faster-whisper numpy`).
- Optional: put a hand-lettered font (for example Patrick Hand from Google Fonts) in `tools/fonts/` for overlays.
  `assemble.py` falls back to a system font.

### 1. Topic
- If the user gave a topic, use it and phrase it as a question.
- If not, generate 12 ideas with the rules in `script-formula.md`, pick the strongest one yourself, and mention the
  runners-up in one line at the end.
- Write `plan/topic.md`: the question, the plain answer (thesis), the 3 clues, and the real sources (studies, sites,
  years). Only facts you are confident are real; hedge where scholars disagree.

### 2. Script and breakdown
- Write the 23-clip breakdown with the 13-section 3-minute timing from `script-formula.md`.
- Write the narration per clip: about 20 words, **never more than 22**. Follow the voiceover rules.
- In the calls to action use the channel name if you know it (from the user or an earlier video), otherwise
  "this channel".
- Save `plan/voiceover.txt` (clean) and start `plan/clips.json` with id, time, section and narration.

### 3. Cast
- 3–6 characters with short unique NAMES: the modern "you" person, the expert, and the era characters.
- Write each character's reference prompt from the template in `style-bible.md` into `plan/characters.json`.

### 4. Video prompts
- For every clip write the prompt in the format of `video-prompts.md`: short style block, 2–3 shots with mixed
  sizes, frozen characters with one slow camera move per shot, the static line, text only on cards. List the references (max 3).
- Where a clip needs readable text longer than 2 words, keep the text out of the video prompt and put it in the clip's
  `overlay` instead (added sharply in the edit).
- Save everything into `plan/clips.json`.

### 5. Voiceover
- Generate the whole voiceover in one take with the voice tool from `generators.md`. Save to `audio/voiceover.*`.
- Run `why-studio/.venv/bin/python <this skill>/tools/align.py why-studio/<slug>`. It writes `plan/timing.json`.
  If a clip's narration runs over 10 seconds, shorten that clip's words, regenerate the voiceover, and align again.

### 6. Character references
Generate each character with the tool from `generators.md` and save `characters/NAME.png`. Check each one against
the style bible before moving on; regenerate any that break the look (photo-real, 3D, extra figures, text,
busy background).

### 7. Clips
Generate every clip with its references and prompt, in order, saving `clips/clipNN.mp4` and updating
`plan/progress.json`. Then check quality:
- Extract one frame from each shot of each clip into a contact sheet
  (`ffmpeg -i clipNN.mp4 -vf "fps=1,scale=320:-1,tile=8x1" sheet_NN.png`) and look at it.
- Regenerate a clip (max 2 retries) if: the style breaks, a character does not match its reference, there is only one
  shot, a character moves, walks, gestures, blinks, talks or lip-syncs, there is garbled text, or there is nudity.

### 8. Thumbnail
- Pick the recommended title (a question) and thumbnail text (2–4 words ending in "?!") from `thumbnail-and-title.md`.
- Generate the thumbnail with the main character's reference. Save `thumbnail/thumbnail.png`, resized to 1280×720.

### 9. Assemble
- Run `python3 <this skill>/tools/assemble.py why-studio/<slug>` (add `--res 2160` only if the user asked for 4K).
- It trims each clip to its narration, slows or holds clips whose narration runs long, drops the clips' own sound,
  adds the voiceover, normalises loudness, fades out the end, and writes `final/<slug>.mp4`.
- QC: open a contact sheet of the final video (one frame every 4 seconds) and check the length is about 3:00.

### 10. Publish pack
Write `plan/publish.md`: 3 question titles (recommended first), 3 thumbnail texts, the description (hook, summary,
chapters with timestamps from `timing.json`, sources, 3 hashtags), 15 tags, and the pinned comment with the comment
question.

## Deliver
Send the final MP4 and the thumbnail, then a short message:
- the title and thumbnail text,
- the length,
- which tools made what,
- any clips that were missing or retried,
- where the publish pack is.
