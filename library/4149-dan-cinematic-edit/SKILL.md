---
name: dan-cinematic-edit
description: Dan Mejia's signature cinematic "print style" long-form edit, built and approved on the Luang Pi River Samadhi video. Word-level dialogue edit, close-mic voice, drum-free music, giant textured Bodoni type behind cut-out monks, sticker chips, printed lists, sunset-flash hook, dark SFX. Use this for every Dan long-form, interview, podcast or monk conversation, and whenever he says "our style", "same style as the Luang Pi River video", "make it cinematic", "add the motion graphics", "edit this like the last one", or asks to redo an intro montage, big on-screen captions or subscribe card, even if he doesn't name this skill. Guided meditations keep their own recipe (memory guided-meditation-format) but borrow the sound and caption-check rules from here. Not for non-Dan projects or DepthMe product ads.
---

# Dan cinematic edit

Dan's words on this style: "we have undeniably created our very own style." Everything here came from his review notes, so treat each rule as something he noticed on screen.

The toolkit lives in `tools/cinematic/`. Copy it into a new `edits/<name>/` folder and change only the inputs (raw path and time window, word cut list, beats, B-roll slots, hook lines). `edits/lumpi-river/` is the worked example. Python runs as `~/.ai-video-editor/venv/bin/python`; ffmpeg is at `~/.local/bin/`.

## Order of work

1. **Know the footage.** Whisper the raw (`transcribe.py`). If earlier episodes exist, n-gram match them to find what is unedited (`match.py`). Measure any reference edits' framing rather than guessing (`framing.py`).
2. **Tone-mapped proxy** at 2560x1440 from the HLG raw (`proxy_chunks.py`). Crops up to zoom 1.5 stay sharp.
3. **Word-level edit** (`cut2_plan.py`, `extra_cuts.json`).
4. **Voice** (`voice2.py`, then `voice2_cutonly.py` after any re-cut).
5. **Plan** beats, B-roll and talk shots (`plan2_shots.py`). Beats are anchored to raw word times so they survive re-cuts.
6. **Textures and graphics** (`textures.py`, `mg_build.py`), one HyperFrames composition per beat.
7. **Picture** (`render2.py talk|broll|fx|concat`) in a fresh pieces folder each time a cut changes, so nothing stale is reused.
8. **Hook** from the 4K raw (`hook3.py`).
9. **Captions**, then the caption check below, before the body stage.
10. **Assemble** (`assemble2.py --stage body`, then `final`).
11. **QA, upload notes, STATUS.md.** Nothing is posted; finals wait in `out/<date>/pending/`.

## Structure

Hook montage (about 12 s) → welcome clip, muted, reading **www.depthme.app** (OUTSIDE WALK, MEDITATION TABLE, ROUND TABLE; the MEDITATE and COOL WALK clips read .com) → title card → body → THANKS FOR WATCHING 2.

The video must not start from nowhere: open the body with the speaker introducing who is here, plus name tags. Write names as Dan confirms them (the teacher is **Luang Pi River**; Whisper hears "Lumpy"). Tags: "Dan Mejia: host", "Luang Pi River: Teaching monk and meditation instructor".

## Hook montage

- Give the people screen time: a close shot of each speaker and the two-shot from the 4K raw, not stock.
- Dan's own text: centred lower-middle, YU-Helvetica white line with Bodoni-H yellow emphasis. Don't park it at the top of the frame.
- A dynamic caption on every spoken word, as it is spoken. Words hold their final position while building, so the line never reflows.
- The punch word can go huge in print-texture Bodoni behind the speaker.
- Between segments: a very short sunset flash plus a simple camera click, and nothing else.
- End on a flare riser that peaks exactly on the cut into the welcome clip. No SFX over the welcome clip; music only.
- Open with the most relatable line and don't give away the payoff. Check for mishearings before using a line as a hook ("from a nap" was really "from an app").

## The look

- **Palette:** yellow, white, near-black. Never flat fills: everything sits on the print textures from `textures.py` (paper, ink break-up, halftone stills, film-edge marks), with film grain and a light vignette over the final picture.
- **Fonts:** Dan's YU-Helvetica, Bodoni-H Bold Italic, Metropolis, Public Sans Italic, plus Bodoni Moda 900 stretched tall for giant words. Keep giant words within about 1540 px wide or they run off the frame.
- **Vocabulary** (from his six reference reels, in our colours): giant word behind cut-out monks with a liquid colour wipe; black silhouettes on textured yellow with a drawn curve; words on arcs around the head; tilted sticker chips; printed lists with halftone images; paper cards and calendar flips; wave and timeline diagrams that show the idea.
- Use about 20-25 beats per long-form, only on words that carry the idea. Each beat should explain something, not decorate it.
- **Beat timing:** dim, Bodoni line and punch word land together (dim at punch -0.3 s, line at -0.2 s, punch on the word, sub-line just after). Until then the shot stays the plain interview. A long gap between the first line and the punch word exposes the cut-out and reads as a mistake.
- **Framing** (measured from his edits): locked wide raw, always a centred two-shot anchored to the bottom of the frame. Zoom ladder 1.08 / 1.12 / 1.25 / 1.35 / 1.5, jump cuts on editorial splices, slow push on about one shot in ten. Beats that need the top band force the wide framing.
- **Cut-outs:** BiRefNet portrait (`models/birefnet-portrait.onnx`, 927 MB, from the danielgatis/rembg GitHub releases; about 13 s per frame on CPU). It runs on every third frame, optical flow carries the matte between keys, and a guided filter snaps edges (`matte_tools.biref_alphas`). Keys are cached in `matte_cache/`, so a crash loses nothing. Dan saw trees, haze and choppiness with u2net and asked for the best remover. Don't add exclusion zones with BiRefNet: they sliced Luang Pi River's robe with a straight line. Don't colour-key near faces; it eats skin. Always check a few key frames over flat yellow before the full run.
- **B-roll:** chosen by the meaning of the whole passage, real and cinematic with slow moves, about 15-20 % of the runtime. Delegate Storyblocks sourcing to a helper agent because the results are large; your plan covers video downloads but not music.
- **Subscribe card:** same print textures, the whole stack above everyone's heads, timed to the spoken line.

## Dialogue edit

Cut fillers, true repeats, restarts and false starts. Keep every piece of relevant information, including personal asides that carry meaning: Dan noticed when too much went. When a question goes nowhere because the answer moved on, remove the question so the edit flows.

Cut on the waveform, not the transcript. Whisper's word times smear (zero-length words, words stamped on top of the next speaker), and cutting on them left long silences inside sentences, clipped word starts and the start of the other speaker's line. `cut2_plan.py` builds speech regions from the cleaned voice and puts every boundary inside a real silence. Where no clean silence exists, keep the filler: Dan hears a clipped word as a glitch, and a natural "you know" he doesn't.

Pauses should be consistent: about 0.3 s at sentence ends, 0.16 s at commas, about 0.55 s where the speaker changes so the viewer hears where one person stops and the other starts, and nothing longer than about 0.75 s. Mark speaker changes in `TURNS`. After cutting, audit every splice with its before and after text and the energy at each edge, and list voice gaps over 0.75 s.

## Voice and sound

- **Voice:** close, good-mic, no room tone, never chopped or over-processed. Blend some dry signal back into the dereverb, level phrase by phrase so both speakers match, keep compression gentle. About -18 LUFS final.
- **Music:** one continuous drum-free bed for the body, starting on the first frame after the welcome clip, running under everything and fading over the end screen. Scan the whole track for beat periodicity in 10 s windows, because a track can be clean for minutes then bring in drums. ElevenLabs Music v2.5 through Higgsfield makes up to 10 minutes in one piece; about 87 credits. Sit the bed about 13 LU under the voice (body music at -28.5 LUFS against voice at -15.5).
- **SFX level:** every effect goes through `sfx_tame.tame`: -5 dB, then capped at -16 dBFS peak and -25 dBFS RMS. Mean-volume targets alone let short transients through; camera clicks once peaked level with the voice and Dan heard them as in your face. Felt, never louder than the voice.
- **SFX:** dark and low. Glitches, HUD, flare and dark risers, low whooshes, sub drops; no bells, sparkles, pops or button chirps. Rank candidates by spectral centroid (`sfx_paths.json`) and align each effect's loudest moment to the visual hit. In the hook montage, use any repeated effect 2-3 times at most; Dan called more than that spam.

## Captions must match the voice

Every spoken word gets a subtitle: Public Sans Italic phrases, off-white, key words in yellow, also on full-screen cards.

One Whisper pass isn't enough. It silently drops "you know", "yeah" and "like", and mishears names. After the final cut: transcribe the finished voice again (`transcribe2.py`), compare (`capcheck.py`), and vote on each disagreement with three models on short clips (`capvote.py`). Fix what's confirmed; cut leftover fillers rather than muting them. Give Dan a short table of anything still disputed.

## Shorts from an interview

Clip with `shorts_slate.py` (windows), `shorts_analyse.py` (heads, lip motion), `shorts_plan.py` (shots), `shorts_render.py <sid> mg base words final`, `shorts_sound.py`. The monk Shorts bible applies: 60-90 s including the outro, Public Sans Italic rail, YU-Helvetica caps hook, one track from DAN SOUNDTRAX, varied dark SFX.

- Each monk gets the full vertical frame when talking, and the listener gets full-screen reactions. The two-shot goes in the rounded card (1037x998 at 21,403) at speaker changes. A one-speaker Short has no speaker change, so give it cards and reactions by hand (`EXTRA_CARDS`, `EXTRA_REACT`).
- Big word: Bodoni fitted to width 780, which measures roughly 95-130 px of margin each side. At 980 and 860 it clipped or sat too near the edge for Dan.
- Opening question: print style, not plain text. Bodoni-H set-up line, one giant print word that slams in with a light streak and a white-to-yellow ink wipe, a shine pass, held 6-7 s on one slow-push shot (`vhook2`). Dan could not read the old 3-second caps version.
- Subtitles are Public Sans Italic 56 px on interview Shorts (Dan asked for larger than the 42 px rail).
- When Dan says "YouTube channel", the long-form print subscribe card plays on his chest with a YouTube sticker and the cursor click on the word (`vsub`).
- A big word owns its slot: B-roll gives way to it. Shots under half a second merge into a neighbour. Otherwise a slot can shrink to a 14-frame word or a 3-frame flash.

## Pitfalls that cost real time

- Scan every frame of a final (`frame_scan.py`). A stock clip carried two baked-in Media Offline frames at 0:39 that sampling missed; `usable_window_s` in the B-roll manifest keeps such frames out.

- ffmpeg `-t` after `-i` truncates a delayed stream: use `atrim` in the filter.
- Raw frame pipes need `-fps_mode passthrough` or frames vanish.
- `-itsoffset` overlays can add trailing frames: force `-frames:v`.
- zsh reads `$VAR[...]` as an array index: use `${VAR}[...]`.
- Render chains must abort on the first error (`set -e`) and write to a candidate file, replacing the delivered final only after its duration checks out. A chain without this once assembled a 3.5-minute video over the 14:40 final.
- The BiRefNet ONNX export takes exactly 1024x1024 input; any other size fails at the first frame.
- Delete only files you can name; glob removals get blocked.
- Disk runs tight: clear stale pieces folders once a version is approved.

## Honest reporting

You can't hear audio or watch the video through. Say what was measured and what was sampled, and leave final judgement of sound and feel to Dan.
