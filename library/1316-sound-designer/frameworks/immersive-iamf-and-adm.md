# Immersive files: IAMF, BW64 and ADM

Read when a client or platform asks for an immersive master, or a file
arrives with ADM metadata. Read [spatial and delivery
formats](spatial-and-delivery-formats.md) first for whether spatial is
worth it. Sources read 2026-12-14: ITU-R BS.2088-2 (11/2025) and
BS.2076-3 (02/2025) in full. [S38700] [S38701]

## Exact values

| Item | Value | Source |
|---|---|---|
| `info_type` | 8-bit mask, bit 0 is the LSB | S35010 |
| bit 0 / 1 / 2 | true peak / anchored loudness / live | S35010 |
| bit 3 / 4 | momentary loudness / loudness range | S35010 |
| bits 5 to 7 | reserved | S35010 |
| signed values | Q7.8 fixed point, 16 bit | S35010 |
| `loudness_range` | 6-bit unsigned integer, LU (0 to 63) | S35010 |
| anchor_element | 0 unknown, 1 dialogue, 2 album | S35010 |
| BW64 chunks | `ds64` `JUNK` `axml` `bxml` `sxml` `chna` | S38700 |
| `axml` | XML 1.0 or later, UTF-8 text | S38700 |
| `bxml` / `sxml` | compressed XML / serialised XML, UTF-8 | S38700 |
| `chna` size | `ckSize` = 4 + 40 x N, N at least numUIDs | S38700 |
| common IDs | last four hex digits 0x0FFF or less | S38700 |
| custom IDs | 0x1000 and above, defined in the XML | S38700 |
| ADM `version` absent | read as ITU-R BS.2076-0 | S38701 |
| ADM `version` now | `ITU-R_BS.2076-3` | S38701 |

Q7.8 means the stored integer divided by 256: -23.0 LUFS is stored as
-5888. Test: a file reports `integrated_loudness` -5632; -5632 / 256 =
-22.0 LUFS. A `loudness_range` of 9 reads as 9 LU, never 9/256.
`info_type` 0b00010101 (21) carries true peak, live flag and range;
without bit 0 no `true_peak` field is stored. [S35010]

## IAMF (Immersive Audio Model and Formats), v2.0.0

- An IA Sequence is Descriptors (sequence header, codec configs, audio
  elements, mix presentations) followed by the timed data. [S35010]
- Header fields: `ia_code` is the four characters `iamf`;
  `primary_profile` and `additional_profile` are one byte each. When
  only one profile applies, both hold the same value. [S35010]
- Profile values: 0 Simple, 1 Base, 2 Base-Enhanced, 3 Base-Advanced,
  4 Advanced-1, 5 Advanced-2; 6 to 255 reserved. [S35010]

| Profile | Channels (sum, before mixing) | Elements |
|---|---|---|
| 0 Simple | 16 | one audio element |
| 1 Base | 18 | two: one scene-based at most, one layered at most |
| 2 Base-Enhanced | 28 | 28 |
| 3 Base-Advanced | 18 | 18, object-based first mix |
| 4 Advanced-1 | 18 | 18, channel, scene and object together |
| 5 Advanced-2 | 28 | 28 |

  Profile 3 to 5 sub-mixes: one or two. [S35010]
- Example mixes in the spec: 3rd-order Ambisonics (16) plus stereo
  (2) fits Base; 1st-order Ambisonics (4), stereo, LFE and 11 objects
  makes 18, the Advanced-1 limit; 3rd-order Ambisonics plus 7.1.4
  (12) makes 28, the Advanced-2 limit. [S35010]
- OBU types: 0 codec config, 1 audio element, 2 mix presentation, 3
  parameter block, 4 temporal delimiter, 5 audio frame, 6 to 23 audio
  frame with substream id 0 to 17, 24 metadata, 31 sequence header.
  [S35010]
- Codecs string: `iamf.PPP.AAA.codec`, the two profiles as three
  digits each, then Opus, `mp4a.40.2`, `fLaC` or `ipcm`; for example
  `iamf.003.003.Opus`. Brand `iamf` in the file type box. [S35010]
- Every mix presentation sub-mix must carry loudness for stereo
  (layout 0+2+0), measured per BS.1770; fields: integrated loudness
  and digital peak, optional true peak. Mono and zero-order
  Ambisonics should not be given a layout above stereo. [S35010]
- Which services accept IAMF is not confirmed: take it from the
  service's own sheet. [unverified]

## BW64 and ADM

- BW64 (ITU-R BS.2088, editions 2015, 2019, 2025; BS.2088-2 is in
  force) is the successor of RF64 (EBU Tech 3306 v2, 2018, which
  defers to BS.2088 and drops RF64's 18-position channel mask), so
  files over 4 GB are covered. New chunks: `ds64` (64-bit sizes; a
  `JUNK` chunk at least 28 bytes may be rewritten as `ds64` when a
  recording passes 4 GB, and 'RIFF' becomes 'BW64'), `axml` (ADM
  XML), `bxml` (compressed XML), `sxml` (serial ADM XML) and `chna`
  (channel allocation). XML is UTF-8. An `axml`, `bxml` or `sxml`
  may follow the `data` chunk. Legacy `bext` and `ubxt` content
  should be carried as XML. [S38700] [S38703]
- ADM `audioFormatExtended` `version` absent means the metadata is
  read as BS.2076-0; write `ITU-R_BS.2076-3` today. [S38701]
- ADM `profile` has three required attributes: `profileName`,
  `profileVersion` (for example 1.0.0) and `profileLevel` (for
  example 1). Several profiles bind to the most constrained parts of
  each. [S38701]
- Objects `cartesian` is 0 (spherical azimuth, elevation, distance)
  by default; 1 means X, Y, Z. DirectSpeakers state it explicitly.
  Do not read X, Y, Z as angles. [S38701] Verbatim, BS.2076-3 Table
  A1-19: "Shall be set to 0 to indicate that spherical coordinates are
  used. Shall be set to 1 to indicate that Cartesian coordinates are
  used." (1/0 flag, default 0). Current revision: BS.2076-3 (02/2025),
  "In force" [S40206].
- `chna` layout: chunk id `chna`, size, `numTracks`, `numUIDs`, then
  one 40-byte record per ID: track index (starts at 1), audioTrackUID
  (`ATU_` plus 8 hex), audioTrackFormatID (`AT_` plus 8 hex, `_` and
  2 hex), audioPackFormatID (`AP_` plus 8 hex), one pad byte. Size is
  4 plus 40 x N. A track may hold several UIDs for different times.
  An unused record has index 0 and null strings. [S35008]
- IDs ending 0x0FFF or lower are common definitions (ITU-R BS.2094),
  not in the `axml`. [S35008]
- `loudnessMetadata` carries integrated loudness, range, true peak,
  maximum momentary and short-term; its renderer element names the
  renderer by `uri`, `urn:itu:bs:2127:0:itu_adm_renderer`. [S35008]
- Surround weight in a measurement: positions at 60 to 120 degrees
  azimuth below 30 degrees elevation count +1.5 dB; all others,
  including the overhead layer, count 0 dB. See
  [broadcast loudness](broadcast-loudness-documents.md). [S35009]

## Choosing

- A client asks for "Atmos" with a stereo bounce only: say it cannot be
  made honestly; ask for stems.
- An ADM file with an `axml` and no `chna`: the tracks are not linked;
  ask the sender, never guess the order.
- IAMF for an open or non-Dolby route: pick the lowest profile that
  holds the channel count: 18 or fewer Base, up to 28 Base-Enhanced.

## Failure modes

- Counting channels after mixing; the limit counts before.
- Reading `primary_profile` 3 as "supports everything".
- Mixing in the +1.5 dB side zone and reading the loudness as a bug.
