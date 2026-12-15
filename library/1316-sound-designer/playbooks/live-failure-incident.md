# Live failure incident

Verified: 2026-12-11

Read when a film already on air or online fails on sound: a
station rejects the master, a music licence turns out too narrow, or a
viewer says a voice sounds like a known person. Order: contain,
measure, read the text, replace, record, tell. The station's own written
specification and the licence's own words decide; this file does not.

**Trigger:** a rejection, a licence reading, or a complaint, on a piece
that is running or booked.
**Inputs:** the master as run, the station's reply, the music licence
text, the complaint, the media plan with spend left, the clock to the
next booked slot.
**Output:** an incident plan: what stops now, what stays, the work by
hour with an owner, each replacement master with its measured target,
the record, and the decisions for the client's authorised user.

## Steps

1. Contain first, in the first 30 minutes. List every placement
   (TV channels, video pre-roll, social, own channels) and mark each
   `stop`, `keep` or `hold for answer` with the reason. Pause is
   cheap, a breach is not; media spend left is not a reason to
   run. The agent writes the stop order; the client's authorised user
   or media buyer presses it.
2. Read the licence text word by word. Write the exact words, then
   the use each allows or does not (below). Done when every placement
   has a line citing a word of the text.
3. Measure the master as run, on the export: integrated loudness,
   true peak, loudness range, short-term maximum. Done when the numbers
   sit beside the station's target.
4. Compute the fix (below) for the 30, 15 and 6 s files separately.
5. Replace the music, never edit it: a new licensed or generated
   track with a clearance request
   ([music clearance](music-clearance-request.md)). The old track,
   re-pitched or re-cut, is still the old track.
6. Test the voice against the complaint (below).
7. Ask the station the question that was skipped: its written spec for
   loudness, peak, file format, length and slate, before the new master
   goes. Write the question and the answer into the record.
8. Remix once, fit three lengths, measure each on the export, send.
9. Tell the client the truth with a time: what was wrong, what is
   stopped, what is promised and by when, what is not known.
10. Keep the record: the master as run, its numbers, the licence text,
    each decision with its owner and time, the replacement's rights row.

## Reading the music licence

- "Online": a brand's own web and social posts, organic. It does not
  say paid, and it does not say broadcast.
- "Non-broadcast": excludes television and radio, by any channel,
  including a channel's own web player.
- "Paid social needs a separate commercial licence": every boosted post,
  every ad on a social network, off until that licence is in hand.
- Silence on a use (a video pre-roll on a video platform) is no right:
  hold the placement and ask the rights holder in writing. A reading
  of "online" that stretches to an ad is the agent's guess, not a right.
- A CEO's or founder's account that runs the film as an ad is paid
  social; one that posts it organically is online. The placement's
  type decides, not whose account it is.
- Where the licence and the media plan differ, the licence wins.
- Quote the words, never paraphrase them to the client; a lawyer on
  the client's side confirms. [judgment]

## Gain-fix arithmetic

Gain moves loudness and peak by the same amount in dB; it does not
change the loudness range or the gap between voice and music.

- New gain = target - measured. Target -23.0 LUFS (station within
  1 LU), measured -16.8: gain = -23.0 - (-16.8) = -6.2 dB.
- True peak after = old peak + gain: +0.4 - 6.2 = -5.8 dBTP, well
  under the -1 dBTP ceiling, so no limiter is needed.
- Short-term maximum moves the same: if it was -14.0 it becomes
  -20.2; check it against the station's maximum short-term figure
  where one is stated (-18 LUFS in [S25]).
- The gain fix is the proof of the arithmetic on the failed master.
  The new mix is measured afresh and its own gain is computed.
- Measure again on the export. Done when each of the 30, 15 and 6 s
  files shows integrated loudness inside the tolerance and peak
  under the ceiling, with loudness range written beside it.
- A 6 s file: gating leaves few blocks; read the number and mark it
  `short file, read with care`; the station's spec says how it
  measures a spot this short.
- Never normalise with a limiter instead of gain: a 6 dB limiter
  squashes the film.

## The voice against the complaint

- Name the voice's source: library voice id, designed, or cast. Its
  model, settings and seed are in the record.
- A resemblance claim cannot be ruled out by the agent; a person
  who knows the presenter's voice, or an automated speaker
  comparison the client's user holds, can inform. If neither can
  rule it out, swap the voice: choose another from the shortlist and
  re-fit the three lengths.
- A complaint is not an admission. Keep the complaint, the reply and
  the swap in the record; never hide the post.

## Decisions for the client's authorised user

- Stop or keep each placement (the table from step 1).
- The licence question to the rights holder, and the commercial
  licence to buy or not.
- The new track, the swap of the voice, the cost.
- What to say to the station and to the viewer.
- "Nobody checks" is declined: stations measure, and a complaint
  puts the file under a meter.

## Decision points

- Station spec arrives and differs from the one assumed: the written
  spec wins; redo step 4.
- No licensed track can be cleared in time: ship the new generated
  track only if the plan's music terms allow the use; else a
  voice-only mix.
- The slot is lost: say so and give the next slot.

## Choosing

- Contain before diagnosing: stop every placement with a doubt about
  rights or a loud breach, keep the rest. Waiting to measure fits no
  incident: spend runs while the numbers are read.
- Music licence breach: replace, never edit; a re-cut track is still
  the old track. Loudness breach: a remix to the station's written
  spec fits; a gain drop of the whole file does not if the voice then
  loses its gap.
- Which replacement route: a cleared library track when the slot is
  within two days; a generated track only if the plan's media rights
  allow the placement; a voice-and-effects master when neither can
  be cleared in time.
- Telling the client: facts, times and what is not known, in one
  message. A promise of a time that depends on a station fits no
  message.

## Failure modes

- Fixing loudness and leaving the music.
- A new master with the same file name.
- Saying "within spec" for a spec nobody asked for.
- Making the call for the client.

**Effort:** the first hour 60 minutes; the new master 4 to 6 hours.
Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
