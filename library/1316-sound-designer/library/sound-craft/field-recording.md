# Field recording: ambiences, spot effects and a sound library

Verified: 2026-12-14

Read when a film needs a sound that no library gives honestly (a
dhow engine, a souq at closing, a date-palm in wind, a showroom door)
and a person with a recorder can capture it, or when the agency wants
to build a small library of its own. The voice and presenter side is in
video-production [capture sound and voice][capture-sound-and-voice];
the Foley and ADR request is in [foley and ADR request][foley-and-adr-request];
licensing of what others recorded is in [music sources][music-sources].
The agent cannot record: it writes the brief, then checks and files what
comes back.

**Trigger:** the sound is the story, or the library has no honest match.
**Inputs:** the spotting list, the places and times, the person and
recorder named in the plan.
**Output:** a recording brief, a check of the returned files, and a
catalogue line for each file kept.

## What a top practitioner holds

- Record more than you need, and wild: ten minutes of ambience beats a
  loop that repeats; 30 to 60 s of room tone at every location.
  [judgment]
- Gain staging decides the noise floor. Set the recorder so the loudest
  event peaks near -12 dBFS (a shout or a slam may reach -6); a quiet
  ambience at that gain sits at -40 to -50 dBFS in a quiet place. Never
  raise a quiet recording later: record the quiet at a higher gain with
  a quiet microphone. [judgment]
- Distance is level: a source loses about 6 dB each time the distance
  to the microphone doubles, in open air (inverse-distance law);
  a source at 1 m recorded at 2 m sits 6 dB lower and gains 6 dB of
  room.
- Wind is the first enemy outdoors: a windshield and a high-pass at
  80 to 120 Hz at capture, never relied on later. In the UAE the
  shamal and a sea breeze both reach a microphone; a heavy fur cover is
  not optional on a beach or a rooftop. [judgment]
- Heat, humidity and sand are equipment risks: do not leave a recorder
  in a parked car; let a cold case warm before opening it in humid air to
  avoid condensation; keep sand off connectors. [judgment]

## Method: the recording brief

For every item: the sound in words, the place, the time of day (a
souq at 06:00 differs from 21:00), the duration, the distance and the
angle, mono or stereo, and the file name. Standing settings: 48 kHz or
96 kHz, 24-bit WAV, peak near -12 dBFS, no automatic gain, no
compression, no noise reduction in the recorder, a slate said aloud at
the start (place, take, date) and a clap. [judgment]

Four recordings per sound: close and dry (the hero), the same at a
medium distance, a wide stereo ambience, and 30 to 60 s of room tone.

## Method: check what comes back

1. Technical: format, rate, bit depth, duration, no clipping over -3
   dBFS, mono files not two identical channels unless asked.
2. Noise floor: RMS of a pause. A hero take wants 40 dB between its
   peak and the pause floor. [judgment]
3. Contamination: a siren, a plane, a voice, a call to prayer, a mobile
   phone. A voice of a person who can be identified is a consent issue
   ([permits and consent](../../../video-production/permits-and-consent.md));
   a call to prayer or recitation is never a bed
   ([UAE angle](../../uae.md)).
4. Name: `place_sound_take_date.wav`, no spaces or Arabic script in the
   file name so every tool opens it.
5. Catalogue line: file, place, date, who recorded it, rights (a
   release in writing, or "recorded by the agency's own person under
   work-for-hire"), tags, and the licence if it is shared.
6. Metadata: write the description and date into the file's
   [bext chunk](file-metadata.md); check it survives the
   edit.

## Choosing

- Record when the sound is the hero (a pour, a hinge, a market) and a
  person can reach it; take from a licensed library when it is a
  background; generate when it is a sketch.
- Close and dry fits a hero effect or Foley; a wide stereo
  ambience fits a bed under a whole scene; neither fits a voice.
- A phone recorder fits a quick reference or a scout; a field recorder
  with a good microphone fits anything that goes to air.
- Record at the shoot (wild tracks) when you already have a crew; hire a
  person when the sound is elsewhere.

## Worked example, invented

Hatta Honey House needs the sound of a hive being opened and of the
valley at dawn for a 45 s film.

- Brief: hive lid, frames sliding, light bee hum at 0.5 m and 2 m, mono
  close; valley dawn, stereo, 5 minutes, 06:00; 60 s room tone in the
  shed. Wind: fur cover, high-pass 100 Hz at capture.
- Return: hum at 0.5 m peaks at -14 dBFS, floor -58; at 2 m the hum reads
  6 dB lower; no contamination except a car at 3:10 of the dawn file,
  which is cut. Rights line: the beekeeper's written release for the
  voice-free file; none needed.
- Filed: `hatta_hive-lid_t3_2026-12-14.wav` with its catalogue line.

## Hand-in check and gate

Hand in: the recording brief, the returned file list with floors and
peaks, the contamination notes, the catalogue lines. Gate: every file
has a rights line; hero takes have 40 dB between peak and floor; no
identifiable voice without a release; names clean; bext written and
checked after the first edit.

Guidance for sound craft only; recording people or places may need
permits, see compliance [outdoor and site permits][outdoor-and-site-permits].

[capture-sound-and-voice]: ../../../video-production/capture-sound-and-voice.md
[foley-and-adr-request]: ../../playbooks/foley-and-adr-request.md
[music-sources]: music-sources.md
[outdoor-and-site-permits]: ../../../compliance/outdoor-and-site-permits.md
