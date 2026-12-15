# File metadata: BWF bext, time reference, loudness fields, iXML

Verified: 2026-12-14

Read when a sound file goes to a broadcaster, a dubbing stage, a
post house or an archive, or when "the timecode shifted", "the
loudness tag is missing" or "the take names vanished" is the complaint.
Naming and stems are in [stems and hand-off][stems-and-hand-off];
the broadcaster's spec is in
[broadcaster spec intake](../../playbooks/broadcaster-spec-intake.md).
This file is what the headers hold and how an edit can silently drop
them. Social files need none of it.

## What a top practitioner holds

- A Broadcast Wave file is a normal WAV with an extra header chunk
  called `bext`; any WAV player plays it. Its job is to carry the file's
  identity and where it sits in time [S6904].
- Version 2 of the `bext` chunk adds five loudness fields: integrated
  loudness, loudness range, maximum true peak, maximum momentary and
  maximum short-term loudness, each stored as the value multiplied by 100
  [S6904]. Version 0 and 1 software ignores them [S6904]. The spec types
  them as WORD; a negative LUFS value is stored as a signed 16-bit
  number in practice, so confirm with the receiving tool. [unverified]
- The time reference is the first sample's count since midnight, in two
  32-bit words [S6904]. At 48 kHz, 01:00:00:00 is 3,600 s x 48,000 =
  172,800,000 samples (arithmetic, run here). A file with no time
  reference cannot be re-laid to a timeline by a machine.
- Production sound often carries an `iXML` chunk with scene, take, tape
  and notes; the format's own site did not load here, so its fields are
  not stated. [unverified] A newer `axml` chunk is specified in a
  supplement to the BWF spec [S6946].
- The fields (bytes): description 256; originator 32; originator
  reference 32; origination date 10 (yyyy:mm:dd); origination time 8
  (hh:mm:ss); time reference 8; version 2; UMID 64; the five loudness
  words 10; 180 reserved; then the coding history, free text
  [S6904]. The loudness words start at byte 412 of the chunk data.

## Runs here (FFmpeg 6.1.1, Python 3.13)

1. Write a `bext`: `ffmpeg -i in.wav -write_bext 1 -metadata
   description="Rimal VO take 4" -metadata originator=MubinFlow -metadata
   origination_date=2026-12-13 -metadata time_reference=172800000 out.wav`
   made a `bext` chunk; `ffprobe -show_entries format_tags` read it back as
   `comment` (the description), `encoded_by` (the originator), `date`
   and `time_reference`. Names differ from the spec: expect the mapping.
2. A hand-built `iXML` chunk was inserted before the `data` chunk (RIFF
   size rewritten). `ffprobe` showed no iXML tags: the chunk is
   not exposed by FFmpeg.
3. Does an edit keep them? Each was run on the file with both chunks:
   - `-c copy` without `-write_bext`: both `bext` and `iXML` gone.
   - `-c copy -write_bext 1`: `bext` kept, `iXML` gone.
   - A re-encode with `loudnorm`: `bext` gone, the text tags kept in a
     `LIST` chunk, and `time_reference` lost.
   So FFmpeg is not a safe way to edit a Broadcast Wave that carries an
   iXML or a time reference: keep the original, and write the header
   after the last edit.
4. Python: the loudness fields were written and read back with `struct`
   (little-endian signed 16-bit, value x 100) in a 602-byte version-2
   payload plus a coding-history line; -16.8, 2.2, -1.6, -9.5 and -13.2
   came back unchanged. The chunk is then inserted into the RIFF
   container; the length fields must be rewritten (an odd chunk is padded
   with one zero byte).

## Method: set the metadata last

1. Finish every edit and measure loudness and true peak.
2. Write `bext` last: description (one line: title, take, language),
   originator ("MubinFlow" or the supplier), date and time, the time
   reference from the timecode and rate, the five loudness fields, a
   coding-history line (rate, bit depth, channels).
3. Verify with a second reader: `ffprobe` and, if the receiver has one,
   a BWF tool; read back loudness and time reference.
4. Record in the hand-in what was written and by which tool.

Start: write time reference only if the receiver asked for it; an
incorrect time reference is worse than none. Depart: a delivery spec that
asks for a loudness tag in another format (an MP4 or ID3 tag) wins.
Trap: a delivery pipeline (an encoder, a re-sample) that strips the chunk
after you wrote it: check the file that is delivered, not the file you
wrote.

## Choosing

- A `bext` with loudness fits a broadcaster, an archive and a dubbing
  stage that asks for it; plain WAV fits a social file or a client who
  will re-edit it; an `iXML` fits production sound that goes to a
  picture editor, and it must come from the recorder or a chunk-aware
  tool.
- FFmpeg fits the measure and the render; a chunk-aware script or a
  dedicated tool fits the header writing; do not mix the two in one pass.

## Worked example, invented

Hatta Honey House's 90 s film, voice-over master for a broadcaster that
asks for loudness in the file.

- Measured: -23.1 LUFS integrated, LRA 5.2, true peak -1.4 dBTP.
- Time reference: start at 10:00:00:00, 25 fps, 48 kHz: 10 x 3,600 x
  48,000 = 1,728,000,000 samples. Over 32 bits (4,294,967,295), so
  the high word is 0, the low word 1,728,000,000.
- Fields written (x 100): -2310, 520, -140. Verified by reading back; the
  delivered file (after the broadcaster's upload tool) was read again.

## Hand-in and gate

Hand in: the field list as written, the tool used, the read-back, the
check on the delivered file. Gate: time reference and loudness fields
agree with the measured file; read by two readers; header written after
the last edit; no pipeline step between writing and delivery that
rewrites the file.

Sources: [S6904][S6946].

[stems-and-hand-off]: ../../playbooks/stems-and-hand-off.md
