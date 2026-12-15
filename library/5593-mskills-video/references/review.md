# Review: the studio checklist

Run at each gate on what exists (script, stills, animatic, MP4). Look at the frames; a successful render proves nothing. Report each item as pass, fail (with the fix) or not checked.

## Who reviews

The builder does not grade its own work. At the style-frame gate and before delivery, launch a separate reviewer agent with only the brief, the storyboard, the reference frames and the contact sheets (not the code, not your opinion). It writes `REVIEW.md` (liamrjohnston `visual-critic.md`; HyperFrames `references/review.md`; OpenMontage `reviewer.md`).

## Scorecard and notes

The reviewer gives both. The scorecard (/10, one line of reason each) tracks progress between rounds; the notes are what gets fixed. Categories: story and arc · script/VO writing · voice performance · emotional impact · visual design and typography · UI/product clarity · motion and camera · editing and seams · music and sound mix · accessibility · brand consistency · honesty of claims · "made by a great studio?". A 10 is an award shortlist; no score without having looked at the frames, and a category not checked has no score. Each round reports the delta against the previous one. Each note is one line:

`t=4.2s · where · problem → exact change · what stays`, ranked **P0** (breaks the film), **P1** (a viewer notices), **P2** (polish).

- Every P0 points to a frame or a field, carries its fix, and comes with a scan for other cases of the same kind.
- Name the weakest shot, and say what was measured versus only looked at.
- Two revision rounds at most per gate; after that, change the plan.
- Stranger test: describe each beat frame as someone who has never seen the brief. An object you would have to explain is a P0.
- Words-covered test: with VO and text hidden, do the pictures alone tell the story?
- Then ask the award questions as P0/P1 checks: is the idea inspiring and specific, is it brilliantly executed, does the medium elevate the idea, is every motion caused by something (D&AD Entry Kit 2026; Motion Awards craftsmanship, clarity, creativeness).

## Banned (generated-film tells)

Scene counters ("01 / 06") · viewfinder or HUD frames · fade-on-gradient slideshow · logo alone on black as frame 1 · checklist-styled terminal · motion with no cause (scale, fade, stagger that explains nothing) · slow zoom as the only camera idea · crossfade on every cut · the same entrance for every scene · glowing brains, particle networks, stock "AI" imagery · generated faces and hands (mort1d `story-and-motion.md` §9; liamrjohnston `rejected-patterns.md`; HyperFrames `story.md` §8).

## Script gate

- [ ] One sentence the viewer repeats; one protagonist; a fall before the rise; the turn at 65–75 %.
- [ ] Concrete moments, not abstractions; no feature list.
- [ ] Read aloud, it fits the word budget (2.3 words/s minus pauses).
- [ ] Every claim is true today, with its condition; no hype words (FTC 2023).
- [ ] The film can be told without the brand name.
- [ ] The sentence to repeat survives the film's own evidence: a ✗ mark, a bug or a weak answer shown on screen contradicts "every answer right" (say "it got there every time" instead).
- [ ] `npx tsx scripts/check-storyboard.ts` passes (word rate, digits, opening sentence, end card, seam direction, scene variety).

## Stills (sample at every cut and every ~0.5 s)

```bash
npx remotion render <Id> out/review --frames=0,15,30,... --image-format=png --sequence
ffmpeg -pattern_type glob -i "out/review/*.png" -filter_complex tile=4x3 -frames:v 1 sheet.png   # contact sheet (glob: frame numbers are not consecutive)
```

Make three sheets (HyperFrames `references/review.md`): each scene's start and middle; a strip across every cut (cut −6, −2, 0, +2, +6 frames); the beat frames scaled to 360 px wide, as on a phone. Render stills with the props you will ship, not the defaults.

- [ ] Text inside title-safe (90 %); in 9:16 text inside y 360–1420 px and clear of the right 120 px.
- [ ] Text contrast ≥ 4.5:1 (3:1 for large text); type ≥ 28 px at 1080p; no hairlines.
- [ ] One focal point per frame; ≥ 40 % negative space; one accent colour; ≤ 2 typefaces.
- [ ] Brand: exact name spelling, colours, fonts, logo clear space, URL right.
- [ ] No two text layers overlap in any frame, especially during a morph or a layout change (read the scene-boundary strips).
- [ ] Every on-screen line that carries a story beat is readable in the audience's language (an English cut glosses a Portuguese or Spanish line that drives the action).
- [ ] Glosses and translations are right in context, chunk by chunk, not word by word ("tô falando sério" = "je parle sérieusement", never "tô = je suis"); a native check still open is a P1.
- [ ] Spelling in every language on screen (read every text frame; OCR if available).
- [ ] No generated-image artifacts (hands, garbled text, warping, faces drifting between shots).
- [ ] Settled frames: once a camera move lands, no UI element, word or face is cut by the frame edge. Run `sh scripts/edge-check.sh` on the animatic too, not only the final; an unjudged FAIL blocks delivery. Write the landing framing of each move in the storyboard (what is fully in frame).
- [ ] Every sound the VO or a caption names (a laugh, a dubbed voice, applause) is heard in the mix; every claim in the film is in `claims.md` with a quoted sentence from the live page.
- [ ] The payoff's visual (a glow, a colour, a state) appears for the first time at the turn, never earlier in the film.
- [ ] The reaction at the turn is visible in the 360 px sheet and, if sound carries it, audible above the music; a reaction you cannot see or hear on a phone is a P0.
- [ ] The change is shown, not captioned: with captions hidden, the payoff frame alone shows that something is different (`payoff` in the storyboard).
- [ ] A label band or caption never covers the product UI it labels (a button, the result); the product shot fills ≥ 70 % of the frame height.
- [ ] A full web page whose text cannot be read at 1080 holds ≤ 5 s, then pushes in until the sentence that matters reads at ≥ 32 px.
- [ ] A card is on screen with its first line already set at its first frame: never ~0.5 s of empty card or empty wallpaper after a cut; no transition that shrinks the frame inside a black border.
- [ ] After the turn line ends, a static card holds at most one beat of VO silence before the next cut or a hit on the music.
- [ ] First 3–5 s: a hook, ≥ 2 shots, brand by 5 s, makes sense muted (Google ABCD).
- [ ] Every reveal is judged on its landing frame: count-ups at their exact final value, titles fully set (layer `layer-motion-graphics`).
- [ ] The world keeps moving under still text; nothing fully frozen except the end hold (≥ 2 s, completely still).
- [ ] All formats side by side: logo, palette, type, grid, copy and size match; any unexplained difference is drift (higgsfield `brand-lock.md`).

## Motion (step through frames around each move)

- [ ] No linear moves (except drift); entrances decelerate, exits accelerate; one easing family.
- [ ] Staggers overlap; nothing enters all at once; the important element lands last.
- [ ] Landed text holds ≥ 1 s + 0.3 s per word.
- [ ] No flicker (grain re-seeded on purpose only); no font fallback.

## MP4

```bash
sh scripts/check-mp4.sh out.mp4      # stream, black and frozen frames, opening motion, loudness
sh scripts/vo-check.sh public/vo/*.wav   # measured speech length and lead silence per take
sh scripts/arc-check.sh out/music.wav <turn start> <turn end>   # arc on the music stem
sh scripts/edge-check.sh out.mp4     # OCR at scene changes and every 2 s; words touching the outer 1.5 %
python scripts/beats.py cuts-from-storyboard public/music.wav     # each cut against the nearest beat
```

- [ ] Size, fps, codec, bt709, duration as briefed.
- [ ] No unintended black or frozen frames (the end hold is intended).
- [ ] Loudness −14 LUFS integrated (±1), true peak ≤ −1 dBTP.
- [ ] Each VO take measured: speech starts at the scene's `voAt` (default 12 frames, 0.4 s) plus the take's own lead silence (`vo-check.sh` prints it) and ends ≥ 0.5 s before it closes; words per second of speech between 2.1 and 2.9; a bad line is rewritten and regenerated, never sped up (higgsfield `measure_narration_takes.py`).
- [ ] VO transcribed (whisper) and diffed against the script; drop words Whisper invents over final silence ("Thank you."); VO not buried under music: render the `vo` and `music` stems and run `sh scripts/duck-check.sh out/vo.wav out/music.wav` (speech ≥ 10 dB above the music; 12 for an L2 line a learner must hear).
- [ ] A/V sync within ±1 frame on hits; cuts on the beats or bars (`beats.py cuts-from-storyboard` lists each cut's offset in frames; on calm beds with an unreliable BPM, judge by phrase); the track's audible end on the end card (`beats.py fit`).
- [ ] End card holds ≥ 2 s, completely still, with CTA and URL legible at 360 px (`check-mp4.sh` prints the final hold).
- [ ] Every credit a licence requires (CC BY music) is on the end card or in the post text that ships with the video, written out.
- [ ] Captions present on VO, synced, readable.
- [ ] Emotional arc: energy (motion, loudness, cut rate) rises to a peak near the turn or reveal and resolves at the end. Measured on the music, not the mix (VO and room tone flatten the mix): render the music stem (`--codec=wav --props='{"music":"music.wav","stems":"music"}'`) and `arc-check.sh` must pass, the turn window (printed by `check-storyboard.ts`) ≥ 4 dB above the mean of the first 40 %. `check-mp4.sh` still prints the mix level per tenth for the overall shape.
- [ ] Pacing: shots in the run-up (70–85 %) shorter on average than in the build (20–60 %) (`check-storyboard.ts` warns; Cutting, DeLong & Nothelfer 2010).
- [ ] No frozen picture over 1.5 s except the final hold (`check-mp4.sh` fails it).
- [ ] No pause over 0.7 s inside a VO take (`vo-check.sh` warns): one file per sentence, timed by the storyboard.
- [ ] No digital silence (below −60 dBFS) anywhere except the very end: silence plays as a dropout; a quiet beat keeps room tone.
- [ ] No dip to black at the cuts (`check-mp4.sh` flags frames whose luma falls under 40 % of their neighbours).
- [ ] No clipped text in any format: `edge-check.sh` on every render; open each flagged frame. A flag on a seam frame (blurred, mid-move) is the seam carrying the text out, not a clip; a flag on a settled frame is a P0. OCR misses stylized and tiny text, so a pass is not proof: the 360 px sheet still gets looked at.
- [ ] Brand terms said right: Whisper the VO and compare each term's spoken form; `sh scripts/say-check.sh <term> <form1> … <form4>` synthesizes each spelling and prints what Whisper heard; keep the one heard as the intended words. Whisper cannot spell an unknown brand ("ucast.me" may come back as "UCast, me" or "Ucasme"), so this checks the sound, not the spelling. A name Kokoro mispronounces gets respelled for the TTS only ("Qwen" → "Kwen", or "Chwen"), captions keep the real spelling, and the take is kept only when Whisper hears the intended name (Whisper heard "Kwen" at speed 1.15 as "QN").

## Platform (before publishing; details in `youtube.md` and `social.md`)

- [ ] Family and platform named in the brief; the family guide in `references/families/` read.
- [ ] AI label set where the platform requires it: realistic synthetic people or scenes, or a realistic AI voice (Instagram "AI info", TikTok AIGC label, YouTube "AI use" for realistic synthetic scenes).
- [ ] Music cleared for the platform: YouTube Audio Library for a monetized channel (CC BY tracks get third-party Content ID claims); Meta Sound Collection or a commercially licensed track for business Reels; TikTok Commercial Music Library for business TikTok.
- [ ] Original, not reused: no other app's watermark, no reposted clips without commentary or a test of our own; a series varies its structure and adds analysis each episode (YouTube "inauthentic content").
- [ ] Title and thumbnail promise only what the video shows; no keyword lists in the description; no QR code in TikTok videos.
- [ ] 9:16 text in y 360–1420 and clear of the right 120 px (`edge-check.sh` on a portrait render fails it; a known breach is never self-graded below P1; a storyboard or brief that claims text is in the safe zone quotes the passing edge-check on the final render, or the claim is removed); for a post boosted as a Meta ad, key text above y 1250.
- [ ] LinkedIn: native upload with burned-in captions.

## Credits

- [ ] `credits.md` lists every track, voice, font, image and clip with source and licence; Remotion licence status noted.
