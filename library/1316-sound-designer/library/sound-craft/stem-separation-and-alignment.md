# Stem separation, forced alignment and open speech recognition

Verified: 2026-12-14

Read when a finished track must lose its voice or drums, a client has
only a stereo master and wants stems, a voice line must be timed to
the word, or a transcript is needed from audio. Rights come first: a
track you may not use cannot be used because it was separated
([music sources][music-sources],
[sound rights and consent][sound-rights-and-consent]).
The agent runs the open tools on the build host and reports what they
measured.

## What a top practitioner holds

- Separation is estimation. The model guesses four stems (drums, bass,
  vocals, other) from a mix; it never recovers the original stems. A
  separated vocal is for a mashup, a karaoke bed, a remix or a quick
  clean-up, not for a hero mix. [judgment]
- Check the sum. Stems should add up to the mix; if they do not, find
  out why before the stems are used.
- Alignment gives a time for every word or sound. A segment from
  silence detection is cheap and good enough for cuts; a forced aligner
  gives word and phone times for lip-sync and subtitles.
- A transcript is a draft. Speech recognition on Gulf Arabic is
  unproven here; the check is a word error rate against a signed
  script.

## Method 1: separate a track (Demucs)

Demucs is an open music source-separation model; the v4 version is a
hybrid spectrogram and waveform transformer that splits drums, bass,
vocals and the rest [S6923]. It installs with `python3 -m pip install -U
demucs` and its code is under the MIT licence [S6923]. Its author left
the company that published it and says the repository is not
maintained, pointing to a fork [S6923]. [judgment] Treat it as
frozen software: pin the version.

Run here (CPU only; torch and the `htdemucs` weights installed and
downloaded through the build host's proxy; 10 s invented stereo file of
sine pads, noise hats, a square bass and a vibrato sine "voice";
`python3 -m demucs -n htdemucs --device cpu`):

- It ran and wrote four stems, the 10 s file took about 4 s.
- The "vocals" stem came back near silent (-69.7 LUFS) and the sine
  voice sat in "other" (-16.3 LUFS); the correlation of the vocals
  stem with the true voice was 0.01. A synthetic tone is not a voice to
  the model: do not judge quality on synthetic input.
- The four stems did not add back to the input: the residual was +2.8
  dB re the mix, so something (gain, clipping control, rounding)
  changed the level. Always measure the sum and re-gain.

Start: `htdemucs`, a 16-bit or 24-bit WAV, two channels. Depart: a
mono voice recording needs a denoiser, not a separator. Trap: sending
a separated vocal from a commercial song to a client as "ours".

## Method 2: time the words

1. Silence map (always available): `ffmpeg -i in.wav -af
   silencedetect=noise=-45dB:d=0.3 -f null -` prints `silence_start`
   and `silence_end` [S6905]. Run here on four invented lines
   (starts 0.5, 3.2, 6.4 and 9.3 s): the `silence_end` times (speech
   starts) were 0.5006, 3.2005, 6.4012 and 9.3008 s, within 1.2 ms.
   Line ends read early when a tail drops under the threshold (one
   line ended at 8.612 s against 8.8 s). Set the threshold from the
   noise floor and treat ends as approximate. [judgment]
2. Forced alignment: WhisperX aligns Whisper's text to the audio for
   word-level times [S6925]; the Montreal Forced Aligner is a
   command-line aligner of speech to a transcript, built on Kaldi
   [S6930]. Neither was run here (not installed; alignment models for
   Arabic were not checked). [unverified]
3. Use: lip-sync fit to picture (3 frames grade A), subtitle times, a
   cue for a duck window.

## Method 3: open speech recognition (Whisper)

- Whisper's code and model weights are under the MIT licence; the models
  run from a tiny size to `large` (1,550 M parameters, about 10 GB of
  video memory) and `turbo` (809 M, about 6 GB, about eight times the
  speed of large) [S6924].
- Not run here (no GPU, and a long download). The README page read here
  did not mention Arabic; test on a Gulf sample before trusting it
  ([native-listener test][native-listener-test]). [unverified]
- Check: word error rate = (substitutions + deletions + insertions) /
  words in the signed script. Under 10% on a clean voice is a start;
  worse than 20% means the file or the model is wrong. [judgment]

## Choosing

- Demucs fits a quick clean-up, a remix with rights, or a karaoke bed;
  it does not fit a hero mix or a track you may not use.
- Silence detection fits cuts and rough timing; a forced aligner fits
  lip-sync and word-level subtitles; a person fits the final timing of
  a hero line.
- Whisper fits a draft transcript for a Latin-script language and a
  first pass in Arabic to be signed; a human transcript fits any
  published caption.

## Worked example, invented

Wahat Fitness Studio (fictional) has a stereo master of a licensed
track and wants a voice-over to sit on it with the drums kept.

- Rights check first: the licence covers the film; separation is an
  edit of the master, so the licence must allow adaptation. It does
  not say so: ask the licensor, in writing.
- If cleared: Demucs `htdemucs`, measure the sum, lower the "other" and
  vocal stems 6 dB under the voice, keep drums and bass.
- The sum residual is read and the gain corrected before the duck.

## Hand-in and gate

Hand in: the rights line, the model and version, the command, the sum
residual, the stem levels, and for timing the threshold and the
resulting times. Gate: the rights allow the edit; stems summed and
measured; no vocal stem sent as a final mix; a transcript signed by a
reader before publication.

Sources: [S6905][S6923][S6924][S6925][S6930].

[music-sources]: music-sources.md
[sound-rights-and-consent]: ../../frameworks/sound-rights-and-consent.md

[native-listener-test]: ../../playbooks/native-listener-test.md
