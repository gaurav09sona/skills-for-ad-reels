---
name: 3d-family-moment-shorts
description: Make an emotional AI short film in a 3D animated-film look in Subclip. Use when the creator wants a 3D family moment short, an ai short film or emotional short film about a parent, kid, grandparent or siblings, ai 3d animation for YouTube Shorts, TikTok or Reels, a 3D cartoon video for a gift or family product ad, or asks for "pixar style animation" with original characters. Plans the hook, beats and shot list, locks the characters with a style-lock image, generates 3D animation AI clips, adds music, optional soft narration and 1 to 3 word captions, and cuts it on the editable timeline.
---

# 3D family moment shorts (Subclip edition)

A 15 to 25 second AI short film about one small family moment, in a polished 3D animated-film look: a tired dad and a kid with a drawing, a grandma and a gift, siblings making up. One moment, one feeling, one room, and a payoff people want to send to someone they love. Built on Subclip's timeline so every cut, sound and caption stays editable.

```
IDEA -> 1 Package (approve) -> 2 Style lock -> 3 Key frames -> 4 Shots -> 5 Music and voice -> 6 Cut, captions, mix -> 7 Review and export
```

Read first: `references/look-and-story.md` (look, beats, hooks, titles, mistakes), `references/prompt-templates.md`, `references/models-and-budget.md`, `references/subclip-assembly.md`.

Which skill is right? This one is for warm, mostly wordless 3D moments. For a fast deadpan history video use `history-i-guess`; for cartoon true stories in 2D ink use `ink-true-story-shorts`; for a stick figure explainer use `stickman-video-director`; for a true or what-if story with flat cartoon people in 3D sets use `stickman-whatif-studio` or `bean-head-2-5d-shorts`; for a narrated 3D myth-busting short use `3d-myth-short`.

## Rules for every film

- **The first 2 seconds decide everything.** Frame one is the most emotional or most curious image in the film. Never a logo, a title card or a slow room wide.
- **One question, answered at the end.** The hook opens one question; the payoff closes it in the last 3 seconds.
- **Style lock in every generation.** The style-lock image (and each character sheet) goes in as a reference for every key frame and shot. Same outfit, same signature detail, same palette.
- **One action per shot.** Describe camera and light. Every prompt ends with "no on-screen text, no captions, no logos, no watermark". Words are added in the edit.
- **Draft cheap, finish once.** Draft every shot cheaply, fix what is off, then render the finals.
- **Original people only.** No real people, brands or existing characters in generated footage. Call the look a "3D animated feature-film look"; never claim it comes from or imitates a named studio.
- **Ads:** the product sits inside the story (the gift, the fix, the prop). The call to action is one line in the last 3 seconds.

## Step 1: Ask what is missing, in one message, then wait

Skip anything the creator already said.

1. **The idea.** A moment, a relationship, a product, or "give me ideas". With only a topic, pitch 5 one-line moments with different endings and let them pick.
2. **Organic or ad?** For an ad: the product and the one action viewers should take.
3. **Length.** Default 20 s (15 to 25 s).
4. **Voice.** Default silent film with music. Narration is optional: one or two soft sentences near the end (common for ads).
5. **Generators.** Images: offer the creator's own signed-in Codex CLI first (no Subclip credits), otherwise Subclip. Video: Subclip (or the Grok CLI when it is signed in and working). See `references/models-and-budget.md`.

If they do not answer, use the defaults and say which you used.

## Step 2: Build the package and get approval

Deliver in this order, everything the creator might paste in code blocks:

1. **3 title options** (short, warm, one emoji at most).
2. **The beat plan**: hook, setup, small conflict, gesture, payoff with seconds (see the beat table in `references/look-and-story.md`), plus the one question and where it is answered. If there is narration, the full voice text, written for the ear, about 2.5 words a second.
3. **Shot list**: a table with shot number, seconds, what we see, camera, the narration line (if any) and the reason to cut. 20 s is about 5 shots of 4 s.
4. **Cast and style lock**: each character with one signature detail, the look line and the style-lock prompt.
5. **Shot prompts**: one key frame prompt and one animation prompt per shot.
6. **Voice direction** (voice type, pace, the full text) or "silent film".
7. **Music bed**: one line of style and tempo, with the second the build should land.
8. **Edit plan**: captions on or off, levels, export.
9. **Ads only**: 3 alternative first 2 seconds to A/B test and where the call to action goes.
10. **Cost quote**: models, number of outputs, seconds, settings and the total from `estimate_ai_generation`, with a retry allowance for the key emotional shot.

Wait for approval of the titles, beat plan and quote before generating anything, unless the creator says "do it all". Save the approved plan with `update_project_director_brief`.

## Step 3: Project and media context

1. `get_project_outline`, then `list_editor_assets`. Create a vertical project with `create_project` (`canvasPreset: "vertical"`) or reuse the creator's. Pass the same `projectId` on every project call.
2. If the creator gave photos, a product shot or a drawing, call `get_media_context` first and look at it before describing it. Use a product photo as a reference image for the prop.
3. `list_ai_models` for image and video, and `get_ai_credit_status`.

## Step 4: Style lock

1. Generate the style-lock image first: the main character (or the main two-shot) with the look line, plain warm background, 9:16, no text. Codex CLI, or `generate_ai_media` with `kind: "image"` and the chosen image model (default `nano-banana-2.1`). Prompt in `references/prompt-templates.md`.
2. Review it with the creator. Fix the prompt until it is right; everything else inherits it.
3. Make one sheet per other main character with the style lock attached (`sourceAssets` with `role: "reference"`).
4. Bring Codex files in with `import_external_media`; cloud results with `get_ai_operation` and `import_ai_operation_to_timeline`. Keep sheets as project media, off the final timeline.

## Step 5: Key frames and shots

- **Start-frame route (default, `kling-v3`, drafts on `wan-3`):** for each shot make a key frame with every sheet attached as `reference`, then animate it with `generate_ai_media` `kind: "video"`, the key frame as `start_frame`, `aspectRatio: "9:16"`, 4 to 6 s, `generateAudio: false`.
- **Reference route (`seedance-2.5`):** skip key frames and attach the style lock and sheets directly as `reference` images on each shot.
- Draft first (cheaper model or 480p), check acting and timing, then render the finals once. Budget 2 or 3 takes for the key emotional close-up.
- Keep every operation ID. Check `get_ai_operation` every 15 to 30 seconds; never submit a duplicate for a slow job. Independent shots may generate together inside the approved budget.
- If a shot breaks the look (a face changes, extra fingers, text appears), say what came out, change only the part of the prompt that caused it and take it again.

## Step 6: Music, voice, cut, captions, mix

Follow `references/subclip-assembly.md`:

- Shots in order, hard cuts, trimmed with `trim_media_item` (slow no lower than 0.8), payoff held 2 to 3 s.
- Music from `generate_music` or `search_public_audio`, its build landing on the gesture, `fadeOut` 1.5 s.
- Optional narration with `generate_local_speech` (tests) or `generate_speech` (final), placed near the end.
- Captions with narration: `transcribe_project` (local) on the narration item, `arrange_dynamic_caption_pages` with 3 words at most, `update_caption_style` for bold rounded soft white text at about 70% height with a soft fade (a pop squeezed the word gaps in our test).
- Levels: narration at -14 LUFS with `normalize_audio_loudness`, music low with `update_audio_item` and ducked under the voice with `duck_audio_under_speech`.

## Step 7: Review and export

- `get_timeline_contact_sheet` over the film, `view_current_frame` at each cut, the hook, the gesture and the last second.
- Pass only when: frame one is the strongest image; the cast matches in every shot; no generated text or logos; faces and hands are clean; captions are readable and clear of faces; no black frames; no shot ends mid-gesture; the question is answered in the last 3 seconds and the payoff is held.
- Tell the creator which moments need a listen; you cannot hear the mix.
- Export only when asked: `get_export_configuration`, `list_render_queue`, `export_video` (1080 x 1920 MP4).
- Finish with `write_session_summary`: what was made, models, credits spent, shots worth re-taking.

End your plan message with what to generate first and the number of clips and seconds.

## Reference

Our test of this skill in Subclip: [Grandma's crooked scarf](examples/grandma-crooked-scarf.mp4), 19 s with sound. A girl sneaks around a doorway hiding yarn (the question), her grandmother sits cold by a rainy window, the girl holds out a lopsided striped scarf, and the hug answers it with one closing line: "Seven tries. One crooked scarf. Grandma never took it off." Style lock and 4 key frames on `nano-banana-2.1` (1K), 3 clips of 5 s on `wan-3` at 480p, one key frame as a still with a push in, local voice, local captions and a free CC0 piano track: 46.2 credits, plus 1 for the cloud render on the saver tier. [Silent hero](preview.mp4).

The creator's own example is in his post: https://x.com/linusscales/status/2130265564014645565

---

Adapted for Subclip from the 3D Family Moment format in the free video kit by Linus (@linusscales, https://x.com/linusscales, https://linusscales.com/), shared in https://x.com/linusscales/status/2130265564014645565. No license is stated for the original; this skill is written in our own words and only format 3 of the kit is covered.
