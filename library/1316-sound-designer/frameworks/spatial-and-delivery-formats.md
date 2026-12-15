# Spatial and delivery formats

Verified: 2026-12-10

Read when a client asks for Dolby Atmos, Apple Spatial Audio or
"surround", or when one mix must go to several kinds of speaker. Read
the two sources' own pages again before a real delivery. [S20][S21]

## When spatial is worth it, and when not

- Almost all agency film ships as stereo: social, streaming ads,
  web. A spatial mix is a cost with no listener in those places.
  Default answer: stereo, checked in mono. [judgment]
- Consider spatial only for: a music release or an album-style
  piece on a service that plays it (Apple Music Dolby Atmos); a
  cinema or a venue screen with a stated immersive system; a
  brand-owned experience (an exhibition, a showroom) with a
  known speaker array. In each case the venue or service states
  the format in writing.
- If the client wants it "because it sounds premium", say what
  it costs (multitracks, a studio with a rendering tool, a
  second mix, a binaural check) and offer a stereo mix made
  with care instead.

## What the two services ask

- Dolby Atmos Music master: an ADM BWF file, 24-bit PCM at 48 kHz,
  up to 128 channels (10 beds and 118 objects); a 96 kHz copy may
  be kept for archive. [S20]
- Loudness target for a track: about -18 LKFS integrated, true peak
  not above -1 dBTP, each with a tolerance; for an album, measure
  each track and set the loudest at the target. [S20]
- Each bed and object has a binaural render mode: Off, Near, Mid or
  Far. [S20]
- Apple Music: a track in Dolby Atmos must be built from multitracks
  or stems made from multitracks. Upmixing a stereo release, taking
  stems out of a stereo mix, or placing a stereo mix in the field
  with reverb are not allowed. The Atmos file must conform and sync
  to the stereo reference, and carry its own secondary ISRC, and is
  delivered through Transporter. [S21]
- Service specifications differ; the delivery page of the service
  named in the brief decides. [S20]

## What this means for a film's sound

1. Keep stems from the start: voice, music, effects, bed, each at
   -6 dBFS peak or lower (see
   [stems and hand-off](../playbooks/stems-and-hand-off.md)). A
   spatial mix cannot be made well from a stereo bounce, and a
   service may refuse it. [S21]
2. Mix stereo first and sign it. The stereo is the reference every
   other format must match in timing and balance. [S21]
3. Speech stays in the centre or near it in every format; spatial
   moves music and effects, never the key line. [judgment]
4. Always check the stereo and mono fold of any spatial mix and a
   binaural render; most people hear it on earphones.
5. A generated sound that is stereo-only has no objects. Tell the
   client that an "immersive" claim is not honest for it.

File and metadata facts for IAMF, BW64 and ADM are in
[immersive files](immersive-iamf-and-adm.md).

## Choosing

- Social, web, streaming ads, UAE radio: stereo checked in mono. A
  spatial mix fits none of these and costs a second mix.
- A music release for a service that plays Atmos: spatial from
  multitracks; a stereo file "made Atmos" does not fit.
- A cinema booking: the 5.1 print master, or Atmos only if the
  booking says so. A venue showroom with a known array: a mix to
  that array, tested in the room.
- A client who wants it "because it sounds premium": offer a careful
  stereo mix and state the price of the second mix.

## Delivery formats by destination (summary)

- Social and streaming ads: stereo, loudness from the platform's own
  page; see [platform-specs](../../platform-specs/SKILL.md).
- Spotify audio ads: stereo, -16 LUFS plus or minus 1.5, -2 dBTP.
  [S17][S18]
- Broadcast: a loudness standard set by the broadcaster; take it in
  writing; see [video-editing](../../video-editing/SKILL.md).
- Spatial music: ADM BWF as above. [S20]
- Cinema and venue: the venue's technical sheet; none is held here.
  [unverified]

## Refresh cadence on a venue screen

An LED wall or venue screen redraws at its own refresh rate. The
refresh cadence is how many redraws each film frame gets: refresh
rate / frame rate. A whole number (60 Hz at 30 fps: 2) is even; a
fraction (60 Hz at 25 fps: 2.4) gives an uneven pattern (2, 2, 3, 2,
3) and judder on pans. Ask the venue the refresh rate, the accepted
frame rates and whether it resamples; run
`scripts/refresh-cadence.mjs <refresh> <fps>`; prefer a delivery rate
that divides the refresh rate. A venue master is made for that venue,
never converted from another master; the beat grid and cue frames are
re-derived. A speed change moves the pitch: ratio, cents and tempo
are stated. Steps and an example:
[broadcaster spec intake](../playbooks/broadcaster-spec-intake.md).

## Decision points

- The brief says Atmos and gives no service: ask which service and
  which devices; if none, deliver stereo and say why.
- A stereo track the client holds is to be "made Atmos": decline for
  Apple Music; offer a new mix from multitracks. [S21]
- A spatial mix and a stereo mix disagree by more than 1 LU on
  speech: fix the spatial mix, not the stereo.
- The service lists a different loudness: the service's page wins;
  record the date read.

## Worked mini-example (fictional)

Rimal Roastery's film has a music-led end tag that the client wants
on a venue screen. The venue sheet says stereo. Decision: stereo
master at the venue's loudness, mono fold checked, no spatial work;
saving to the client: a day of studio time. A spatial mix is offered
only if a later album-style release is planned.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
