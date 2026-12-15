---
name: "studio_video_vertikal"
description: "Make a vertical 9:16 short video end to end: check tools, pick a route, plan with a style bible and shot list, build, assemble with FFmpeg, and pass mandatory frame QA before delivery."
---

# Studio Video Vertikal

## Purpose

One skill for the whole short-video pipeline, whatever tools are actually available: check tools → pick a route → plan → build → assemble → QA → hand over. Default target for wahyu: vertical 9:16, 1080x1920, 30 fps, about 60 seconds, Bahasa Indonesia, host is wahyu himself from his reference photos. Use this skill whenever the user asks for a video, animation, clip, Reel, ad, voice-over, or subtitles, even without naming a tool.

Attribution: adapted (rewritten in own words) from Billsmokes/Skill-video-agent, `video-studio/SKILL.md` (MIT).

## Workflow

1. **Check capability (once at the start).** Test, do not guess. Record a tool inventory: terminal/sandbox, FFmpeg + ffprobe, Python / Node, active AI video/image/audio connectors, vision (ability to read frames), internet. If something is missing, do not stop — use the fallback table in `references/routes.md`. If there is no terminal and no video connector at all, deliver a production pack instead: script, storyboard, per-shot prompts ready to paste into a video generator, `.srt` subtitles, and an asset list.
2. **Pick a route.** Choose the simplest route that meets the need; one video may combine routes (e.g. AI clips + kinetic text + TTS voice-over + FFmpeg assembly). Routes: **B** AI video via connector (realistic scenes), **D** FFmpeg (assemble / cut / dub / subtitle / change format), **E** audio, narration & subtitles (TTS, Whisper → `.srt`). Routes **A** (Blender 3D) and **C** (code animation: Remotion, HTML/Canvas, MoviePy, Manim) are short options only when relevant. See `references/routes.md`.
3. **Plan (mandatory before building).** Ask at most 3 clarification questions, only for what is still unclear; state the rest as assumptions. Produce: specification (1080x1920, 30 fps, duration default ~60 s, language, narration yes/no, music, text); a **style bible** (one paragraph: visual style, 2–3 colours + 1 accent, font, light mood, camera style) used in EVERY scene for consistency; structure (Hook 0–2 s → 3–5 content beats of one idea each → closing/CTA, change visual or angle every 3–5 s); a shot list table (number, duration, visual, on-screen text, narration, route/tool). For long or expensive videos (many AI clips), show the plan to the user first.
4. **Build.** Generate one test clip first (low cost), check it, then the rest. Report estimated cost / call count to the user before mass generation. One action and one camera move per AI clip; keep prompts in the formula subject + action + environment + camera + light + style + quality. Add text later via route C or FFmpeg — text inside AI video usually comes out broken. For character/style consistency, make one reference image per character/location and reuse the same style bible wording in every prompt.
5. **Assemble and finish.** Normalise all clips (1080x1920, 30 fps, yuv420p), order per the shot list, cut on narration/music beats, add text, subtitles, and audio with one consistent transition style. Export MP4 H.264 + AAC, target under 100 MB for 60 seconds.
6. **QA (mandatory, max 3 fix rounds).** Extract at least 3 frames (start, middle, end) plus 1 frame at every scene change and look at them directly — see `references/qa-checklist.md`. Fix the CAUSE (script/prompt), re-render only the broken part, and check again. If problems remain after 3 rounds, hand over with an honest report of what is still wrong.
7. **Hand over.** Deliver the final MP4, the source files (script/prompts/plan) so it can be repeated, the `.srt` when there is one, and a 2–4 sentence summary (what was made, tools used, assumptions, remaining problems). Add suggested title, description, and hashtags when the user says they will upload it.

## Output Contract

- One finished video file, 1080x1920, 30 fps, about 60 seconds, in `~/workspace/imagine_media/`, with `ffprobe`-measured duration, resolution, fps, and codec reported.
- The plan (specification, style bible, shot list) and the source prompts/scripts, so the video can be reproduced.
- A QA note: which frames were checked, what failed and was fixed, and any remaining problems stated honestly.
- A `.srt` subtitle file when subtitles were made, plus a suggested title, description, and hashtags when upload was mentioned.

## Operating Rules

1. Reply to the user in Bahasa Indonesia.
2. **Golden rule — be honest about rendering.** Never claim a video was rendered or made when no file was actually produced. If a tool is missing, say so honestly and offer an alternative.
3. **Golden rule — check your own frames.** Always look at sampled frames yourself before handing over.
4. **Golden rule — no low-effort 3D look.** No low-poly, flat shading, faceted geometry, jagged edges, or plain untextured colours, unless the user explicitly asked for that style.
5. **Golden rule — ask before paid or personal.** Ask the user before using a paid service or uploading personal data. Never show or store API keys in output.
6. **Golden rule — respect copyright and real people.** No copyrighted music/images without permission; no misleading video that imitates a real person's face or voice. Using wahyu's OWN face and voice, with his own permission, for his own videos is allowed; imitating someone else to mislead is not.
7. Never deliver a video that has not passed frame QA, and never invent picture or sound details that were not verified.
8. Face consistency for wahyu's series is governed by `consistent_vertical_video_series` (character sheet) and `muse_video_prompt_studio` (per-segment frame checks); this skill's QA checks the picture generally and does not replace those.
9. See `references/routes.md` for the route details and fallbacks, and `references/qa-checklist.md` for the mandatory QA checklist and the quick-diagnosis table.
