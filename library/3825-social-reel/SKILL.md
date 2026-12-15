---
name: social-reel
description: Makes finished vertical reels (1080x1920 MP4, 6 to 30 seconds, smooth frame-by-frame motion, optional music) for Instagram Reels, Facebook Reels, TikTok and YouTube Shorts. Use when Akram says "reel", "video", "animation", "motion", "short", "TikTok", or wants a post turned into a video.
---

# Reels

Reels are built as motion pages and exported frame by frame, so movement is perfectly smooth. The motion must SHOW something
(a stack of notebooks building up, a custom cover being printed, an order travelling from WhatsApp to delivery), not just slide text around.

## Step 1. The idea (one or two option questions)
- Topic: from the calendar, today's post, or three suggestions.
- Length: 6 to 8 s (one beat, loops well) / 12 to 15 s (three beats, Recommended) / 20 to 30 s (a short story).
- Music: AskUserQuestion "Music?" (I'll send a track file / pick from Instagram's library when posting / no music). Instagram's web uploader
  has no music library; library music is added in the phone app at posting time. If he sends a file, put it in `brands/<slug>/music/`.
  Only music he has the rights to use.

## Step 2. Write the beats
`work/<slug>/<date>-<name>/REEL.md`: a table of beats with start time, what the viewer sees, what moves, the words on screen
(at most 14 words per beat), and why the beat exists. First 1.5 seconds must hook: movement plus the question or promise.
End on the brand and the action for 1.5 to 2 seconds. Hold each text beat long enough to read (about 0.3 s per word plus 1 s).

## Step 3. Build the motion page
`work/<slug>/<date>-<name>/reel.html` following `templates/reel.html`'s CONTRACT: `window.STUDIO_DURATION`, `window.seek(t)` that sets every
element's state as a pure function of t (easing functions, no timers, no free-running CSS animations, no random numbers without a fixed seed).
Design from `DIRECTION.md`. Text stays out of the top 250px, bottom 340px and right 150px. Real product photos can move (slow push in,
slide, reveal behind a mask). Motion: ease out on arrivals, nothing faster than about 0.35 s, one main movement at a time.

## Step 4. Check, export, look
1. `node tools/check.cjs work/.../reel.html --brand brands/<slug>` (checks 12 moments) until PASS.
2. `node tools/reel.cjs work/.../reel.html [--music brands/<slug>/music/<track>.mp3]` -> `reel.mp4` and `reel-frames.jpg`.
3. Open `reel-frames.jpg` with the Read tool: is every beat readable, does the story progress, any frame empty or cluttered? Fix and re-export.
4. Copy the finished MP4 to `out/<slug>/<date>-<name>/` with a cover frame PNG (render the strongest moment: add a still page or
   screenshot via `render.cjs` on a copy whose seek is fixed at that time).

## Step 5. Deliver
`CAPTIONS.md`: caption, hashtags, cover frame name, the music to add if posting with library audio (name and artist he picked), and
whether the file already contains music. Tell Akram in three lines; if it has no music, say so plainly.
