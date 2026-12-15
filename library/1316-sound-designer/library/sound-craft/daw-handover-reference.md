# DAW hand-over reference: the session sheet and what is known per tool

Verified: 2026-12-14

Read when a job goes to a person's digital audio workstation (a DAW):
a dubbing mixer, a freelance editor, a client's own studio. The map of
routes (engine, ElevenLabs, a person's DAW) is in
[DAW and tool map][daw-and-tool-map]; the open tools the agent runs
itself are in [audio open tools](audio-open-tools.md). The agent cannot
open a DAW, so this file does two jobs: it gives a session sheet any
workstation can follow, and it states what was read about each tool, and
what was not.

## What a top practitioner holds

- Every professional workstation does the same eight things: tracks,
  buses and sends, clip gain, automation, a sample-accurate timeline
  at a stated frame rate, a loudness meter, stem export and a way
  to import an edit (AAF, OMF or a stems folder). A good hand-over asks
  for those, not for a keystroke.
- A session that opens at the wrong rate, frame rate or start time costs
  hours. The sheet below prevents it.
- The interchange route from the picture editor (AAF, XML, OMF) is
  covered in video-editing
  [conform and interchange](../../../video-editing/conform-and-interchange.md);
  say which route the editor can write before the mixer is booked.

## The session sheet (copy for every hand-over)

- Project: title, version, date, the person who owns the session.
- Rate and depth: 48 kHz, 24-bit, WAV (or BWF). [judgment] Never 44.1
  for a film.
- Frame rate and start time: for example 25 fps, start 01:00:00:00;
  2-pop one frame, two seconds before the first picture frame.
- Reference picture: file name, codec, burnt-in timecode yes or no.
- Tracks by name: dialogue (one per speaker), voice-over, music,
  effects, ambience, Foley; one bus each plus returns
  ([mix space and buses](mix-space-and-buses.md)).
- Levels: dialogue target, music gap, loudness target and ceiling per
  destination, with the meter named.
- Deliverables: stems and their names
  ([stems and hand-off](../../playbooks/stems-and-hand-off.md)), M and E,
  formats, file naming.
- Metadata: description, originator, time reference
  ([file metadata](file-metadata.md)).
- Notes: what was repaired, what was generated, the rights lines, who
  signs.

## What is known about the tools

- Reaper: a commercial workstation with a 60-day full-function
  evaluation and tiered licences; read the price on the day [S6939]. Its
  user guide is published on its site and matched version 7.86 at the
  date read [S6940]. Needs the owner to
  buy. The agent has not run it.
- Audacity: a free open-source editor and recorder [S6938]. Good for
  cut, noise profile, label and export; not for a bus-based film mix.
- Ardour: a multitrack recorder and mixer with its own site [S6937];
  licence and price not read. [unverified]
- Pro Tools, DaVinci Resolve Fairlight, Logic Pro, Nuendo: their pages
  could not be read or are not open to this pack
  ([sources](../../sources.md)), so no control or menu is named here. A
  person using them reads the sheet above. Fairlight inside Resolve is
  the natural route when the picture is cut in Resolve. [judgment]
- Dolby Atmos work: a renderer application and a workstation that
  supports it are needed ([Atmos and binaural][atmos-binaural-and-downmix]);
  the Renderer guide read is version 3.0 [S6941].

## Choosing

- Ask a person with a workstation when the job is a hero film, a
  multi-voice mix, an Atmos or 5.1 deliverable or a stage booking; the
  agent's own FFmpeg and Python route fits a spot, a social cut and a
  batch.
- Reaper fits a freelancer who wants a low licence price and
  scripting; Audacity fits a quick edit; an editor's own suite
  (Fairlight, Premiere's audio tools) fits a job already in that suite.
- Never pick a workstation because it is fashionable; pick the one the
  receiving person already runs.

## Worked example, invented

Hatta Honey House's film goes to a freelance mixer with Pro Tools.
The sheet: 48 kHz, 24-bit, 25 fps, start 01:00:00:00, 2-pop at
00:59:58:00, tracks dialogue (founder, beekeeper), voice-over, music,
effects, ambience; loudness -23 LUFS (0.2 LU meter error), true peak
-1 dBTP for a broadcaster [S6900]; stems and M and E due as 24-bit
WAVs; AAF from the editor. The mixer replies with the stems and the
loudness report; the agent measures them.

## Hand-in and gate

Hand in: the completed sheet, the reference picture, the stems and
interchange file, the rights lines. Gate: every field filled; frame
rate and start time stated twice; the receiving person confirms they can
open the interchange file before the booking.

Sources: [S6900][S6937][S6938][S6939][S6940][S6941].

[atmos-binaural-and-downmix]: atmos-binaural-and-downmix.md

[daw-and-tool-map]: ../../frameworks/daw-and-tool-map.md
