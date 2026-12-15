# "Music video" method (Arthur Barel's 3 phases, expanded)

For: a music video for a track, a lyric video, a promotional clip cut to music. The music drives everything: the pacing, the cuts, the energy. Engine: HyperFrames, `music-to-video` route (read `hyperframes` → `references/routes/` before starting); for the animated shots, the same pipeline as the ad.

Mapping to the 5 phases: pre-production = phases 1 and 2; production = phase 3; post-production = phases 3 (editing), 4 (sound) and 5 (export).

**Limitation to state up front**: the skill does not shoot anything. The images come from (a) footage supplied by the user, (b) HyperFrames animations (typography, motion design, lyrics), (c) AI-generated shots via fal (paid, approval required before any generation, never a real face or an identifiable person).


> **Stops.** The launch (the 6 steps in SKILL.md) ends with approval of the work plan. After that the skill moves on its own and only stops at the lines marked **Stop**: there it shows the result, offers its recommended choice plus one or two alternatives, and waits for the user's answer. "Pass" lines are criteria it checks for itself, without stopping (details: SKILL.md, "After approval").

---

## Phase 1. Pre-production (preparation)

**Track analysis**
1. Get the audio file (WAV or MP3) and its rights (the user's own track, a track from the skill's library with its credit, or written permission).
2. Measure: `python -I scripts/analyse_musique.py <track>` (estimated tempo, indicative only, and second-by-second energy in full band and low band over 48 s; read the peak moment by eye on the low band) and the full cue sheet: `python -I scripts/calage_musique.py <track>` (bar grid, sections, peak moment, edit points). HyperFrames also offers `npx -y hyperframes@0.8.143 beats` (the music must carry `data-timeline-role="music"`).
3. Split the track into sections (intro, verse, chorus, bridge, outro) with their exact timecodes; spot the "drop" or the chorus that will carry the strongest image.
4. Listen for meaning: emotion, world, artistic intent. Write `TRACK-ANALYSIS.md` (tempo, sections, peak moments, emotion, keywords from the lyrics).

**Concept and treatment**
1. Choose the form: narrative, performance (the artist), lyric (animated lyrics), abstract (motion design on the rhythm), or mixed.
2. Write the core idea in 3 lines, then the treatment section by section.
3. Visual theme: `themes.md` ("music video" selection), palette, lyric typography.

**Shot breakdown and storyboard**
1. `STORYBOARD.md`: one shot per musical phrase (often 2 or 4 bars), lengths timed to the tempo grid (one bar at 120 BPM = 2 s).
2. Cuts on the strong beats; transitions chosen from `transitions.md` (the fastest ones on the chorus, the broadest on the bridge).
3. Lyrics: exact text, timestamped word by word (Whisper transcription of the track, corrected by the user); never copied into a public document without the rights.

**Logistics (if there is footage) and backward schedule**
1. Footage: inventory, formats, frame rates, durations, file names; check that it covers every shot in the storyboard.
2. If the user has to shoot: a list of shots to film (framing, movement, duration), lip-sync playback tips (sing along to the music, possibly sped up so it can be slowed down later).
3. Backward schedule (planned back from the deadline): approval dates for each phase.

**Stop 1**: the user approves, in a single message, the analysis, the idea and the storyboard.

## Phase 2. Production

1. **Animated shots**: built with HyperFrames, one subagent per shot (`subagent-template.md`), timed to the tempo grid instead of the voice (give each agent the timecodes of the strong beats in its shot).
2. **Footage**: prepare it in HyperFrames (`media-use` → treatments: reframing, slow motion, color grading), never modify the originals.
3. **Generated shots (fal)**: only after approval, with the cost stated up front; keep the prompt and the source of each shot in `GENERATED-SHOTS.md`.
4. **Take check**: each shot checked on still frames (sharp, properly exposed, properly framed, nothing missing) before moving on to the next.

**Pass**: every shot exists and passes `lint`.

## Phase 3. Post-production

1. **Logging**: sort the shots, keep the best takes, name them by section.
2. **Editing**: a rough assembly on the track's structure, then dynamic editing: cuts on the beats, faster cutting on the chorus, breathing room on the bridge. Shot lengths follow the grid, not the other way around.
3. **Color grading**: a single color signature (LUT or HyperFrames `media-use` → `media-treatments.md` treatment), applied to every shot; check shot-to-shot consistency on the contact sheet.
4. **Mix and sound design**: the music is the reference, do not recompress it; subtle sound effects, if any; no voice-over unless requested.
5. **Effects and graphics**: title, credits, animated lyrics (`hyperframes-animation`, text effects), the artist's logo.
6. **Checks**: `lint`, `check`, contact sheet at the cuts, `detecte_sauts.py`, critique scored out of 10.
7. **Export**: YouTube 16:9 1080p or 4K, a vertical 9:16 version for TikTok and Reels (deliberately reframed, not just center-cropped), the skill's delivery loudness (`delivery-and-standards.md`), a WhatsApp version.

**Stop 2**: the user approves the music video (an expert review is offered).
