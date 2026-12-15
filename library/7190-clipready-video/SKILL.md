---
name: clipready-video
description: Turn an idea or research into a talking-head video plan (short vertical or long horizontal) (script, hooks, beats and sources) and send it to the ClipReady iPhone app to record. Use when the person asks for a ClipReady video, a 30, 60 or 90 second video plan or a 5 to 20 minute one, a skit, or to see or send their ClipReady drafts.
---

# Make a video plan for ClipReady

Use this when the person wants to make a short vertical video (30, 60 or 90 seconds) or a long horizontal one (5 to 20 minutes) they will record themselves in the ClipReady app.

The tools come from the ClipReady connector bundled with this plugin. The first time, the person connects it: Claude opens the ClipReady sign-in page, and they type a code from the ClipReady iPhone app (Settings, Connect an AI agent, Get a code).

1. Agree the topic, the length and who it is for. If they gave their own words or notes, keep their wording.
2. Write the script: what they will say, out loud, in plain sentences. Never invent personal experiences, results, quotes or numbers. Every number or name must come from the person or from a source you will attach.
3. Call `start_clipready_video` with the title, length and script.
4. For each fact that needs proof, find a public page that states it and call `attach_sources_to_clipready_video` with the URL and a short note of the fact. Use the returned receiptId on that fact's beat.
5. Write the plan and call `set_clipready_plan`: 4 beats for 30 s, 6 for 60 s, 8 for 90 s. Each beat's scriptSpan is copied exactly from the script, in order, covering all of it; each point is a short spoken cue. Add 1-3 hooks made of the script's own words; the first is the one shown. A hook is the reason to want the explanation, not the start of it: open on the tension (what changed, what it costs, what most people get wrong), say it straight to the viewer in one sentence of about 16 words or fewer, and skip warm-ups ("so", "today I want to"), news-first openers and hype words. Give the options different angles, not three rewordings. If the tool lists problems, fix all of them and call it again.
6. Call `preview_clipready_video` and show the person the hook and beats. Fix anything it flags.
7. Only when the person says to send it, call `send_clipready_video`. Tell them it is waiting in the ClipReady app on the home screen, under Waiting for you (Plans from your agent). They can delete a plan there by holding it.

Long horizontal videos (5 to 20 minutes): pass seconds 300, 600, 900 or 1200 to `start_clipready_video`. The plan is 1-20 beats with role `section`, each titled with at most 8 of that section's own words, with optional receiptIds.
Numbers you measured yourself (a benchmark you ran): attach them with `attach_measurements_to_clipready_video` (what, how, and rows of label and value) and cite its receiptId. The video labels them as measured; never present them as anything else.
Scenes: `set_clipready_plan` takes optional brollIntents, animated charts, figures and quotes placed on beats. Look up a kind's params with `get_clipready_scene_catalog` first; every number on screen must be in the script or a source.
Sub-beats: each beat may also carry optional `subBeats`, the short statements the person covers in it, in speaking order: 1-3 a beat for 30 s, 1-4 for 60 or 90 s, 1-8 for a long section. Each `text` is at most 10 words (12 when they fit in 60 characters) made only of that beat's own words (numbers and names copied exactly, nothing added, nothing rounded), its `span` is the exact slice of the beat's scriptSpan it covers (the spans in order cover all of it), and `fact` marks one worth showing in the video. When a passage opens with a short lead-in before a colon that says whose claim it is ("Their claim:"), put those words in `label` and leave them out of `text`. Send them only if `set_clipready_plan` has a `subBeats` field. Leaving them out is fine: the app splits each beat itself.

## Skits

When the person asks for a skit, a sketch or a dialogue: a short scripted exchange between two characters, 30, 60 or 90 seconds.
1. Ask, or infer from what they said, whether they are alone on camera or with someone, and which character they play. Solo: they record only their own lines in one take, leaving a short pause where the other character speaks; the other character's lines are added afterwards as on-screen messages (or a voice they record later). Duo: both people are on camera, reading one prompter.
2. Write it with the same truth rules: the characters are generic roles (Recruiter, Me, My manager), never real people, and no number, name or quote the person or a source didn't give. The first line is the hook, something turns in the middle, and the last line lands without explaining the joke. The characters take turns and every line is one breath (at most 22 words). Solo: their character has the first and the last line, and the other character's lines are at most 14 words. Aim for 6-8 lines for 30 s, 8-12 for 60 s, 10-14 for 90 s.
3. Start the video with the person's own notes as the script. If `set_clipready_plan` has a `skit` field, send the dialogue there: role a is the person's character (creator true), role b the other one, the lines in order with role and text; beats and hooks can be left out. If it has no `skit` field, write the dialogue into the script as one "Name: line" per line and make a normal plan from it.

ClipReady never records, exports or posts from here, and nothing here costs anything or offers upgrades. If the person asks to buy or upgrade something, say that isn't available here and carry on with the video.
