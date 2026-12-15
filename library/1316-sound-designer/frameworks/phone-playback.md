# Phone playback

Read when the film will mostly be heard on a phone, which is the case
for every feed film. What an agent can measure is stated; what only a
person can hear is stated too.

## What a phone does to a mix [judgment]

- The speaker is tiny and tuned to speech: very little output below
  200 to 300 Hz, a bump in the upper mids, some harshness at 2 to 4
  kHz at volume. Sources differ on the exact figure; test, do not
  assume.
- Playback is mono or near mono; a wide mix can lose parts when summed.
- The listener is in a lift, a car, a café, or with the volume at a
  third. A voice 12 dB over the music that sounds fine in a studio is
  not enough in a noisy room; check at a low level.
- Earphones in a quiet room reveal what the speaker hid: a click, a
  breath, a seam. Check both.

## Checks an agent can make

1. Mono fold: `M = (L + R) / 2` played on both channels; measure the
   loudness of M and of the stereo mix. A drop over 3 LU means phase
   trouble. Done when the difference is written in the `sound-pass`.
2. Band check: the energy of each stem under 200 Hz and above 5 kHz.
   An effect that carries its meaning under 200 Hz fails.
3. Low-level check: lower the whole mix 20 dB; is the voice still
   above the bed? Measure the voice-to-music gap and keep it above
   12 dB.
4. Intelligibility by transcript: speech-to-text on the mix (the
   Scribe models) and compare it with the script. A word lost is a
   word a listener loses. [judgment]

## Checks the machine cannot make

- How it sounds on a real phone speaker, in earphones and in a car:
  read back by `packages/audio-check`; the rest stays `not checked`.
- Whether a low effect or a sub swell reads. Say "not checked".
- Whether the voice sounds right, not just clear.

## Fixing for the phone

- Add a mid layer (300 to 800 Hz) to every low hit; a sub swell carries
  the mood on a large system and nothing on a phone.
- Lift the music 2 to 3 dB at 150 to 250 Hz so its bass notes are
  heard by their harmonics, after you carve the voice slot.
- Keep the voice at the centre.
- Trim music low end under 80 Hz if it only eats headroom.

## Choosing

- A phone-first film (feed, Reels, Stories): mix on a phone speaker
  first, then earphones; fold to mono, keep the voice clear at low
  level.
- A film for a lobby TV or a venue: check the venue's speakers; a
  phone mix may be thin there. Phone-first does not fit a cinema.
- Bass-heavy effects or music: add mid harmonics so the phone can
  reproduce them; a bass-only effect fails on a phone speaker.
- A check the machine cannot make (how it sounds in a pocket, in a
  car): write `not checked` and offer the client a phone test.

## Failure modes

- A film that is only right in headphones.
- A bass-led mood piece that becomes thin hiss on a speaker.
- A mono fold that cancels the music: invert one channel's polarity at
  the source.
