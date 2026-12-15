# DAW and tool map

Verified: 2026-12-10

Read to choose which tool does which job, how this agent gets the
same result, and what line to write when the work passes to a
person. The agent opens no DAW; it works from numbers, the host's
tools and written specs. A person with the application follows the
spec. Control names change by version: the check runs against the live app.

## The map (tool: the senior's job; how this agent gets it)

- Pro Tools: sessions, delivery to broadcast and post houses, stems.
  The agent writes the stem list and a session spec; a person builds.
- Logic Pro: music, scoring, a sonic logo, loops. The agent writes
  the brief and uses generated music; a person edits the logo.
- Reaper: cheap, scriptable batch work, stems, renders. The agent
  writes a render spec; scripts are a person's.
- Adobe Audition: quick voice edits, repair, podcast work. The agent
  gives the repair route and a settings sheet.
- DaVinci Resolve Fairlight: picture-locked mix, loudness, ADR,
  stems. The agent uses the host's `film_finish` mix and the edit
  suite.
- iZotope RX: repair of clip, hum, click and spectra. The agent
  writes a repair spec; a person runs RX.
- CapCut audio: social drafts, auto captions, voice effects. A draft
  only, never the master.
- ElevenLabs: speech, music, effects, isolate, change, dub. A written
  request to the host; a signed plan pays.

Sources: iZotope's RX page names de-click, de-clip, dialogue
isolate and spectral repair [S29]; Blackmagic's Fairlight page,
Resolve 21, lists the audio page and its tools [S30]; Reaper's page
describes full multitrack recording, editing, mixing and mastering
and a downloadable trial (version 7.86, 2026-11-13) [S31]; Apple's
Logic Pro page describes music creation and sound design on Mac and
iPad [S32]. Pro Tools (Avid) and Audition (Adobe) pages could not be
read (403); their lines come from common practice. [judgment]
CapCut's audio controls are thin in its own help; treat each as
[unverified]. See the editors' table in the shared video-editing pack
(`tool-map`) for picture-side controls.

## What the agent does itself

Measures loudness, peaks and bands; runs the transcript check; sets
the engine's seven cues, the beat grid and a mix plan; renders a
draft with the host's `film_finish` and reads the measures. It does
not spend, record, or listen (see [tools](../tools.md)).

## When to hand over, and the line to write

Hand over to a person with a DAW when: a film needs many tracks of
foley and dialogue (Pro Tools or Fairlight), a sonic logo or a
tune is composed (Logic), a batch of 20 or more language versions
needs scripted renders (Reaper), or a recording needs spectral
repair (RX).

Hand-over line (copy to the pass):

> Hand-over: [tool] session for [film id]. Source: stems [names],
> 48 kHz 24-bit, start at 0, named per the stems list. Task: [one
> sentence]. Target: [LUFS, dBTP, length]. Do not change: voice
> level, cue frames [list]. Return: WAV stems plus the mixdown and a
> one-line note of what changed. Check on return: loudness,
> true peak, transcript, hand-over names.

Filled example (fixture), sonic logo plus a batch of 24 versions:

> Hand-over: Logic session for the Rimal logo sting; Reaper batch for
> 24 language versions. Source: stems `voice_ar`, `music`, `sfx`,
> 48 kHz 24-bit, start at 0, named per the stems list. Task: finish
> the 3-second logo in Logic; render the 24 versions in Reaper from
> the one mix. Target: -16 LUFS plus or minus 1.5, -2 dBTP, 30 s.
> Do not change: voice level, cue frames 0, 72, 690. Return: WAV
> stems plus the mixdown and a one-line note of what changed. Check
> on return: loudness, true peak, transcript, hand-over names.

For a picture-locked mix of foley and dialogue, name Fairlight or
Pro Tools in the first line instead. Say in the pass: "I open no
DAW; a person runs this session."

## Checking the returned session

1. Stems arrive named, at the right rate and depth, aligned at 0.
2. Mixdown is within 1 LU of target; true peak under the ceiling.
3. The transcript still matches the script.
4. The voice gap in speech is still 12 dB or more.
5. Nothing was added that the pass does not list.
6. The person records the app, version and plugins used.

## Choosing

- Do it yourself (measure, level, notch, fold): anything the agent's
  own tools can do and measure. A free tool the client's user can
  run beats a paid one nobody holds.
- Hand over: spectral repair that needs ears, a booth, a stage mix, a
  Dolby deliverable. Write the line from this file; a hand-over
  without a spec fits no job, because the return cannot be checked.
- Paid tools (a DAW licence, a restoration suite) are named "needs
  the owner"; nothing is bought. Where a free route reaches the
  same result at lower quality, say the loss in dB or minutes.
- A returned session: check it against the spec on the export
  before accepting; a "done" is a claim.

## Failure modes

- A CapCut draft sent as the master.
- A session returned at 44.1 kHz for a 48 kHz film.
- A plugin chain no one wrote down, so a re-cut cannot match.
- Handing over a mix instead of stems.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
