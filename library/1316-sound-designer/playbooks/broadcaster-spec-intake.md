# Broadcaster and radio spec intake

Verified: 2026-12-10

Read before any master for a UAE radio station, a television
channel, a venue screen, Spotify or Anghami. The rule: take the
destination's spec in writing, fill the sheet, and make one master
per row. Never assume a number.

**Trigger:** a brief names a station, channel, platform or venue.
**Inputs:** the media plan (from the media buyer), the destination's
written spec, the finished stems.
**Output:** a filled intake sheet in the `sound-pass`, one master
per row, each with its measured values.

## Who asks whom

The agency's media buyer (see `uae-media-buying`) or the account
manager asks the station's traffic desk or the platform for the
file spec. The sound designer writes the questions below and reads
the answer. The agent sends nothing to a station itself.

## The sheet (send these questions)

1. File type and wrapper: WAV, MP3, AAC; mono or stereo.
2. Sample rate and bit depth (44.1 or 48 kHz; 16 or 24 bit).
3. Length: exact running time and any silence head and tail.
4. Loudness: the target, the tolerance, the meter (BS.1770 or an
   older weighting), integrated or short-term, and what the
   station does if a file is off (rejects, or normalises).
5. True peak: the ceiling in dBTP.
6. Loudness range or dynamics limit, if any.
7. Slate, ID, copy code and traffic code the file name must carry.
8. Lead time to clearance and to air; who clears the script.
9. Script rules: claims, comparisons, health, finance, religious
   words, children's voices, a phone number or web address.
10. Music rules: a bed allowed? A licence line wanted? (see
    [music clearance](music-clearance-request.md))
11. Language: Arabic, English, both; a subtitle or caption need.
12. Delivery route: upload portal, email, a courier of media.
13. For a venue screen or LED wall: its refresh rate, the frame rates
    its controller accepts, and whether it resamples.
14. Whether the venue will set the controller to a multiple of our
    delivery rate, and who confirms that in writing.

Done when every line has an answer in writing, or `not given`; a
`not given` row is held, not guessed. Questions 13 and 14 go through
the account manager to the venue; the method for the answers is
"Refresh cadence on a venue screen" below.

## What is known (sources read 2026-12-10)

- EBU R 128 s1, short-form content (adverts, promos): programme
  loudness -23.0 LUFS, maximum short-term loudness -18.0 LUFS,
  maximum true peak -1 dBTP, loudness range not applicable.
  R 128 s1 b: "a tolerance of ±0.2 LU is allowed" for QC
  measurement error; true peak ±0.3 dB. The V5 text of R 128 h gives
  ±1.0 LU only where the target is not practically achievable; a ±0.5
  LU tolerance is only in its history table, so take it from the
  broadcaster's sheet, not from R 128 [S40203] [S38702]. Meter: BS.1770-5, LFE
  not counted ([levels](../frameworks/levels-ducking-and-bands.md)).
  Re-read today on the EBU pages: the same figures stand, and the
  full R 128 (2023) adds the plus or minus 1.0 LU live allowance and
  a lower target "on purpose" flagged. [S12800][S12801]
  This is a European recommendation; a UAE station may use another
  figure. Whether a given UAE broadcaster follows it is not
  confirmed. [unverified]
- Spotify audio ads: -16 LUFS plus or minus 1.5, true peak -2 dBTP
  (see [radio and audio spot](radio-and-audio-spot.md)). Spotify's
  own music normalises to -14 LUFS in playback, which does not
  apply to ads. [S17][S27]
- Anghami: audio ads of 15 s (recommended) up to 30 s in WAV, MP3 or
  OGG, from a search snippet; its help page returned an error (403)
  and was not read in full. Size, bit depth and loudness are
  unknown: ask the platform's ad contact. [S19][unverified]
- A UAE radio or television station: no public spec was found by
  the agency; take it from the traffic desk. [unverified]

More EBU detail (radio and streaming ranges, dialogue loudness,
dialnorm, re-encode peak) is in
[broadcast loudness documents](../frameworks/broadcast-loudness-documents.md);
a chain's sound-to-picture limits are in
[beat grid and sync](../frameworks/beat-grid-and-sync.md).

## Masters

One file per row of the sheet, made from the stems, never by
converting another master. Measure each export with a BS.1770 meter
(integrated, short-term maximum, true peak); write the values and
the date. When the station gives only "normalised", make the master
at -23.0 LUFS and -1 dBTP for broadcast as the safe default and say
so as an assumption. [judgment]

## Worked example

Daleel Home Care: a 30-second Emirati Arabic radio spot, Spotify and
Anghami. Sheet: station asks for WAV 48 kHz, 24-bit, stereo, -23 LUFS
integrated, peak -1 dBTP, traffic code DH-30-AR, clearance lead
time 5 working days (as told by the buyer, written back). Masters:
(1) station WAV at -23.0; (2) Spotify MP3 44.1 kHz 256 kbps at
-16 LUFS, -2 dBTP; (3) Anghami WAV 30 s, loudness open, hold until
answered. The 45-second request is cut to 30 s, not sped up.

## Choosing

- A station that sends a sheet: use the sheet, whatever it says; fill
  the 14 questions only for rows it leaves blank.
- A station that sends nothing and a deadline near: make the -23.0
  LUFS, -1 dBTP master as an assumption, say so, and keep the stems
  so a second master takes minutes. Do not send the social master:
  it would be rejected or turned down.
- Spotify or Anghami: Spotify has a written sheet (-16 plus or minus
  1.5, -2 dBTP); Anghami's limits are unread, so ask, and hold.
- A venue screen: one more row, not a conversion. Ask for its refresh
  rate first; picture cadence decides the delivery frame rate and
  the sound follows the picture. Playing the online cut at another
  rate fails: pitch and running time both move.
- A venue with no controller access: accept judder on pans and list
  those shots; do not re-time audio to hide it.

## Refresh cadence on a venue screen

Read when a film plays on an LED wall or venue screen as well as
online. Refreshes per frame = refresh rate / frame rate; the pattern
of repeats is the refresh cadence.

1. Ask the venue (through the account manager) the wall's refresh
   rate, the frame rates its controller accepts and whether it
   resamples (questions 13 and 14). Done when all three are written.
2. Run `node scripts/refresh-cadence.mjs <refresh> <fps>`. When the
   ratio is not whole, the repeat pattern is uneven (for example 2, 2,
   3, 2, 3) and pans and tracking shots judder. Done when each shot
   with a pan, a track or a scroll is listed as at risk.
3. Offer, in order: the venue sets the controller to a multiple of the
   delivery rate; or deliver at a rate that divides the refresh rate;
   or accept the judder and say where. Done when one is chosen in
   writing.
4. A venue master is its own row: one master per destination, never a
   conversion of another master. Stems are rate-independent, but the
   beat grid and the cue frames are re-derived at the new rate. Done
   when the grid and cue frames are re-run.
5. If the picture speed changes, the audio changes with it: state the
   ratio, the pitch in cents and the new tempo (the script's third
   argument, the old rate, prints them). Done when the three are
   written, or the speed is held and the frames repeated instead.

Worked example (invented): a Dubai mall wall refreshes at 60 Hz and
its controller accepts 24, 25, 30 and 60 fps. The online cut of the
film is 25 fps. `refresh-cadence.mjs 60 25` prints: 2.4 refreshes per
frame, not whole; repeat pattern 2, 2, 3, 2, 3. The slow push-in at
0:11 to 0:14 will judder. `60 30` prints 2 per frame, whole. Choice:
ask the venue for 30 fps and re-render the venue master from the
edit at 30 fps with the grid and cue frames re-derived; the running
time is unchanged. The rejected alternative, playing the 25 fps cut
at 24 fps: `60 24 25` prints x0.9600, pitch -70.7 cents, tempo
x0.9600: the 30 s film runs 31.3 s and the voice is audibly low.

## Failure modes

- One file for all destinations.
- A loudness figure from memory, not from the station.
- Measuring the timeline, not the export.
- Sending before the script clearance lead time.
- A venue master made by converting the online cut.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.

## Hand-in check

Ask before sending:

- Does every row of the sheet have a written answer or `not given`?
- Is each master made from the stems for its own destination, with its
  measured values and the date?
- For a venue: is the refresh cadence written, with the shots at risk?
- Did the sheet go to the station or venue through the account manager,
  with nothing sent by me, and nothing sent to the owner?
- If a delivery was refused, is the reason one sentence with the
  nearest workable alternative in the same reply (ledger 4gi)?
