---
name: sound-design-music
description: Use when choosing music, timing cuts to a beat, adding SFX, or mixing audio for a short marketing video in HyperFrames - background music, BPM, beat-sync, downbeat, drop, whoosh, riser, impact, click sounds, ducking, loudness, LUFS, music-library - or when a storyboard states beat timings that were never measured from a real track.
---

# Sound design and music

## Overview
Sound is planned with the storyboard, not added after the picture. Cut timings come from the real track's measured beat grid, never from an assumed BPM. Sourcing belongs to `hyperframes:media-use`, placement to `hyperframes:hyperframes-core`, mixing to `hyperframes:hyperframes-audio`; this skill decides what to use and where it lands.

## Choose the track first
1. Source, in order: a track the user named; a track in `_shared/music-library/` (read `index.md`, use only rows with a license certificate). Allowed origins for published videos: Pixabay Music, Mixkit, Freesound (CC0 filter), Kenney (CC0), FMA tracks licensed CC0 or CC BY (never NC or ND). Forbidden: MusicGen or any generated music (the plugin's local BGM route uses CC BY-NC weights), YouTube Audio Library (YouTube only), Uppbeat free tier (not for business), HeyGen catalog without the user's explicit yes. SFX: the plugin set, Sonniss GDC bundles, Kenney, Freesound CC0, Zapsplat (with attribution).
2. Match mood to the brand tone in brand.md and the video's arc: energetic launch 110-128 BPM, calm or premium 80-100 BPM, hype or fast-cut 128-150 BPM.
3. Pick the edit window: for a 15-30 s video the track's intro is often weak. Compare 5-second sections and start from the strongest clean entrance, with a short fade-in.

## Measure, then cut
- Run `npx hyperframes beats <project>` (Studio beat file) after the music `<audio>` is placed with `data-timeline-role="music"`. For a fully music-driven piece route through `hyperframes:music-to-video`, which owns its own analyzer and `audiomap.json`.
- Until the beat grid exists, the storyboard writes timings as bars and beats (`bar 3 beat 1`), not seconds. Convert after measuring.
- One bar in 4/4 lasts `240 / BPM` seconds (2.0 s at 120 BPM). Scene cuts land on bar starts. Hits inside a scene land on beats.
- Put the biggest visual reveal (product, key claim) on the track's drop or first strong downbeat after a build.
- If the track has no steady beat, cut on phrase changes instead and say so in the storyboard.

## SFX layering
Use the plugin SFX set first (`media-use/audio/assets/sfx/`: whoosh, whoosh-short, whoosh-cinematic, riser, impact-bass-1/2, pop, click, click-soft, key-press, typing, sparkle, chime, ping, notification, glitch-1/2/3). Extra SFX go in `_shared/sfx/` with a license note.

| Moment | SFX | Placement |
|---|---|---|
| Scene seam, zoom-through, whip | whoosh / whoosh-short | Starts 2-4 frames before the cut, peaks on it |
| Build before reveal | riser | Ends exactly on the reveal frame |
| Reveal, logo slam, stat lands | impact-bass | On the frame the element lands |
| UI tap, button press | click / click-soft | On the cursor-down frame |
| Typing text | typing / key-press | Only while characters appear |
| Badge, chip, small pop-in | pop | On the scale overshoot frame |
| CTA, success state | chime / sparkle | Once, at the end card |

Keep SFX sparse: one per motivated event, never a sound on every element.

## Mix
- Music is the bed in a no-voiceover video: plugin default `BGM_SILENT_VOLUME` (0.9). With voiceover, follow the voiceover carve in `hyperframes:hyperframes-audio`.
- Duck music only under voiceover. SFX sit on top of the music; balance them with track gain instead of ducking the bed.
- End on a bar line with a 0.3-0.5 s fade, or cut the last bar so the loop back to frame 0 is seamless.
- Publish loudness for social: -14 LUFS integrated, -1.5 dBTP, two-pass `loudnorm` (`media-use/references/operations.md`, "Publish loudness").

## Storyboard notation
Per scene: `Audio: <music section> | <SFX at frame or beat> | <mix note>`.
Header: track file, source, license, BPM (measured or "pending measure"), edit window.

## Common mistakes
- Stating "cuts on downbeats at 5.0 s and 9.0 s" for a 120 BPM track: bars fall every 2.0 s, so those are mid-bar.
- Guessing BPM from a genre name instead of measuring the chosen file.
- Ducking the music under every SFX hit, which makes the bed pump.
- Using trending platform audio in the render; it cannot be licensed into the file. The user adds it in the app at upload time.
- A track with no recorded license in `index.md`.
- Generating a "free" bed with MusicGen: its weights are non-commercial, so the video could not be published.
