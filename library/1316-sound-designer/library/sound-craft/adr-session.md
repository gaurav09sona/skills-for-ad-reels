# ADR session: cue, record, comp, fit and match

Verified: 2026-12-13

Read when a line is being re-recorded to picture: the brief, the cue,
the booth, the takes, the sync and the room. The decision to do ADR at
all, and the request sheet, are in
[foley and ADR request][foley-and-adr-request]; this file is the
session. The agent cannot record: it writes the session sheet, runs
the checks on returned files, and fits the take. A booth, a performer
and a director are people; none is bought here.

**Trigger:** [repair dialogue][repair-dialogue] failed, or the line
changed after the shoot.
**Inputs:** locked cut, production audio for the line, the spotting
list, the Arabic editor's signed text.
**Output:** a fitted, matched line in the dialogue premix, with its
check numbers.

## What a top practitioner holds

- ADR is a performance first and a sync job second. A perfectly
  synced flat take is worse than a live one 2 frames late.
- The new line must be clean enough to take the room back. Record dry
  and close, then put the original space on it afterwards; a room
  recorded in cannot be removed [S6916].
- Use the production microphone type and distance if it is known; the
  tone then matches before any equaliser [S6916].
- Looping: the performer hears the original, then speaks to picture.
  Audio looping (the original stays audible between attempts) gives
  the best match and takes longest; visual looping is faster; many
  engineers mix both [S6916].
- Cue with three beeps one second apart, the last one second before
  the first word [S6916]. Break long lines into short loops to keep
  the sync [S6916]; four to six seconds is the agency's limit.
  [judgment]

## The session sheet

For each line: id, timecode in and out, original text, signed Arabic
or English text, the reason (noise, performance, rewrite), emotion
1 to 5, the production mic and distance, the room, the reference clip.
Group by performer, then by scene, so a performer is called once.

## Steps

1. Spot: list every line; rank by reason. A line that repair can save
   is not ADR. Keep the cut line count low; each line costs a
   performer's time.
2. Booth: dead acoustics, air conditioning off or measured. The
   Gulf's cooling units hum at the 50 Hz mains and its harmonics;
   check with a spectrum before the first take. [judgment]
3. Mic: same type as the shoot if known, at the original distance and
   angle. Record a second track from a wider mic if the booth allows
   (a choice of room later). [judgment]
4. Gain: peaks near -12 dBFS, 48 kHz, 24-bit, so a shout does not clip.
   [judgment]
5. Cue and loop: beeps, then the line. Record 5 to 8 passes per line.
   [judgment] Ask for the physical state of the scene (running, lifting,
   whispering) rather than a read.
6. Comp: pick the best phrase of each pass, join on a pause or a
   consonant, never mid-vowel, with a fade of 5 to 20 ms.
7. Fit: find the offset against the production audio and move the line
   as a whole; then retime single words only if a mouth shows it.
   Method below.
8. Match: tone, room, then noise ([dialogue premix](dialogue-premix.md)).
9. Log: the take chosen, the offset, the stretch used, the checker.

## Method: measure the offset, then fit

Rule: move the line, do not stretch it, unless a mouth demands it.

1. Take the amplitude envelope of the guide (production) line and of
   the ADR line in 1 ms steps; cross-correlate; the peak lag is the
   offset. Words differ in timbre, so use the envelope, not the
   waveform.
2. Run here (invented 6 s line; the "ADR" was the guide delayed
   118 ms, then band-limited, 6 dB quieter, with a noise floor): the
   envelope lag read 118.0 ms, which is 2.95 frames at 25 fps.
3. Shift by whole samples, then check the plosives (p, b, t, d, k)
   land on the lip closure within 3 frames; grade A within 3 frames,
   B within 6 ([dub an Arabic film](../../playbooks/dub-an-arabic-film.md)).
4. If the lag is under 0.5 frame, leave it. Over 6 frames after a
   whole-line shift means a different pace: ask for a new pass.
5. Time stretch only the word that needs it, within plus or minus 3%
   of its length; more sounds processed. [judgment]

Start: whole-line shift, no stretch. Depart: a rhythmic spot line cut
to a beat grid: fit the stress word to the beat
([work to the beat grid][work-to-the-beat-grid]). Trap: matching
the end of a line and letting the start drift; check both ends.

## Match the noise floor

A cleaner line than its neighbours is the tell. Measure the room tone of
the scene (RMS in a pause) and the ADR line's floor; add room tone
under the ADR until the two floors are within 3 dB. [judgment] Never
add noise over a stretched or clicking join; fix the join first.

## UAE conditions

- Arabic: the Arabic editor signs text, numbers and names before the
  booth; a Gulf voice must be checked by a native listener
  ([native-listener test](../../playbooks/native-listener-test.md)).
- Ramadan hours move studio availability; book earlier and ask for
  evening slots. [judgment]
- Outdoor noise near a booth: the call to prayer carries at set times;
  stop the take, do not clean it later.
- Remote ADR (the performer in another city, recording locally) is a
  person's hand-over route; ask for a clap or a beep at the start of
  each file and 10 seconds of room tone.

## Choosing

- Re-record when the performance or words must change; repair when
  only noise is the fault; a generated replacement voice fits only a
  voice that has given consent
  ([sound rights](../../frameworks/sound-rights-and-consent.md)).
- Audio looping fits an emotional scene with a seasoned performer;
  visual looping fits a short line or a presenter new to the booth;
  neither fits a brand voice-over on no picture: record to the cut.
- One mic fits a close dialogue line; two mics fit a scene that moves
  between rooms and needs a choice of space later.
- Whole-line shift fits almost every line; word stretch fits a hero
  line with a visible mouth in close-up.

## Worked example, invented

Hatta Honey House, a 45 s film. The founder's line "From the mountain
to your table" at 0:21 has a generator hum. Repair cannot clear it (the
transcript still misses "mountain"). Session sheet: line 3, reason
noise, emotion 3, lavalier at 20 cm, booth recorded with the same type.

Result: pass 4 chosen, offset 118 ms (2.95 frames at 25 fps), shifted
by 118 ms, plosive "t" in "table" on closure within 1 frame, grade A.
Room tone of the scene was -52 dBFS RMS in the pause; the ADR floor was
-64 dBFS, so the scene's room tone was laid under the line, putting
both floors at -52 dBFS, inside the 3 dB limit.

## Hand-in check and gate

Hand in: session sheet, chosen takes, offsets in frames, stretch
percent, floor figures, grade per line. Gate: every line grade A or
B with the reason for B; floors within 3 dB; no join audible on
headphones and on a phone speaker; consent on file for any voice used.

Sources: [S6916]. Guidance for sound craft only.

[foley-and-adr-request]: ../../playbooks/foley-and-adr-request.md
[repair-dialogue]: ../../playbooks/repair-dialogue.md
[work-to-the-beat-grid]: ../../playbooks/work-to-the-beat-grid.md
