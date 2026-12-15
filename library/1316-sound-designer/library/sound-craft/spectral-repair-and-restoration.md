# Spectral repair and restoration hand-over

Verified: 2026-12-13

Read when a voice has a whistle, a hum with harmonics, clicks, a
steady hiss, a reverberant room or a one-off noise (a door, a phone)
that [repair dialogue][repair-dialogue] cannot clear with a notch
or a broadband reducer. This file is the method; the order of repair
(de-clip, hum, broadband, mouth noise) and the 12 dB cap stay in that
playbook. The agent has no spectral editor: it runs the open tools
below on a copy, or writes a hand-over for a person with a restoration
suite.

**Trigger:** the transcript check still misses a word after the
standing order of repair.
**Inputs:** the original file (untouched), the script, the measured
fault.
**Output:** a repaired copy with before and after figures, or a
hand-over sheet.

## What a top practitioner holds

- Read a spectrogram first. Hum is horizontal lines at 50, 100, 150 Hz;
  a whistle is one narrow line; a click is a vertical line; hiss is a
  haze across the highs; a door knock is a vertical smear in the
  lows. The fix follows the shape.
- Every removal costs speech. A good repair loses less than 0.5 dB of
  speech-band energy and no word. [judgment]
- Repair at the source order: clips, then tonal, then clicks, then
  broadband, then room. Room (de-reverb) is last and the least
  trustworthy.
- A re-record or ADR ([ADR session](adr-session.md)) beats a repair
  that makes the voice watery.

## Methods run here

All on invented 6 to 16 s speech-like signals made with scipy, FFmpeg
6.1.1, librosa 0.11 and pyloudnorm.

1. Mains hum (a 50 Hz tone with 100 and 150 Hz harmonics, 46, 52 and
   57 dB under full scale in the spectrum, plus 12 added clicks).
   Order: `adeclick` first, then three `equalizer` notches at 50, 100
   and 150 Hz (Q-type width 30, gain -30 dB).
   - `adeclick=window=55:overlap=75:arorder=8:threshold=2:burst=2`
     took the peak from 0.87 to 0.32, the level of the speech, so every
     click was gone [S6905].
   - The notches took the three lines to -76, -82 and -87 dB, a drop of
     30 dB each, and speech-band (300 to 3,400 Hz) energy changed by
     -0.02 dB.
   - Start: 50 Hz and harmonics at -9 to -12 dB for real hum
     ([repair dialogue](../../playbooks/repair-dialogue.md)). Run here at -30 dB
     because the tones were clean; a real hum drifts and needs a
     narrower cut and a check. [judgment]
2. Broadband noise: `afftdn` (frequency-domain denoise). With a white
   noise model (`nt=w`) and the floor estimate `nf=-40` on a file whose
   pauses measured -41.3 dB:
   - `nr=6` cut the pause floor 5.6 dB, `nr=12` 10.4 dB, `nr=24` 15.5
     dB; speech loudness changed -0.18, -0.22 and -0.23 LU.
   - With `nf=-30` (a floor set too high) speech loudness fell about
     1 LU, the voice thinning; with `nf=-45` the filter did nearly nothing.
   - The setting is not the result: `nr=12` removed 10.4 dB. Measure the
     pause floor before and after every time.
   - Trap: the track-noise mode on this synthetic signal removed only
     about 1 dB whatever `nr` was; do not trust a mode you have not
     measured on the file.
3. Tonal or one-off noise by a time-frequency mask (this is how a
   spectral editor works under its brush): short-time Fourier
   transform with librosa (`stft`, 2,048 window, 512 hop), multiply a
   box of bins by a gain, inverse transform (`istft`). A 2,400 Hz
   whistle, 1.2 s long, was masked by 24 dB in a
   120 Hz-wide box and read 19.3 dB lower afterwards, with total
   energy changing -0.17 dB. Feather the box edges by a few bins and
   frames to avoid a hole you can hear.
4. De-reverb: no open tool in this pack does it reliably. FFmpeg and
   Python give a gate and a downward expander for a tail, which
   shortens a room by cutting it, not by removing it. Route a reverberant
   line to the hand-over below or to a re-record.
5. Measure speech cost: `pyloudnorm` loudness before and after for the
   speech windows only, and the transcript check on the result.

## Restoration hand-over (a person with a restoration suite)

The client's own user runs RX-class tools; the agent writes the sheet.
Name the modules in the maker's words [S29] (de-click, de-clip,
de-hum, spectral repair, dialogue de-noise, de-reverb) and give for
each: the timecode, the fault shape in the spectrogram, the target
(floor in dB, no band loss over 0.5 dB), the order, and the check. The
tool and its price are the owner's choice; nothing is bought here.

## Choosing

- A notch fits hum on a steady mains tone; a spectral mask fits a
  whistle, a chirp or a single knock; a denoiser fits steady hiss and
  fans; none fits a reverberant room, which needs a re-record.
- An open script fits one-off fixes the agent can verify itself;
  a restoration suite fits a feature film with hundreds of faults or
  a reverberant location line that cannot be re-recorded.
- Clean at the source: a quiet booth beats any repair; ask for a
  re-take when the cost to the speech passes 1 dB.

## Worked example, invented

Wahat Fitness Studio (fictional), a 45 s film with a founder line at
0:18 recorded near an air-conditioning unit.

- Spectrogram: lines at 50, 100 and 150 Hz and a whistle at 2.4 kHz
  in 0:18 to 0:19. Clicks at three word starts.
- Order: de-click, notch (-12 dB, real hum), mask the whistle (-24 dB
  box), `afftdn` `nr=12` with `nf` set to the measured pause floor.
- Result: pause floor -41 to -52 dBFS; speech change -0.3 LU; the
  transcript recovered every word. Speech cost under 0.5 dB, so
  accepted.

## Hand-in check and gate

Hand in: spectrogram note (shape and time), each operation with its
setting, pause floor before and after, speech-band change, transcript
result, the untouched original path. Gate: no word lost, speech cost
under 0.5 dB or the reason, original kept, and a listen on a phone
speaker.

Sources: [S29][S6905]. Guidance for sound craft only.

[repair-dialogue]: ../../playbooks/repair-dialogue.md
