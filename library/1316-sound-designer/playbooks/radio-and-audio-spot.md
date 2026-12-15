# Radio and audio spot

Read when the film's job is a sound-only spot: UAE radio, Spotify,
Anghami, podcast ad or an in-store loop.

**Trigger:** a `creative-brief` or `video-brief` asking for an audio
spot, or a request to lift the sound of a film into one.
**Inputs:** `creative-brief`, `brand-guidelines`, `arabic-brand-sheet`,
the copywriter's script, the `generation-plan` for any generated voice
or music. Buying and flighting belong to the media plan, never here.
**Output:** a `sound-pass` with an audio-spot section: script timing,
voice, bed, mix, one master per destination, spec line, rights line.

## Steps

1. Fix the length from the placement: 15, 20 or 30 seconds are the
   usual radio slots; a streaming slot is 30 s at most in the common
   case. [S17] Done when the length is written against the
   destination's own page, read today.
2. Budget the words. At a natural Emirati Arabic read, 2.3 to 2.8 words
   a second; English 2.5 to 3. A 30 s spot holds 55 to 65 words
   with room for a pause and a sign-off; Spotify advises 65 words at
   most for 30 s. [S17][judgment] Count the
   words, then time with the real voice; done when the read ends
   0.5 s or more before the slot.
3. Open on the ear's first second. There is no picture to save a
   slow start: the brand or the hook inside 3 seconds, the brand
   name said at least twice, the call to action once, last. A phone
   number or a web address is said, slowly, and repeated only if
   the offer lives on it. [judgment]
4. Write for one listener in a car or a kitchen. One idea; one voice
   or two; no list of more than three. Arabic numbers and times are
   spoken as a person says them (see
   [spoken Arabic](spoken-arabic.md)); the `arabic-editor` signs.
5. Cast and direct per [cast a brand voice](cast-a-brand-voice.md) and
   [direct a voice take](direct-a-voice-take.md). Radio forgives a
   warm, close voice and punishes a flat one. Done when the voice
   reads the call to action a half step lower and slower.
6. Build the bed: sparse, one theme, no lyrics in a spoken spot. Music
   from a licence that names radio and streaming and the country;
   see [music and licensing](../frameworks/music-and-licensing.md).
7. Mix on the loud, narrow speaker first: a phone speaker or a small
   car mono fold. Voice at least 12 dB over the bed in speech,
   16 dB in a car spot. Done when the mono fold loses 3 LU or less.
8. Master per destination from the stems, never one file for all:
   - Spotify, Ad Studio or Direct IO: MP3, WAV or OGG, 44.1 kHz,
     stereo, 192 to 320 kbps, 50 MB or less, integrated loudness
     -16 LUFS plus or minus 1.5 and true peak at or under -2.0 dBTP
     (platform-specs ads/audio-ads.md, S112). [S17][S18]
   - Anghami: WAV, MP3 or OGG; 15 s recommended, up to 30 s; a
     small file limit and a bit-depth rule are on its page and must
     be read at the time. A third party gives 20 s, so the length
     is also open (platform-specs ads/audio-ads.md).
     [S19][unverified for limits beyond length]
   - UAE radio: fill the [spec intake](broadcaster-spec-intake.md);
     the station's traffic desk names the file (often a
     WAV at 48 kHz or 44.1 kHz) and the loudness; take it in
     writing, never assume. [unverified]
   Done when each master carries its spec line and a measured value.
9. Send for approval in the right order: the client's sign-off on
   the script and the sound, then the `arabic-editor`, then the
   station or platform. Clearance by a station is its own
   process; ask the media buyer for the station's script lead
   time and its rules on claims, comparisons, health, finance and
   religious words, and see [compliance](../../compliance/SKILL.md).
   Do not assume that a station accepts what the law allows or the
   other way round. [judgment]

## Decision points

- A client asks for 45 or 60 s: check the platform allows it (long
  form is 60 s in select markets, Direct campaigns). [S17] If not, cut,
  do not speed up.
- A client wants the film's voice-over lifted as it is: check it
  works with no picture. If a line says "as you can see", rewrite.
- A soundalike of a famous voice or song: decline; see
  [sound rights](../frameworks/sound-rights-and-consent.md).
- A spot for Ramadan: calm bed, no festive sting on the call to action
  (see [UAE angle](../uae.md)); and avoid a music bed in some
  contexts where the station asks for none. [unverified]
- A bilingual spot: one language per breath, the brand name in the
  language the client uses on the shop front.

## Choosing

- UAE radio (FM or DAB station): fill the spec intake first; the
  station's sheet sets file and loudness. A single streaming master
  does not fit, because stations differ and some check peaks harder.
- Spotify or other streaming audio ad: use the platform's sheet
  (stereo, -16 plus or minus 1.5, -2 dBTP); a -14 social master does
  not fit and is turned down.
- Podcast host read: the host's voice sells; script as bullets, not
  a word-for-word read, and take the loudness from the show's own
  chain (see the podcast chain file). A produced spot fits only when
  the client wants the same ad across shows.
- In-store loop: no loudness target from a platform exists; mix quiet
  and even, 12 dB gap, check it in the room, and loop at a pause.
- A film's voice-over lifted unchanged: only if it makes sense with
  no picture; otherwise rewrite, since "as you can see" fails.
- Bilingual: two spots, not one with a language switch, unless the
  audience mixes languages in one breath.

## Quality gate

- Words counted, time measured on the export.
- One master per destination; true peak and loudness on the file.
- Script and sound signed by the client and the `arabic-editor`.
- Rights line for voice and music with channel and term.
- Spot read back by `packages/audio-check` and the reader panel
  before release; the pack states `not checked`.

## Failure modes

- The read fills the slot to the last frame: the station clips the
  tail. Leave 0.5 s.
- A bed that is loud in the mids: the voice fights it. Duck and carve.
- A promo code spoken fast: it cannot be written down. Slow, repeat,
  or give a short word code.
- Mastering at -14 for a platform that asks for -16 and turns it
  down: the spot loses dynamics for nothing.

**Effort:** 1 to 2 hours a spot with one voice; add an hour per
extra language or destination.
Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
