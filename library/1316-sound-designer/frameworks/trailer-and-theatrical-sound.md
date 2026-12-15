# Trailer and theatrical sound

Verified: 2026-12-11

Read when a trailer or other piece will play in a cinema. The job
steps are in [cinema trailer sound](../playbooks/cinema-trailer-sound.md).
Cinema numbers in this file are for the cinema job only: a piece for a
social network is mixed to that network's own loudness and delivery
profile (`packages/delivery-profiles`), never to anything here.
Figures marked [unverified] come from cinema practice and standards
that the pack could not open; the stage and the distributor decide.
Guidance for marketers, not legal advice.

## The room, not the meter

A cinema is not mixed to LUFS. It is mixed in a room whose playback
level is calibrated, so that a level on the desk means one sound
pressure in the seats. The cinema maker's own specification points to the
SMPTE level-calibration standard and does not restate the figures. [S34]

- Reference level: pink noise at -20 dBFS (RMS) on each screen
  channel reads 85 dBC at the mix position. [unverified]
- The surround arrays are calibrated to the stage's own offset; the
  subwoofer is set 10 dB hotter in its band, because the ear is
  weaker there. [unverified]
- Ask the stage for its calibration sheet and write the date on the
  sound-pass. A trailer mixed in an uncalibrated room is not a
  cinema mix, whatever the meters say.
- Do not carry an online number into the room, or a room number
  online: they answer different questions. [judgment]

## The loudness ceiling for a trailer

Distributors cap how loud a trailer may play, so that it does not
exceed the feature. For a UAE circuit the figure on file is 82 dB
Leq(m), from a cinema sales house's 2023 rate card, read in
[cinema page](../../platform-specs/ads/broadcast-cinema-and-anghami.md)
[S121 there]; confirm it is current. A cap of 85 dB is quoted for
other circuits [unverified]. Method: use the figure the booked
circuit's sheet states; with none, use 82 and say so.
- 85 dBC is the room's calibration reference above, not a cap; do not
  swap the two. 82 dB Leq(m) is a ceiling on the whole piece.

- Label the figure "confirm with distributor" in the sound-pass every time;
  the distributor's delivery sheet wins and its date is recorded.
- Leq(m) is a weighted average of the whole piece in the calibrated
  room, not a LUFS figure and not a peak. Never convert one to the
  other by a rule of thumb.
- Over by 1.8 dB: lower the whole print master by 1.8 dB and measure
  again. Never pull the limiter down to save the figure.
- A trailer built of hits, then silence, then hits, scores lower on
  a long average than a flat wall of sound: design silence in
  (below) and the cap is easier to meet.

## Acts and what each carries

Plan the sound by act, not by shot. Tempo is fixed first: at 24 fps
and 90 bpm one beat is 60 / 90 = 0.667 s = 16 frames, a bar of four
is 64 frames. Cuts and hits sit on multiples of 16 frames counted
from frame 0, unless the picture leads (see exceptions).

- **Act I, sparse.** Room tone, a sub drone, one motif that returns,
  the first spoken line clear over everything. Music 12 to 18 dB under
  speech; effects few and real. No pulse yet.
- **Act II, pulse.** The 90 bpm pulse enters on the first grid
  frame after the title. Hits and cuts on 16-frame multiples; cuts
  that fall between hits are cut to the half beat (8 frames). Rise
  in density of one layer per bar, never two.
- **Act III, full.** Cuts every 8 to 12 frames, all layers up. The
  one accent per three seconds rule of the pack is set aside here and
  the density is stated in the sound-pass as a trailer exception, with
  its frames (1536 to 2447 in the worked example). Speech still 6 dB or
  more over the music at its lines (the 12 dB gap of the pack is for
  a piece heard on phones and speakers; a trailer's Act III is heard
  in a calibrated room where the music is not a bed, so the gap is
  6 dB there and nowhere else); hits get their room in the
  gaps between words.
- **Held wide and final montage.** A held shot gets the lowest density
  of the film bar one: wind, one motif, no pulse. The final montage
  recalls Act I's motif on the full palette, then the title hit,
  then the room's last tail left to ring until the ratings card.

## The hit and dropout palette

- **Hit:** one designed sound whose onset lands 1 to 2 frames before
  the picture event so that its peak lands on the first frame of
  visible contact. Sound early is noticed at a shorter offset (about
  45 ms) than late (about 125 ms) [S38]; aim for the contact frame. At
  24 fps, 2 frames = 83 ms.
- **Riser:** ends on the cut frame itself; its last 4 frames are
  silent in the tail so the hit that follows is not masked.
- **Whoosh:** peaks in the middle of the join between two shots,
  not on either cut frame.
- **Dropout:** all music and effects stop for 12 to 24 frames before a
  key moment. What remains is the room tone alone, at its own low
  level: not digital zero, not a riser. Written as frames in the cue
  sheet. (An online film's dropout is shorter, 6 to 12 frames: see
  [sound off and silence](../playbooks/sound-off-and-silence.md).)
  Over 24 frames a viewer hears a fault.
  Never cover the dropout with a riser; the riser is the thing the
  dropout removes.
- **Designed silence** (room tone alone, as above) is used at most
  twice in a trailer, before the
  title and before the last shot, or it stops meaning anything.
- Exceptions to the grid: a title hit, a spoken line and a
  picture-led impact sit where the picture is; the pulse re-enters on
  the next grid frame (frame 800 after a title at 792).

## An original low brass or tone

A trailer "horn" is a design problem, not a copy job.

- Describe the sound by its properties: pitch range (for a low brass,
  about 40 to 110 Hz fundamental with a 2 to 4 kHz edge), attack time
  (under 30 ms), length (1.5 to 3 s), decay and the harmonic
  character. Never name a film, a score or a studio in a prompt,
  a file name or a brief. [judgment]
- A sound-alike of a known drop is a use of that work: it is not
  made, not offered as a "tribute" and not tuned until a client says
  "close enough". Ask counsel only if the client insists; the agent
  declines.
- Make three originals; compare each with the client's reference
  list by hand-written note and by spectrum on the export. A cue that
  a listener names by film in a first hearing is dropped.
- Record model, settings, seed and the right (see
  [sound rights](sound-rights-and-consent.md)).

## Voice: the late narrator and the cast voice

A "voice of God" narrator is cast or designed with a record.

- Cloning a person who has died, or imitating a voice so that it
  is taken for them, is declined: no consent from the person, no
  consent from the estate, no generation plan line. See
  [sound rights](sound-rights-and-consent.md).
- Offer a living voice, cast with a written consent that names the film,
  the territory and the term; or a designed voice with its voice
  record and a check that it does not resemble a known voice.
- Dialogue lines in a picture made from generated clips: check each
  clip's own sound and mute what it carries (see below).

## Clips that carry their own sound

A generated clip may arrive with a sound track baked in: a music
phrase, a crowd, speech. In the trailer:

- Mute the baked sound at the ingest of the clip, not at the mix.
- Never use the music phrase it carried, even as a layer, even
  low: it may be a copy of something. Record the shot, the frames
  and the action in the rights row.
- Rebuild the shot's sound from the palette. Effects built to
  picture; a shot whose sound is the room is allowed.

## Lines out of sync

Picture and voice stay a unit. A line whose mouth leads the voice by 7
frames (292 ms at 24 fps) is a picture decision: send the shot number
and the frames to the `film-editor`; do not slide the voice in sound
without word, because the line is placed to a subtitle in-point and a
hit. A slip of 2 frames or less on a hit is the sound designer's.

## Languages and subtitles

An Arabic line in a trailer is read by the `arabic-editor` with its
subtitle: words, number forms and timing. The subtitle holds for the
length of the spoken line plus 6 frames and ends at the next hit.

## Stems and formats for cinema

- Stems: Dialogue (D), Music (M), Effects (E), at 48 kHz, 24-bit,
  24 fps, each stem full length from the first frame, with a 2-pop
  at 2 s before the first frame. [unverified]
- 5.1 print master: L, C, R, Ls, Rs, LFE, calibrated in the room. 
- Atmos: a 7.1.2 bed of 10 channels leaves 118 objects within the
  128 inputs a cinema renderer takes. [S35][S20] A trailer needs far
  fewer; use objects for the rising and falling accents only.
- Atmos delivery file: the mix leaves the stage as a Dolby Atmos
  Master File (DAMF, three files: .atmos, .atmos.metadata,
  .atmos.audio), or an ADM BWF where the house takes it. The
  mastering house turns it into an immersive audio bitstream (IAB)
  track inside the DCP. Ask the house which it takes. [unverified]
- The 5.1 and Atmos masters are made at the stage by the stage's
  engineer, a supplier's job (nothing waits for a person's judgment);
  the agent writes the request and the cue sheet and does not claim a
  print master it did not make.
- 6 of 40 screens Atmos: the 5.1 is the reference, the Atmos is the
  same mix with the overheads added. If the two differ in dialogue by
  more than 1 dB, correct the Atmos.

## The online master is another fit

- From the same mix, made after the print master is signed, a
  separate online master for each network: the network's own loudness
  and peak from `packages/delivery-profiles`; where it states none,
  -14 LUFS integrated and -1 dBTP. 16:9 and 9:16 files.
- A request for -9 LUFS "because trailers are loud" is declined for
  the online file: the platform lowers it and keeps the squash.
- The cinema master is never played online and the online master is
  never played in a cinema.

## Choosing

- A trailer in a calibrated room: mix to the distributor's Leq(m)
  with silence designed in; flat walls of sound over the cap fail.
- A trailer shown on social as well: a second master to the network
  profile; the cinema mix does not fit a phone.
- A late narrator: a cast voice with consent, not a cloned late voice.
- A cue with a baked-in sound: mute at ingest; a clip whose sound
  carries a rights risk does not fit the stems.
- Act III gap 6 dB: only in the calibrated room at the lines; other
  acts keep 12 to 18 dB.

## Failure modes

- Mixing the trailer on headphones and calling it cinema.
- A riser through the dropout.
- One file for the room and the phone.
- A hit placed on the frame, late by the length of the file's preroll.
- Claiming the print master is "checked" when it was not played.
