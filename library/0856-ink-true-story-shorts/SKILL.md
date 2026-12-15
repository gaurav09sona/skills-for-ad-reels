---
name: ink-true-story-shorts
description: Make vertical animated true story shorts for a faceless YouTube channel in Subclip. 2D hand-inked caricatures in painted worlds, a camera that never stops, a calm narrator, short character lines and yellow 1 to 3 word captions. Use when the creator wants story shorts, true story animation, an animated true story about history, survival, crime, heroism or money, 2D animation AI with consistent characters, or the caesarscales Zelva Style Kit workflow (Higgsfield, Nano Banana, Seedance or Wan) run inside Subclip. Covers topic, hook and script, voice, word timing, shot list, character sheets and locations with Nano Banana, clips with Seedance 2.5 or Wan 3, captions, sound design and export.
---

# Ink true story shorts (Subclip edition)

A true story with an ironic twist, told in 60 to 105 seconds of vertical 2D ink animation. One calm narrator, a few short character lines, a picture change about every 2 seconds, yellow captions low in the frame, music that drops out right before the punchlines. Everything is made and assembled in Subclip; the creator can open the project and change any part.

```
TOPIC -> 1 Story and hook -> 2 Script approved -> 3 Voice -> 4 Word timing -> 5 Shot list
      -> 6 Style key, sheets, locations -> 7 Start frames and clips -> 8 Captions -> 9 Sound -> 10 Review and export
```

## When to use

- The creator wants story shorts for a faceless YouTube channel, TikTok or Reels: real events, one protagonist, a twist ending.
- The creator asks for 2D animation AI with characters that stay the same across clips, or an animated true story in an inked caricature look.
- The creator has the original Zelva Style Kit and wants it to run on Subclip tools instead of Higgsfield and local scripts.

Hand over when the job is something else: `faceless-channel-video` for faceless episodes in an editorial collage look, `dark-story-reels` for creepy greyscale "He did X" reels drawn in code at no credit cost, `cartoon-episodes` for a recurring cartoon show, `wan-animation-styles` for one photo restyled and animated, `history-i-guess` for deadpan history with a globe. See `references/overlap.md`.

## Ground rules

- Copy a format, never a channel. Write your own story, your own characters and your own shots. Never give another channel's frames, clips, characters or logos to a model as references. Real people are drawn as new caricatures from the facts (age, build, era clothes).
- True stories only. Check every fact against two independent sources before the voice is made.
- Violence stays implied or cartoon red. No gore. Deaths happen off screen or are shown through faces.
- No greeting, no "in this video", no call to action, no channel name in the story.

## Before you start

1. Read the installed Subclip skills with `read_subclip_skill`: `subclip-video-editor` first, then `subclip-ai-generation`, `subclip-tts`, `subclip-dynamic-captions`, `subclip-music-generation` and `subclip-export` as the film needs them. Follow the live tool schemas when they differ from this file.
2. Create or reuse one project with `create_project` at 1080 by 1920 (9:16). Pass the same explicit `projectId` on every call that accepts one. Make one timeline edit at a time and re-read the lane after each edit (`get_project_outline`, `read_project_section`). For anything the creator attached, read `get_media_context` first.
3. Images: offer the creator's own signed-in Codex CLI (GPT image generation, no Subclip credits) first and bring each file in with `import_external_media`. If Codex is not available or the creator picks Subclip, use Nano Banana through `generate_ai_media` (the kit names Nano Banana 3; use the newest Nano Banana in `list_ai_models`, for example `nano-banana-2.1`). Ask once and remember the choice.
4. `get_ai_credit_status`, then `list_ai_models` for image, video, speech and audio. Quote before every paid stage (see `references/subclip-workflow.md`). Never ask for an API key, never sign in for the creator, never run the kit's scripts.

## Step 1: Story and hook

Read `references/story-and-hook.md`. Look at recent outlier shorts in the true story niche (views far above the channel's average) and offer 5 topics. For each: the outlier it comes from, why it worked (paradox, cute and dark, revenge, money), the one protagonist, the impossible situation, the twist, and the one funny moment. The creator picks one. Write 5 hooks in different shapes and pick the one with the strangest concrete detail.

## Step 2: Script

Same reference file. 230 to 290 words for a full short (about 95 s at 160 words a minute), or 50 to 70 words for a 20 to 25 s cut. Present tense, sentences of 3 to 12 words, every sentence one picture. Mark each line with who speaks it and mark punchlines as beats. Check the list at the end of the reference, show the script and the title (Title Case, one emoji at the end) and wait for approval. Nothing is voiced or generated before that.

## Step 3: Voice

Read `references/sound-and-captions.md`. The narrator is a calm, warm, low male storyteller voice; each speaking character gets a different voice that fits age, size and mood.

- Free and for tests: `list_local_voices`, `generate_local_speech` (one call per line or per two short lines; a whole script in one call can time out), `import_generated_audio_to_timeline`. Pick a low male voice such as `javert` for the narrator. The local voice leaves 1 to 2 s pauses between sentences, so plan to tighten them.
- Cloud, as in the kit: the kit used ElevenLabs. Offer `get_voice_samples`, let the creator pick, `set_approved_voice`, then `generate_speech` with an ElevenLabs model from `list_ai_models` (for example `elevenlabs-v3`) and `import_speech_to_timeline`. One take per line; do not re-roll a take for taste.
- Place the lines back to back on the timeline. First word at 0.00 s. Gaps longer than about 0.35 s get closed up, except a pause of about 0.8 s before a marked punchline. To tighten, find the speech and pause ranges in each line (the waveform, or a reference transcription), import the same file once per sentence and set each copy's `sourceStartTime`, `sourceEndTime`, `startTime` and `endTime` with `update_audio_item` (pass `extendProject: true` once you pass the project end). In our test this took 32 s of local speech down to a 23 s cut. The voice is the clock for everything after this.

## Step 4: Word timing

`transcribe_project` in `mode: "local"` with the narration `audioItemId` (one item per call, wait for `get_transcription_status`). When the voice is many short trimmed pieces, `allTimelineClips: true` transcribes them in one job and worked in our test. Local Whisper drops punctuation and misspells names (it wrote "Jessup" for "Jessop"): put back every comma and full stop and fix names and numbers to the script with `update_caption_words`. Check the pace: about 2.7 words a second. Keep this word list; the shot list and captions are timed to it.

## Step 5: Shot list

Read `references/style-numbers.md` and `references/camera-and-clips.md`. Cut the voice into clips of one or two sentences (4 to 8 s each). Each clip holds 2 to 4 shots of 0.5 to 2.5 s, joined by whips, crash zooms or a crane up. Per shot write: clip, start and end on the timeline, shot type, camera move with direction and speed, transition in, sound on the cut. Mark 1 to 3 music stop-downs before punchlines. Make sure the plan has at least 3 face reactions in extreme close-up, 1 top-down, 1 macro insert, 1 low angle walk toward camera, and that the hook picture comes back at the climax. Show the shot list and the cost quote together.

## Step 6: Style key, character sheets, locations

Read `references/look-and-prompts.md`. Pick one of the three looks for the whole video (flat print, cinematic lit, soft pastel).

1. Style key: one original 9:16 scene in the look block, no people, no text. Make 2, pick 1. It is the first reference for everything after.
2. Character sheets: one per speaking or recurring character (6 at most), 16:9 on plain white: front, three-quarter and three expressions. Style key as a reference. The creator approves every sheet.
3. Locations: one 9:16 painted set per place (4 to 8), no people, each with its own colour of light that never changes.

With Nano Banana pass earlier images as `sourceAssets` with `role: "reference"` (they must be in the project first). With Codex, attach the same files to the Codex prompt.

## Step 7: Start frames and clips

Read `references/camera-and-clips.md`. Choose a route per clip and say which in the quote:

- Start frame route (default, cheapest): a 9:16 start frame per clip made from the sheets and the location (Nano Banana or Codex), then `generate_ai_media` kind video with `wan-3` (the kit's HappyWan is not in Subclip; Wan 3 is the closest) and the frame in `sourceAssets` with `role: "start_frame"` (tested: Wan 3 takes one image and uses it as the first frame). The start frame keeps the cast on model. One good start frame can feed two clips with different actions and camera moves; in our test Wan 3 even added its own whip cut inside a 4 s clip when the prompt asked for two shots.
- Reference route: `seedance-2.5` with the style key, location and sheets as `role: "reference"` images and no start frame (on Subclip's Seedance 2.5 a start frame cannot be combined with references). Use it when a clip needs a character from an angle no start frame shows.

Write each clip prompt as timed shots with whips between them (`SHOT 1 (0.0 to 1.4 s): [shot], WHIP RIGHT TO SHOT 2 (1.4 to 2.8 s): [shot]`). Camera never stops; foreground passes beside the lens, never through objects; keeps moving until the last frame. Ask for no music and no text. Pass `generateAudio: false` unless you want the model's sound effects. Draft at 480p, check the first clip against the sheets before generating the rest, re-roll a miss once with the problem named, then make keepers at 720p if the budget allows. Keep every operation ID, poll `get_ai_operation`, import with `import_ai_operation_to_timeline`, and set each shot's window with `update_media_item` and `trim_media_item`. A clip can feed several shots: import it again and trim each copy.

Shots you do not animate get a native push-in or lateral drift with `add_media_keyframe` (`sourceZoom` from about 1.3 to 1.5, or `focusX` / `focusY` moving across the picture), never a still frame. Crops of a 9:16 start frame read well. Crops of a white-background character sheet break the painted look and are hard to frame on a 9:16 canvas; make one more painted start frame instead (about 4.3 credits; in our test two extra stills fixed exactly this), or reuse a moment of a generated clip.

## Step 8: Captions

Read `references/sound-and-captions.md`. Captions come from the step 4 transcription. Apply the measured look with `update_caption_style`: `font: "Poppins"`, `fontWeight: 800`, `textColor: "#EEC10C"`, `strokeColor: "#151618"`, `strokeWidth` about 11 percent of the text height, a soft dark shadow, `positionY` about 78 with `verticalAnchor: "top"` so the block centres near 80 percent, size about 4 percent of the frame height (about 68 px on 1920), `highlightMode: "none"`, `animationTextType: "pop"` with a fast speed. Group words into pages of 1 to 3 (4 at most), broken at commas, full stops and before "and", "but", "so", with `arrange_dynamic_caption_pages`. Keep punctuation, write numbers as digits. Check `view_current_frame` at three caption moments: nothing over a face, nothing outside the safe area.

## Step 9: Sound

Same reference. Every cut gets a sound: whoosh on whips, orchestral hit on hard cuts and reveals, boom on scene turns, reverse swell into a reveal, small pop on comic beats. Find them with `search_public_audio` (source `sfx` or `freesound`, CC0 or CC BY only, credit CC BY) and import with `import_public_asset_to_timeline`. If nothing fits, `generate_music` with `elevenlabs-sound-effects` makes one effect after a quote. Music: a new pizzicato and orchestral percussion bed per video, from `search_public_audio` or `generate_music` (instrumental) after a quote. Set levels with `update_audio_item`: music about 9 dB under the voice, ducked further under character lines; effects 3 to 10 dB under the voice; music muted for 0.3 to 1.6 s at each stop-down (split the music into items and leave the gap); music fades in the last 0.8 s. Video ends 1 s or less after the last word: `set_project_duration`.

## Step 10: Review and export

`get_timeline_contact_sheet` across the whole film, then `view_current_frame` at the hook, each cut you doubt, the comic beat, the climax and the last second. Run the checklist in `references/style-numbers.md`. You cannot hear the mix: tell the creator which moments to listen to. Export only when asked: `get_export_configuration`, `list_render_queue`, then `export_video` once, and `get_export_status`. Record the topic, look, voices, models, credits and open issues with `update_project_director_brief` and `write_session_summary`.

## Cost

Quote with `estimate_ai_generation` for the exact inputs. Examples from the catalog in December 2026 (the live catalog wins): Nano Banana 2.1 at 2K is about 4.3 credits an image; Wan 3 is about 2.1 credits a second at 480p and 4.3 at 720p; Seedance 2.5 is about 8.7 a second at 480p and 19.7 at 720p, about four times that with a video reference. A full 95 s short: about 6 images for sheets and sets (26), 15 start frames (64), 15 Wan 3 clips of 5 s at 480p (160), plus music if generated. Local voice, captions and public sound effects cost nothing. Codex images cost no Subclip credits.

## Reference

- `references/story-and-hook.md`: topic choice, hook shapes, beat map, devices, closers, script check.
- `references/style-numbers.md`: the measured numbers (length, pace, shot length, cuts, camera moves, colour, loudness) and the final checklist.
- `references/look-and-prompts.md`: three looks, prompt blocks, sheets, sets, shot recipes, what to avoid.
- `references/camera-and-clips.md`: how the camera is made to move, routes per model, clip prompt skeleton, what failed in the kit's tests.
- `references/sound-and-captions.md`: voice casting, caption spec, effects on cuts, music and stop-downs, levels.
- `references/subclip-workflow.md`: tool map from the kit to Subclip, budget formula, operations.
- `references/overlap.md`: neighbouring community skills.
- `examples/violet-jessop-test.mp4`: the first 10 s of our own 23.6 s test short (Violet Jessop, three sinking ships), made with this skill in Subclip for 32.73 generation credits. `references/subclip-workflow.md` lists what the test changed.

## Credit

Adapted for Subclip from the Zelva Style Kit by caesarscales (https://x.com/caesarscales, https://zelvastyle.pages.dev/, post https://x.com/caesarscales/status/2130447106364276810), license Not stated. Rewritten in our own words; the kit's frame studies and cast images are not included. Not affiliated with any channel the kit studied.
