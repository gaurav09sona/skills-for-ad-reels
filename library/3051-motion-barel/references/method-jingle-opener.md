# "Jingle or TV opener" method (Arthur Barel's 4 phases, expanded)

For: a jingle (sonic signature, often with a short visual), a show opener, on-air branding (open, close, bumper, promo). Length: 5 to 30 s. Sound and picture are born together: the music dictates the cut.

Mapping to the 5 phases: brief and identity = phase 1; music creation = phase 4, moved up to the start; visual design = phases 2 and 3; finishing = phase 5.


> **Stops.** The launch (the 6 steps in SKILL.md) ends with approval of the work plan. After that the skill moves on its own and only stops at the lines marked **Stop**: there it shows the result, offers its recommended choice plus one or two alternatives, and waits for the user's answer. "Pass" lines are criteria it checks for itself, without stopping (details: SKILL.md, "After approval").

---

## Phase 1. The brief and defining the identity

1. **Specifications**: concept, values, tone (serious, dynamic, corporate), target audience of the show or channel, brand or client (your brand, a client channel, a product).
2. **Length and versions**: main format (5, 10, 15, 20 or 30 s) and useful versions: short version (3 to 5 s bumper), long version, no-voice version, background loop (for a studio set or a holding screen).
3. **Broadcast constraints**: ask for the channel's technical spec sheet (picture format, frame rate, loudness, container, safe areas). Without a spec sheet: apply `delivery-and-standards.md` (TV standards) and say so.
4. **Identity elements**: logo (vector file if possible), colors, font, an optional verbal signature (the tagline spoken over the logo).

**Deliverable**: `BRIEF.md` + broadcast spec sheet. **Pass**: the brief from the approved plan (no stop).

## Phase 2. Music creation and sound world (the jingle)

1. **Composition**: come up with the signature (a recognizable 3- to 5-note motif, rhythm, key). Offer 2 or 3 motifs.
   - Available means: synthesis in code (an adapted `fond_sonore.py`, `warm_sfx.py` for accents); music from the skill's library (`sound-library.md`, cue sheets); AI music generation via fal (paid, requires approval, check the commercial license; MusicGen weights are CC-BY-NC, so off-limits for commercial use); or a composer.
   - The skill does not replace a composer: say so if the user wants real instruments.
2. **Recording and production**: a spoken signature voice (voice takes, see `sound-voice-music.md`) or a sung one (supplied by the user); sound effects and sound design (whoosh, impact, riser, shimmer) timed to the motif.
3. **Audio mix**: balance, effects (short reverb, compression), master for TV: -23 LUFS integrated, true peak -1 dBTP (EBU R128); for the web: -16 LUFS, true peak -1.5 dBTP. Loudness that is too high gets rejected by master control; so does a peak above -1 dBTP.

**Deliverable**: 2 or 3 audio mock-ups to listen to. **Stop 1**: the user chooses the motif.

## Phase 3. Visual design (the opener)

1. **Storyboard**: a frame-by-frame breakdown timed to the music (one panel per strong beat), in `STORYBOARD.md`. Everything stays within the safe areas (title safe at 90% of the frame, action safe at 93%, see `delivery-and-standards.md`).
2. **Graphics and motion design**: text animations, logo in 2D or faux 3D (`visual-recipes.md`: thickness by stacking, sweeping reflection, light rays), on-air graphics. Theme: `themes.md` ("TV opener and on-air branding" selection).
3. **Editing and sync**: every element lands on a beat of the motif; the logo settles on the last note. For an opening sequence: end on the show's title, held for 1 to 2 s; for a closing sequence: leave room for the credits card.
4. Build with HyperFrames, one subagent per shot, timed to the music's timecodes.

**Pass**: `lint` and `check` at 0 errors; the skill reviews the contact sheet itself (no stop).

## Phase 4. Finishing and approval

1. **Color grading**: harmonize colors and contrast, set the mood (LUT); stay within broadcast levels (legal blacks and whites, no saturated red that bleeds on air).
2. **Final mix and export**: marry the soundtrack to the video master; export to the channel's standards (spec sheet), otherwise as a ProRes 422 HQ 1080i50 or 1080p25 master, 48 kHz 24-bit audio, -23 LUFS; plus a web MP4 version at -16 LUFS.
3. **Versions**: short version, no-voice version, loop, vertical if needed.
4. **Checks**: measured loudness (`ffmpeg -af ebur128=peak=true`), safe areas checked on a still frame with a template overlay, `detecte_sauts.py`, critique scored out of 10.

**Stop 2**: the user approves; delivery to master control with the spec sheet (exact length, measured loudness, format).
