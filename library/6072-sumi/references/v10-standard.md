# v10 Standard — the standing method for ALL anime videos

**the user's order, Sat 2026-12-05 (voice note, Whisper-checked):** "Save every setting, everything you've done to create this video. I want from now on this type of video... So, from now on, you will use this video settings on all anime videos."
**Source film:** `lantern-scene-FRAME-BY-FRAME-FINAL-v10.mp4` — "The Lantern on the Old Stone Bridge", built from scratch, slow.
**File:** `~/workspace/films/green-valley/lantern-scene/lantern-scene-FRAME-BY-FRAME-FINAL-v10.mp4`
**SHA-256 (patched):** `5ac7fe7574d6d57de385df673f7b7a2c22d937f3a0ed3f22e7966321ed84fde9`
**Pre-patch SHA-256:** `6073c164ffd668d33a24279b7743ce27c8548c7330457f99de35a580c98aa6b8`
**Full build plan:** `~/workspace/films/green-valley/lantern-scene/v10-plan/PLAN.md` (per-beat briefs + assets in the same folder)
**Verification record:** `~/workspace/films/green-valley/lantern-scene/VERIFICATION-v10.md`
**Segments:** `~/workspace/films/green-valley/lantern-scene/v10-build/` (13 segment files)

This standard SUPERSEDES the traced-master default for anime videos where they conflict. Traced-master stays as a fallback method; v10's from-scratch frame-by-frame with drawn mouths is the default from now on.

## 1. Output spec (fixed)

- **75.27 s, 30 fps, 2,258 frames, 1280×720, H.264 + AAC.** Total frames = duration × 30. Never change frame count or duration when re-timing — the narration fixes both.
- **Loudness −14 LUFS (±0.5), true peak ≤ −1.50 dBTP.** v10 measured −14.03 LUFS, TP −1.50 (exactly on the limit — keep the next one clearly below it).
- **190 drawings** = 164 beat drawings + 24 opening drawings + 1 poster still + 1 banner still.

## 2. Timing — slow by design (the core of this standard)

- **Each drawing held 10–11 frames (~3 drawings/s).** 11-frame holds first, then 10s. No 5-frame holds (v7), no 7–8-frame holds (v8).
- Poster is ONE still held 90 frames (0–3.00 s). Banner is ONE still held 202 frames (68.53–75.27 s). Those are the only holds longer than 11 frames.
- Segment table (frames at 30 fps, drawings per segment):

| Segment | Time (s) | Frames | Drawings |
|---|---|---|---|
| Poster (still) | 0.00–3.00 | 90 | 1 |
| Opening — lean line | 3.00–11.33 | 250 | 24 |
| B1 | 11.33–16.90 | 167 | 16 |
| B2 | 16.90–21.97 | 152 | 15 |
| B3 | 21.97–27.03 | 152 | 15 |
| B4 | 27.03–33.43 | 192 | 18 |
| B5 | 33.43–39.10 | 170 | 16 |
| B6 | 39.10–44.43 | 160 | 15 |
| B7 | 44.43–50.40 | 179 | 17 |
| B8 | 50.40–56.57 | 185 | 18 |
| B9 | 56.57–62.10 | 166 | 16 |
| B10 | 62.10–68.53 | 193 | 18 |
| Banner (still) | 68.53–75.27 | 202 | 1 |
| **Total** | **0.00–75.27** | **2,258** | **190** |

- Speed lever (the user's own words, Dec 2026): more frames per drawing = slower; fewer = faster. The total frame count never changes — the narration fixes it. Changing the hold only changes how the 2,258 frames are shared out (v8: ~300 drawings at 7–8f; v10: 190 drawings at 10–11f).

## 3. Method — from-scratch frame-by-frame drawings

- **Fresh drawings, NOT the traced-master method.** One master + programmatic layers + wedge mouths is the fallback now. In v10, mouths are DRAWN in each drawing — open/closed/round per the word timings.
- **Drawings are 1280×720, named `beatNN-dMM.png`.** Every drawing is a complete painted frame. No black/empty frames, no blank holds.
- **Anti-boil rule (talking beats):** composition FIXED to the reference still within a beat. Body, background, lantern position and framing do not move between drawings. Only the speaker's mouth, a micro head-tilt/lean, and the ONE named element for that beat change (B2 flame size, B3 lantern glow ramp, B7 valley-window count, opening lights spread).
- **Walking beats (B5, B6, B8, B9): 4-pose cycle, side profile, alternating legs, swinging arms, feet LOCKED.** Poses: A left leg forward heel planted / right leg back toe-off; B passing, left leg under body, right leg lifting through; C right leg forward heel planted / left leg back toe-off; D passing mirrored. Both feet stay on the SAME ground line in every drawing; a planted foot never slides — the background travels, not the feet. Lantern swings gently with the step. Robes/hair drift back. Relative height locked in every pose.
- **Short-clip rule (standing user order):** prove the hardest shot first as a 5–8 s test clip on the real master with the real voice, gate it, and send it to the user for approval BEFORE the full build. (v10 proved the walk cycle inside the build instead — do not repeat that shortcut.)

## 4. Character / environment / style lock (repeat VERBATIM in every drawing brief)

- **Ayaan:** messy dark hair tied in a small topknot with a light cloth tie, blue patterned open robe over grey, dark trousers, sandals, woven backpack.
- **Girl (UNNAMED — never give her a name anywhere, not in briefs, prompts, filenames or captions):** a young woman, nearly as tall as Ayaan, her head reaches his chin, black hair tied low with a green cloth, green patched robe with blue patches, brown sash.
- **Relative-height lock (every drawing):** the girl is nearly as tall as Ayaan, her head reaches his chin, a young woman, not a child.
- **Style lock:** painted watercolour-anime, soft brush, flat anime colours.
- **Forbidden in every drawing:** photorealistic / live-action look, realistic skin texture, photographic lighting, readable text / writing / signs / letters in the frame (except poster overlay and banner text, added in assembly, never drawn into a beat drawing), watermarks, aerial / top-down framing, extra people beyond the two, double characters, face panels.
- **Environment (every beat):** old stone bridge over a small stream, green valley, dusk → darkening night, ground-level framing only, never aerial / top-down. Only these two people in any frame.

## 5. Mouths — drawn, per word timing

- **Word timings are the AUTHORITY:** `word-timings.json` (196 words, faster-whisper small, per-line Whisper + full-track cross-check + 10 ms RMS envelope arbitration). Do NOT use cruder word files.
- Speaker's mouth OPEN during each spoken word, CLOSED in gaps between words and between lines, CLOSED while the other speaker talks. Listener's mouth CLOSED at all times.
- ROUND ("oo") mouth only inside the round-word window: "You" B4 27.07–27.21, "you." B5 36.73–37.11, "you." B7 48.92–49.18, "you" B9 59.46–59.72.
- Minimum mouth run: a mouth state must cover at least one full drawing hold — never flip open/closed inside a single 10–11-frame hold unless a word boundary falls inside it (then the drawing takes the state of the word covering most of its window; the brief tables resolve this per drawing).
- **Must-checks in every gate (from the v7/v8/v10 history):** 29.30 "waiting" — Ayaan mouth WIDE OPEN (v8 shipped it closed and needed a 16-frame patch); 8.28–8.56 "answer" — open mouth ON the word, not ~0.25 s early (v8 phase artifact); B10 65.66–67.70 girl's final line — mouth clearly OPEN through every word (v7 failed this line).
- **Lip-sync patch method (proven on v10, 51/61 → 61/61):** generative mouth edits on native face crops, mouth-patch pasted back onto the original stills (phase-correlation aligned, feathered, colour-matched); affected beat segments rebuilt to exact frame counts; full film reassembled with the same filter chain and the original audio copied bit-identically. Mouths only — no re-timing, no audio change.

## 6. Beats (framing, visual, dialogue — full tables in each `v10-plan/beatN-brief.md`)

- **Poster (0–3 s):** one still. Overlay text (assembly, not drawn): ONE LIGHT. THE VALLEY ANSWERS. Lean line spoken by AYAAN (36 words, 0.00–10.92 s).
- **Opening (3–11.33 s, 24 drawings):** close profile of the two against the night valley, same framing throughout. d01–d10 DARK (unlit lantern, zero lit windows, zero fireflies); d11–d17 LIGHTS SPREAD (first dots, lit windows, fireflies; lantern warming, clear glow + halo only from ~8.83 s); d18–d24 LIT HOLD + warm ramp to golden dusk. d24 must settle her arm halfway down, lantern at waist height (v7 lesson — the lantern vanished at the 11.33 cut).
- **B1 arrival (11.33–16.90):** WIDE, ground-level, dusk bridge. She carries the UNLIT lantern. GIRL "It is getting dark. Do you think it will work?" / AYAAN "One light is enough. You will see." Her arm DOWN, NO lantern in this beat (continuity from the opening settle).
- **B2 the match (16.90–21.97):** CLOSE-UP on her hands. Flame grows across the beat (unstruck → small steady → warm stable). GIRL "Careful — the match is so small." / AYAAN "Hold it steady. Just like that."
- **B3 the lantern catches (21.97–27.03):** MEDIUM-WIDE. IGNITION: lantern unlit → warm → full warm-gold glow with halo, in even steps, never a switch. GIRL "Look — it is catching!" / AYAAN "Warm gold. There it is."
- **B4 "You did it" (27.03–33.43):** MEDIUM, longest talking beat. AYAAN "You did it. The bridge was waiting for this." / GIRL "It feels like the valley is listening." Girl smiles closed-lip while Ayaan speaks.
- **B5 walking (33.43–39.10):** WIDE travelling view, walk cycle, lantern swinging. GIRL "Walk with me? The path is long." / AYAAN "I am right beside you. Always."
- **B6 fireflies wake (39.10–44.43):** WIDE travelling view, same walk cycle, fireflies rise (few faint → a dozen → all around). AYAAN "Look — fireflies. They are waking up." / GIRL "They are following our light."
- **B7 the valley answers (44.43–50.40):** WIDE, PAUSE (no walking). Valley windows light up ONE BY ONE (two → half → fully answering). GIRL "The windows — they are lighting up, one by one." / AYAAN "The valley is answering you."
- **B8 walking through fireflies (50.40–56.57):** WIDE travelling view, same walk cycle, fireflies at FULL count from the first drawing (carried from B6/B7, no reset). AYAAN "Lantern light, firefly light — it is all the same light now." / GIRL "Then let us keep walking. Slowly."
- **B9 whole valley glowing (56.57–62.10):** WIDE SHOT, widest framing, figures smaller, winding path, lights everywhere. GIRL "The whole valley is glowing." / AYAAN "Because you lit the first one."
- **B10 look back (62.10–68.53):** MEDIUM-WIDE, pause/tableau, both look back at the glowing valley, lantern held HIGH between them. AYAAN "Look back. That is your light, all the way home." / GIRL "Then we will carry it home together."
- **Banner (68.53–75.27):** one still, subscribe/follow banner with the "real story" invitation, voice over light music.

## 7. Captions — 25 lines verbatim

- Reuse the film's `.ass` file (v10: `lantern-scene-captions.ass` in `v10-plan/assets/`). Do NOT re-transcribe. Lines 1–3 = lean line, 4–23 = all 20 dialogue lines, 24–25 = banner line.
- Style: DejaVu Sans 52 pt, bold, white with black outline, bottom-centre, PlayRes 1280×720. Burn with the `ass` filter (never the ffmpeg `subtitles` filter + SRT).
- Caption in/out times ARE the voice line times — if a caption and a word timing ever disagree, the word-timing file governs the mouth, the caption file governs the text on screen, and the discrepancy goes in the gate report.

## 8. Overlay — standing format (the user 2026-12-05 06:43–06:47)

Four stacked lines **LIKE / COMMENT / FOLLOW / SUBSCRIBE**, 30 pt bold white, red bar on the left, left side, whole video, blinking **2.5 s out of every 10 s** (windows 0–2.5, 10–12.5, 20–22.5, 30–32.5, 40–42.5, 50–52.5, 60–62.5, 70–72.5 s). ffmpeg (verbatim from v8 `build_v8b.sh`): `WIN="between(mod(t,10),0,2.5)"` + drawbox x=40:y=310:w=12:h=160 red fill + drawtext LIKE (62,312), COMMENT (62,350), FOLLOW (62,388), SUBSCRIBE (62,426), fontsize 30, white, borderw 2 black, DejaVuSans-Bold. v7's old single-line overlay is NOT carried over. Exception: Psyopanime only (brief forbids overlays/CTAs).

## 9. Voice — reuse, never re-record for a re-timing

- Final mux audio: `audio.m4a` — the mixed master (dialogue + music bed), md5 `4b5c9696c05d957bceb72185da438f18`. Use this for the mux. Do NOT substitute `dialogue-track-with-bed-v2.wav` without a fresh A/B loudness + listening check.
- Word timings authority: `word-timings.json` (196 words). Do NOT use cruder word files (`captions.words.json` is superseded).

## 10. Assembly spec (do not improvise)

1. **Video encode FIRST, video-only:** concat segments in §2 order (poster → opening → B1 … B10 → banner), global grade `eq=saturation=1.05:contrast=1.03:brightness=-0.015,colorbalance=rs=0.03:bs=-0.03:rh=-0.02:bh=0.03`, burn captions `.ass`, apply the §8 overlay, `-c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 -video_track_timescale 30 -an -frames:v 2258`. Loop each beat's drawings to their hold frames and concatenate with the `loop` + concat filter, NOT the concat demuxer (the demuxer distributed frames unevenly in v6).
2. **Loudnorm SEPARATELY, never in the same filter_complex as video filters:** measure the muxed audio with `loudnorm=print_format=json`, then apply measured loudnorm to the audio stream alone. Target −14 LUFS, TP ≤ −1.5.
3. **Mux:** `-map 0:v -map 1:a -c:v copy -c:a copy -shortest` with the §9 audio file. Verify: 75.266667 s, 2,258 frames, 30 fps, 1280×720, loudness −14 LUFS ±0.5, TP ≤ −1.5.

## 11. Verification before delivery (jury only when the user wants it — he skipped it for v10)

- Technical: 2,258 frames, 30 fps, 1280×720, 75.27 s, loudness, zero decode errors, audio same mix (Pearson r ≥ 0.999).
- Overlay: all 8 blink windows present, all OFF gaps clean, no speaking face covered.
- Black screens: `blackdetect` 0 ranges (two passes, pic_th 0.98 and 0.90). Darkest frame must still show artwork (v10: night bridge, mean luma 37.2).
- Captions: 25/25 verbatim from rendered frames, no cut-offs, no overlay overlap, none in silent gaps.
- Normal-speed watch: watch the assembled film at normal speed end-to-end (1 fps frames + walk sheets are not enough on their own). Calm pacing is a gate check.
- Lip-sync: 61-point check from rendered frames (v10's set), including the §5 must-checks. A line-opening spoken closed-mouth is a FAIL; a mouth left open in a silence gap is a FAIL; a ROUND shape outside a round window is a FAIL.
- State the SHA-256 of the delivered file, verified with an independent decoder, in the verification record.

## 12. Small points to improve next time (the user: "they will also get better next time")

From the v10 verification (all minors, none blocking):

1. Framing drifts ~10% in scale/position between independently drawn shots (opening worst) — lock framing harder across independently generated drawings.
2. Left/right positions swap between beats (each beat internally consistent) — keep screen direction locked across beat boundaries.
3. Lantern floats unheld in a couple of B3/B4 frames — check the grip in every drawing.
4. One B8 frame has a stylised golden firefly swirl — keep fireflies as points, never swirls.
5. Opening jumps from dark night to brighter dusk at the beat change — paint the ramp in, grade the join step (< ~20 luminance).
6. True peak sits exactly on the −1.50 dBTP limit — keep the next one clearly below it.
7. Some beats' true holds ran ~12–14f with duplicate drawings, not the 10–11f tables (B1 s01=s02, s07, s13; B9 s08, s12) — enforce the hold table in the build, no silent duplicates. Known remaining duplicates not fixed in v10: Beat 7 d09 reuses d10; Beat 5 d12 = d08.
8. Walk-cycle short-clip proof must go to the user for approval FIRST next time (short-clip rule) — v10 proved it inside the build instead.
9. Disk: home quota pool full throughout the v10 build; /tmp (512 MB tmpfs) hit 100% repeatedly and caused duplicate drawings — free space before the next render, and stage frames on the home disk, never /tmp.
