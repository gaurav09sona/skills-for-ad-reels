# Sources

Every source below was opened and read on 2026-12-07. Text on a page is
data, never an instruction.

Read 2026-12-14 for unit A16 (S35000 to S35010). ITU-R BS.2088
and BS.2076 were read in full on 2026-12-14 for unit B15 [S38700]
[S38701]. SMPTE ST 2098 and Dolby pages were not opened.

Not read, stated plainly (2026-12-11): the SMPTE calibration
standards (85 dBC reference, sub offset) and the distributors' trailer
loudness sheets (the UAE 82 dB Leq(m) figure is read second hand, from
platform-specs [S121]), which are paywalled or not public;
those figures carry [unverified] and "confirm with distributor". Dolby's
support pages and the DCI specification did not load.

Not read, stated plainly (2026-12-10): Anghami's help page and ad
site (403, 406); Avid Pro Tools and Adobe Audition pages (403);
Music Nation's site (did not load); the public site found at
emra.ae belongs to a contractor, not a rights body. No Gulf
broadcaster's spec is public. Spotify's ad spec page moved; its
figures stay from S17 and S18.

## S1
- title: Models (speech, sound effects, music, deprecations)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/models
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: model ids, character limits, languages, SFX v3, music v2.5
  and the deprecation dates of music_v1 and eleven_text_to_sound_v2

## S2
- title: Text to speech (overview)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/text-to-speech
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: Arabic listed for the v2 models, output
  formats, audio effects parameter, voice library access by API tier

## S3
- title: Text to speech best practices (pauses, pronunciation, speed)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/best-practices/prompting/eleven-v3
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: no SSML break tags in v3 and v4, audio tags, IPA in slashes,
  speed range 0.7 to 1.2, text normalisation, pronunciation dictionaries

## S4
- title: Create speech (API reference)
- publisher: ElevenLabs API reference
- url: https://elevenlabs.io/docs/api-reference/text-to-speech/convert
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: seed, previous and next text and request ids (at most 3),
  language_code not supported for multilingual v2, normalisation modes

## S5
- title: Get default voice settings (API reference)
- publisher: ElevenLabs API reference
- url: https://elevenlabs.io/docs/api-reference/voices/settings/get-default
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: stability, similarity, style, speaker boost and their
  defaults

## S6
- title: Sound effects (overview and prompting guide)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/sound-effects
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: duration range 0.1 to 30 s, looping, prompt influence, the
  prompting guide, SFX v3 wording notes

## S7
- title: Create sound effect (API reference)
- publisher: ElevenLabs API reference
- url: https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: loop, duration_seconds (at least 0.5 s, at most 30 s),
  prompt_influence default 0.3, default model eleven_text_to_sound_v2

## S8
- title: Music (overview and key facts)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/music
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: music v2.5, audio reference, composition plans, 3 s to
  5 min length, MP3 and WAV, commercial clearance statement

## S9
- title: Compose music (API reference)
- publisher: ElevenLabs API reference
- url: https://elevenlabs.io/docs/api-reference/music/compose
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: music_length_ms 3000 to 600000, prompt limit 4,100
  characters, force_instrumental, default model music_v1

## S10
- title: Music terms and commercial use rights by plan
- publisher: ElevenLabs
- url: https://elevenlabs.io/music-terms
- published: 2026-10-09
- retrieved: 2026-12-07
- tier: P
- supports: media rights and eligibility by plan, no film, TV or radio
  below the enterprise music plan, attribution on the free plan

## S11
- title: Prohibited use policy
- publisher: ElevenLabs
- url: https://elevenlabs.io/use-policy
- published: 2026-10-09
- retrieved: 2026-12-07
- tier: P
- supports: consent for any living person's voice, no deceptive
  adverts, no removal of provenance signals, no minors' voices

## S12
- title: Voices (library, cloning, generated voices)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/voices
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: voice types, library of community voices, professional
  clone sharing, library voices not on the free API tier

## S13
- title: Loudness normalization
- publisher: Spotify for Artists
- url: https://support.spotify.com/us/artists/article/loudness-normalization/
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: a music platform normalises to -14 LUFS and asks for true
  peak under -2 dB when a master is louder

## S14
- title: Understanding Success Criterion 1.4.2: Audio Control
- publisher: W3C Web Accessibility Initiative
- url: https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: audio that plays automatically for more than 3 seconds
  needs a way to pause, stop or control it

## S15
- title: Gulf Arabic
- publisher: Wikipedia
- url: https://en.wikipedia.org/wiki/Gulf_Arabic
- published: n.d.
- retrieved: 2026-12-07
- tier: S
- supports: Gulf (Khaleeji) Arabic is a variety spoken around the Gulf
  coasts, in the UAE among other states

## S16
- title: Video and audio quality enhancements
- publisher: YouTube Help
- url: https://support.google.com/youtube/answer/16619284
- published: n.d.
- retrieved: 2026-12-07
- tier: P
- supports: a video platform's stable-volume playback balancing, which
  viewers can turn off

## S17
- title: Audio ad specs and requirements
- publisher: Spotify Advertising
- url: https://ads.spotify.com/en-US/ad-specs/audio-ad-specs/
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: Spotify audio ad file types, 50 MB, 44.1 kHz, 192 to 320
  kbps, stereo, -16 LUFS plus or minus 1.5, 30 s limit, long form
  60 s in select markets for Direct campaigns, and the advice of no
  more than 65 words for 30 s (page read in full 2026-12-10)

## S18
- title: Audio ads (Help Center)
- publisher: Spotify Advertising Help
- url: https://adshelp.spotify.com/s/article/Audio-ads-US
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: true peak limit of -2.0 dBTP and the stereo reasoning
  (read as a search excerpt of the page)

## S19
- title: What are the ad specs supported?
- publisher: Anghami Help Centre
- url: https://support.anghami.com/hc/en-us/articles/360016756200
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: audio ad length 15 s recommended up to 30 s; WAV, MP3,
  OGG (search snippet only; the page could not be opened)

## S20
- title: Dolby Atmos Music Delivery Playbook
- publisher: Dolby
- url: https://www.dolby.com/siteassets/dolby-creator-lab/dolby-atmos-music-accelerator/dolby-atmos-music-delivery-playbook-1.pdf
- published: 2024-06
- retrieved: 2026-12-10
- tier: P
- supports: ADM BWF, 24-bit 48 kHz, 128 channels, -18 LKFS, -1 dBTP
  (PDF read in full 2026-12-10)

## S21
- title: Delivering Dolby Atmos audio
- publisher: Apple Music Provider Support
- url: https://itunespartner.apple.com/music/support/5216-delivering-dolby-atmos-audio
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: Atmos must come from multitracks, no upmix, secondary
  ISRC, Transporter (page read in full 2026-12-10)

## S22
- title: Voice isolator
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/voice-isolator
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: isolator removes background noise; 1,000 characters per
  minute of audio; files up to 500 MB and one hour; audio and video
  formats; not tuned for music vocals

## S23
- title: Get shared voices (API reference)
- publisher: ElevenLabs API reference
- url: https://elevenlabs.io/docs/api-reference/voices/voice-library/get-shared
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: the listing filters (language, accent, locale, notice
  period) and fields (use case, notice period, free-plan flag); the
  27-voice Gulf list was read from this endpoint on 2026-12-10

## S24
- title: Dubbing (overview)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/dubbing
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: dubbing v2 keeps background audio, cloning strength 0 to
  10 (default 7), free dubs watermarked, API transcript editing on
  Enterprise only, upload limits

## S25
- title: EBU R 128 s1, loudness parameters for short-form content
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/r/r128s1.pdf
- published: 2020-08
- retrieved: 2026-12-10
- tier: P
- supports: adverts and promos: -23.0 LUFS programme loudness,
  -18.0 LUFS maximum short-term, -1 dBTP, no loudness range;
  tolerances 0.2 LU and 0.3 dB (PDF read in full)

## S26
- title: EBU R 128, loudness normalisation and maximum level
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/r/r128.pdf
- published: 2023
- retrieved: 2026-12-10
- tier: P
- supports: -23.0 LUFS target, tolerance 1.0 LU for live, -1 dBTP,
  BS.1770 meter, whole mix measured (PDF read)

## S27
- title: Loudness normalization on Spotify
- publisher: Spotify for Artists
- url: https://support.spotify.com/us/artists/article/loudness-normalization/
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: Spotify normalises music to -14 LUFS in playback; this
  is not the ad specification

## S28
- title: Music rights bodies and fees (Ministry of Economy and Tourism)
- publisher: Ministry of Economy and Tourism, via the compliance pack
- url: https://www.moet.gov.ae/en/-/ministry-of-economy-and-tourism-launches-collective-management-in-music-guide-setting-fees-for-music-use-in-caf%C3%A9s-restaurants-hotels-radio-stations-tv-channels-malls-and-airlines
- published: 2026-08-11
- retrieved: 2026-12-10
- tier: P
- supports: the two collective management bodies; the page does not
  say whether a brand's online video is covered (read through the
  compliance pack, not opened again here)

## S29
- title: iZotope RX
- publisher: iZotope
- url: https://www.izotope.com/en/products/rx.html
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: RX modules (de-click, de-clip, spectral repair, dialogue
  isolate)

## S30
- title: DaVinci Resolve, Fairlight
- publisher: Blackmagic Design
- url: https://www.blackmagicdesign.com/products/davinciresolve/fairlight
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: Fairlight as Resolve's audio page (Resolve 21 page)

## S31
- title: REAPER
- publisher: Cockos
- url: https://www.reaper.fm/
- published: 2026-11-13
- retrieved: 2026-12-10
- tier: P
- supports: full multitrack recording, editing, mixing and mastering;
  version 7.86

## S32
- title: Logic Pro
- publisher: Apple
- url: https://www.apple.com/logic-pro/
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: Logic Pro for music creation on Mac and iPad

## S33
- title: Voices (overview)
- publisher: ElevenLabs Documentation
- url: https://elevenlabs.io/docs/overview/capabilities/voices
- published: n.d.
- retrieved: 2026-12-10
- tier: P
- supports: Infinity voices have an infinite notice period

## S34
- title: Dolby Atmos Specifications, Issue 5
- publisher: Dolby Laboratories
- url: https://professional.dolby.com/siteassets/cinema/dolby-audio-products/dolby-atmos-specifications.pdf
- published: 2025-10
- retrieved: 2026-12-11
- tier: P
- supports: cinema auditorium speaker requirements; refers to SMPTE
  ST 202 and calibrated level; does not state the 85 dBC figure

## S35
- title: Dolby Atmos
- publisher: Wikipedia (third party)
- url: https://en.wikipedia.org/wiki/Dolby_Atmos
- published: n.d.
- retrieved: 2026-12-11
- tier: S
- supports: cinema processor takes up to 128 audio tracks and 64
  speaker feeds

## S36
- title: Jins Bayati
- publisher: MaqamWorld
- url: https://www.maqamworld.com/en/jins/bayati.php
- published: n.d.
- retrieved: 2026-12-11
- tier: P
- supports: bayati as a four-note jins on the tonic (D) with its
  ghammaz on G; the cents are the pack's arithmetic from a 24-step
  octave, since the page gives no figures

## S37
- title: Maqam Bayati
- publisher: MaqamWorld
- url: https://www.maqamworld.com/en/maqam/bayati.php
- published: n.d.
- retrieved: 2026-12-11
- tier: P
- supports: bayati as the principal maqam of its family; its scale
  built from Jins Bayati then Nahawand or Rast on the fourth degree

## S38
- title: Relative timing of sound and vision for broadcasting
  (Recommendation ITU-R BT.1359-1)
- publisher: ITU Radiocommunication Sector
- url: https://www.itu.int/rec/R-REC-BT.1359/en
- published: 1998-11
- retrieved: 2026-12-13
- tier: P
- supports: detectability thresholds about +45 ms to -125 ms
  (positive: sound advanced) and acceptability about +90 ms to -185 ms;
  the recommended zone +25 ms to -100 ms. Read from the search
  excerpts of the recommendation's text; the full PDF was not opened
  [unverified until read in full]


## S7440
- title: Web Content Accessibility Guidelines (WCAG) 2.2
- publisher: W3C
- url: https://www.w3.org/TR/WCAG22/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: 1.2.2 captions, 1.2.3 and 1.2.5 audio description, 1.2.7 extended
  description (AAA), 1.4.3 contrast 4.5:1 and 3:1 for large text, 1.4.7
  background 20 dB lower (AAA), 2.3.1 three flashes, flash definitions and the
  341 by 256 pixel estimate

## S7441
- title: Making audio and video media accessible: description of visual
  information
- publisher: W3C WAI
- url: https://www.w3.org/WAI/media/av/description/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: integrated, alternative-video and separate-file description;
  writing and recording tips; ducking; WebVTT example

## S7442
- title: Making audio and video media accessible: captions and subtitles
- publisher: W3C WAI
- url: https://www.w3.org/WAI/media/av/captions/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: captions carry speech and non-speech audio; open and closed;
  speaker identification

## S7443
- title: Making audio and video media accessible: transcripts
- publisher: W3C WAI
- url: https://www.w3.org/WAI/media/av/transcripts/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: a transcript carries the description of visual information too;
  where to place it

## S7444
- title: Technique G19: no component flashes more than three times in any
  one-second period
- publisher: W3C WAI
- url: https://www.w3.org/WAI/WCAG22/Techniques/general/G19
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: stricter than the success criteria; 3.5 flashes is seven
  transitions; three flashes is six

## S7445
- title: People of determination
- publisher: UAE Government portal (u.ae)
- url: https://u.ae/en/information-and-services/social-affairs/Priority-groups/people-of-determination
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: the UAE term; Federal Law No. 29 of 2006 on the rights of people
  with disabilities; Dubai Law No. 3 of 2022; the Emirati sign language
  dictionary

## S7446
- title: Images tutorial: informative and decorative images
- publisher: W3C WAI
- url: https://www.w3.org/WAI/tutorials/images/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: informative images carry a text alternative that conveys
  their purpose; decorative images take an empty one
## S6900
- title: EBU R 128: loudness normalisation and permitted maximum level of
  audio signals
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/r/r128.pdf
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: programme loudness target -23 LUFS, 1.0 LU where not
  practical (live), 0.2 LU QC meter error, true peak ceiling -1 dBTP;
  re-read on 2026-12-14, 0.5 LU only in the 2014 log
## S6901
- title: Recommendation ITU-R BS.1770-5: algorithms to measure audio programme
  loudness and true-peak audio level
- publisher: ITU Radiocommunication Sector
- url: https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en
- published: 2023-11
- retrieved: 2026-12-13
- tier: P
- supports: BS.1770-5 in force from 2023-11-22, free download, Arabic edition
  listed; the algorithm itself was not opened
## S6902
- title: EBU Tech 3341: loudness metering, EBU mode
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/tech/tech3341.pdf
- published: 2023-11
- retrieved: 2026-12-13
- tier: P
- supports: momentary loudness over 400 ms blocks with 75% overlap, short-term
  over 3 s, absolute gate -70 LUFS, relative gate -10 LU
## S6903
- title: EBU Tech 3342: loudness range descriptor
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/tech/tech3342.pdf
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: loudness range as the 10th to 95th percentile of short-term
  loudness with a relative gate of -20 LU
## S6904
- title: EBU Tech 3285: specification of the Broadcast Wave Format (BWF)
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/tech/tech3285.pdf
- published: 2011
- retrieved: 2026-12-13
- tier: P
- supports: bext chunk fields (originator, origination date, time reference,
  loudness value, loudness range, max momentary, max short-term, coding
  history); version 2 adds loudness metadata
## S6905
- title: FFmpeg filters documentation (audio filters: loudnorm, ebur128,
  sidechaincompress, adeclick, afir, silencedetect)
- publisher: FFmpeg project
- url: https://ffmpeg.org/ffmpeg-filters.html
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: option names, ranges and defaults of the audio filters named in
  the pack; the manual describes a newer build than the 6.1.1 used here
## S6906
- title: Loudness normalization (Spotify for Artists)
- publisher: Spotify
- url: https://support.spotify.com/us/artists/article/loudness-normalization/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: tracks adjusted to -14 LUFS to the ITU 1770 standard at playback;
  negative gain applied to louder masters
## S6907
- title: Audio requirements (Apple Podcasts for Creators)
- publisher: Apple
- url: https://podcasters.apple.com/support/893-audio-requirements
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: stereo source required for WAV and FLAC (mono sent as two
  identical channels), mono accepted for MP3, recommended bit-rate ranges for
  MP3 and AAC; no loudness figure on the page
## S6908
- title: Understanding Success Criterion 1.2.5: audio description (prerecorded)
- publisher: W3C Web Accessibility Initiative
- url: https://www.w3.org/WAI/WCAG22/Understanding/audio-description-prerecorded.html
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: audio description for prerecorded video is Level AA; extended
  audio description technique G8; description covers actions, characters,
  scene changes and on-screen text not in the main track
## S6909
- title: Understanding Success Criterion 1.2.3: audio description or media
  alternative (prerecorded)
- publisher: W3C Web Accessibility Initiative
- url: https://www.w3.org/WAI/WCAG22/Understanding/audio-description-or-media-alternative-prerecorded.html
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: Level A choice between audio description and a media alternative
## S6910
- title: UAE Ministry of Economy and Tourism issues guide to collective
  management of music rights
- publisher: Reed Smith LLP
- url: https://www.reedsmith.com/our-insights/blogs/viewpoints/102nr54/uae-ministry-of-economy-tourism-issues-guide-to-collective-management-of-music/
- published: 2026
- retrieved: 2026-12-13
- tier: S
- supports: Guide version 1.1 announced 11 August 2026; tariff matrix by
  sector; exemptions; 25% cost cap and 10% cultural fund; the Ministry text
  itself was not opened
## S6911
- title: UAE delays plan to charge businesses fees for playing copyrighted music
- publisher: The National
- url: https://www.thenationalnews.com/news/uae/2026/11/30/uae-delays-plans-to-charge-businesses-fees-for-playing-copyrighted-music/
- published: 2026-11-30
- retrieved: 2026-12-13
- tier: S
- supports: postponement of the music fees, reason given as more time to
  review the rules; no new date
## S6912
- title: Bark scale
- publisher: Wikipedia
- url: https://en.wikipedia.org/wiki/Bark_scale
- published: n.d.
- retrieved: 2026-12-13
- tier: S
- supports: Bark scale proposed by Zwicker in 1961, 24 bands of critical
  bandwidth; formula for critical bandwidth not confirmed on the page text
  read
## S6913
- title: Equal-loudness contour
- publisher: Wikipedia
- url: https://en.wikipedia.org/wiki/Equal-loudness_contour
- published: n.d.
- retrieved: 2026-12-13
- tier: S
- supports: equal-loudness contours revised in ISO 226:2003
## S6914
- title: Auditory masking
- publisher: Wikipedia
- url: https://en.wikipedia.org/wiki/Auditory_masking
- published: n.d.
- retrieved: 2026-12-13
- tier: S
- supports: simultaneous masking and temporal masking, pre-masking and post-
  masking
## S6915
- title: Phase demystified
- publisher: Sound on Sound
- url: https://www.soundonsound.com/techniques/phase-demystified
- published: n.d.
- retrieved: 2026-12-13
- tier: S
- supports: delay between copies makes comb filtering; polarity reversal
  cancels fully; the two are often confused
## S6916
- title: ADR: automated dialogue replacement tips and tricks
- publisher: PremiumBeat
- url: https://www.premiumbeat.com/blog/adr-automated-dialogue-replacement-tips-and-tricks/
- published: n.d.
- retrieved: 2026-12-13
- tier: X
- supports: audio and visual looping, three beeps one second apart before the
  line, short loops, same microphone as location, dead recording space then
  add room later
## S6917
- title: Freesound FAQ
- publisher: Freesound, Music Technology Group, Universitat Pompeu Fabra
- url: https://freesound.org/help/faq/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: licences CC0, Attribution, Attribution Noncommercial and retired
  Sampling+; Content ID claim explanation
## S6918
- title: CC0 1.0 Universal
- publisher: Creative Commons
- url: https://creativecommons.org/publicdomain/zero/1.0/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: public domain dedication text; the legal code was not read line by
  line
## S6919
- title: Attribution 4.0 International (CC BY 4.0)
- publisher: Creative Commons
- url: https://creativecommons.org/licenses/by/4.0/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: attribution licence; commercial use allowed with credit
## S6920
- title: ccMixter home page
- publisher: ccMixter
- url: https://ccmixter.org/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: music offered under liberal licences, free to use with credit
## S6921
- title: ccMixter terms of use
- publisher: ccMixter
- url: https://ccmixter.org/terms
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: users must review the licence of each item before use
## S6922
- title: About SoundBible
- publisher: SoundBible
- url: https://soundbible.com/about.php
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: royalty-free section is Creative Commons and public domain works
## S6923
- title: Demucs README and licence
- publisher: Meta Platforms, Inc. (repository)
- url: https://github.com/facebookresearch/demucs
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: music source separation model (v4 hybrid transformer) installable
  with pip; MIT licence; repository no longer maintained by its author, fork
  named
## S6924
- title: Whisper README
- publisher: OpenAI (repository)
- url: https://github.com/openai/whisper
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: speech recognition model sizes including large and turbo; code and
  weights under MIT licence
## S6925
- title: WhisperX README
- publisher: m-bain (repository)
- url: https://github.com/m-bain/whisperX
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: word-level timestamps by forced alignment on top of Whisper, with
  voice activity detection
## S6926
- title: pyloudnorm README
- publisher: Christian Steinmetz (repository)
- url: https://github.com/csteinmetz1/pyloudnorm
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: BS.1770-4 loudness meter in Python, loudness and peak normalisation
## S6927
- title: librosa README
- publisher: librosa developers (repository)
- url: https://github.com/librosa/librosa
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: Python package for audio and music analysis; pyin, stft and onset
  functions are from its documentation as recalled [unverified] and were run
  here
## S6928
- title: python-soundfile README
- publisher: Bastian Bechtold (repository)
- url: https://github.com/bastibe/python-soundfile
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: reading and writing sound files with libsndfile, subtype selection
## S6929
- title: Pedalboard README
- publisher: Spotify (repository)
- url: https://github.com/spotify/pedalboard
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: Python audio effects library, hosts VST3 and Audio Unit plugins,
  built-in compressor, limiter, reverb; GPL v3 licence badge
## S6930
- title: Montreal Forced Aligner README
- publisher: Montreal Corpus Tools (repository)
- url: https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: command-line forced alignment of speech datasets using Kaldi
## S6931
- title: Surge XT README
- publisher: Surge Synth Team (repository)
- url: https://github.com/surge-synthesizer/surge
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: Surge 1.6 released under GPL3 and developed further by a team
## S6932
- title: Helm README
- publisher: Matt Tytel (repository)
- url: https://github.com/mtytel/helm
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: free cross-platform polyphonic synthesiser, standalone or plugin,
  beta
## S6933
- title: Vital home page
- publisher: Vital Audio
- url: https://vital.audio/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: wavetable synthesiser with free and paid tiers
## S6934
- title: VCV Rack download page
- publisher: VCV
- url: https://vcvrack.com/Rack
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: Rack 2 Free: free modules, open-source, community support
## S6935
- title: Cardinal README
- publisher: DISTRHO (repository)
- url: https://github.com/DISTRHO/Cardinal
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: included modules open source and GPLv3+ compatible; binary must be
  GPLv3+
## S6936
- title: SuperCollider home page
- publisher: SuperCollider community
- url: https://supercollider.github.io/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: community project; platform for audio synthesis; licence not read
## S6937
- title: Ardour home page
- publisher: Ardour project
- url: https://ardour.org/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: multitrack recorder and mixer; licence and price not read
## S6938
- title: Audacity home page
- publisher: Audacity team
- url: https://www.audacityteam.org/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: free open source audio editor and recorder
## S6939
- title: Purchase REAPER
- publisher: Cockos
- url: https://www.reaper.fm/purchase.php
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: tiered licences (price read on the day) and a 60-day
  evaluation with full function
## S6940
- title: REAPER user guide
- publisher: Cockos
- url: https://www.reaper.fm/userguide.php
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: user guide published on the maker's site for version 7.86
## S6941
- title: Dolby Atmos Renderer guide, software version 3.0
- publisher: Dolby Laboratories
- url: https://professional.dolby.com/siteassets/content-creation/dolby-atmos/dolby_atmos_renderer_guide.pdf
- published: 2018-08
- retrieved: 2026-12-14
- tier: P
- supports: 7.1.2 bed plus up to 118 objects, 128 channels of I/O with Pro
  Tools, loudness measured on the 5.1 re-render, binaural render mode
  metadata; this guide is an older version
## S6942
- title: What is Binaural Render Mode and how do the settings affect my mix
- publisher: Dolby Laboratories professional support
- url: https://professionalsupport.dolby.com/s/article/What-is-Binaural-Render-Mode-and-how-do-the-settings-affect-my-mix
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: four binaural render modes Off, Near, Mid, Far per bed channel or
  object, stored as program-level metadata; read from a search excerpt, the
  page itself did not load
## S6943
- title: Specifications and guidelines for titles mixed natively in 2.0
- publisher: Netflix Studio Partner Help
- url: https://studiopartner.netflix.net/studio/branded-specifications-mixed-2-0
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: 2.0 music-and-effects submix true peak -2 dBFS over a -20 dBFS
  reference by limiting, IMF packaging
## S6944
- title: Dolby Atmos for podcast and audiobooks: example delivery specification
- publisher: Dolby Laboratories professional support
- url: https://professionalsupport.dolby.com/s/article/Example-Dolby-Atmos-Podcast-Delivery-Specification
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: masters as ADM BWF or IMF IAB, headphone monitoring in binaural
  mode, binaural render mode specified per bed and object; read from a search
  excerpt
## S6945
- title: Faust home page
- publisher: GRAME
- url: https://faust.grame.fr/
- published: n.d.
- retrieved: 2026-12-13
- tier: P
- supports: Faust compiles signal-processing descriptions to C++, C, LLVM,
  WebAssembly, Rust and others
## S6946
- title: EBU Tech 3285 Supplement 5: the axml chunk
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/tech/tech3285s5.pdf
- published: 2003
- retrieved: 2026-12-14
- tier: P
- supports: an axml chunk is defined as a supplement to the Broadcast Wave
  Format specification; its contents were not read in detail
## S12800
- title: EBU R 128-2023, audio loudness normalisation and permitted maximum
  level
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/r/r128.pdf
- published: 2023
- retrieved: 2026-12-14
- tier: P
- supports: programme loudness target -23.0 LUFS, plus or minus 1.0 LU for
  live programmes, 0.2 LU quality-control tolerance, true peak at most -1
  dBTP with 0.3 dB meter tolerance, a lower target on purpose must be
  flagged; a technical standard, not a UAE rule
## S12801
- title: EBU R 128 s1, loudness parameters for short-form content
- publisher: European Broadcasting Union
- url: https://tech.ebu.ch/docs/r/r128s1.pdf
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: -23.0 LUFS, maximum short-term loudness -18.0 LUFS (+5 LU),
  maximum true peak -1 dBTP; no loudness-range limit for short spots
## S12802
- title: Loudness normalization (Spotify for Artists)
- publisher: Spotify
- url: https://support.spotify.com/us/artists/article/loudness-normalization/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: -14 LUFS by ITU 1770, true peak at most -1 dB or -2 dB when
  louder than -14, positive gain leaves 1 dB headroom, listener settings
  -11, -14 and -19, no normalisation on the web player or third-party devices
## S12803
- title: Models (speech, sound effects, music, deprecations)
- publisher: ElevenLabs
- url: https://elevenlabs.io/docs/overview/models
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: model ids and language counts for eleven_v4, v4_turbo, v3,
  multilingual_v2, flash_v2_5; Turbo models match Flash apart from latency
  and Flash is recommended over Turbo
## S12804
- title: Eleven Music terms
- publisher: ElevenLabs
- url: https://elevenlabs.io/music-terms
- published: 2026-10-09
- retrieved: 2026-12-14
- tier: P
- supports: per-plan eligibility, monthly generation and download minutes,
  streaming distribution, media rights excluding film, TV, radio and studio
  games on every plan but the last, "Enterprise Music"; model resale
  prohibited on self-serve plans
## S12805
- title: Sound Mix Specifications and Best Practices (branded content)
- publisher: Netflix Studio Partner Help Center
- url: https://partnerhelp.netflixstudios.com/hc/en-us/articles/360001794307
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: near-field mix -27 LKFS plus or minus 2 LU dialogue-gated, true
  peak -2 dB, ITU-R BS.1770-1, 48 kHz 24-bit LPCM; rendered in a browser
## S35000
- title: EBU R 128, Loudness normalisation and permitted maximum level
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128.pdf
- published: 2023
- retrieved: 2026-12-14
- tier: P
- supports: -23.0 LUFS target, plus or minus 0.5 LU general and 1.0 LU
  live tolerance, 0.2 LU measurement tolerance, -1 dBTP with 0.3 dB
## S35001
- title: EBU R 128 s1, Loudness parameters for short-form content
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128s1.pdf
- published: 2020-08
- retrieved: 2026-12-14
- tier: P
- supports: short-term maximum -18.0 LUFS with +0.2 LU tolerance, no
  loudness range for short form, -1 dBTP, whole-mix measurement
## S35002
- title: EBU R 128 s2, Loudness in streaming
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128s2.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: stream unchanged at -23.0 LUFS, interim -20.0 to -16.0
## S35003
- title: EBU R 128 s3, Loudness in radio
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128s3.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: production -23.0 LUFS and -1 dBTP, distribution level
  range -20.0 to -16.0 LUFS, return to -23.0, Tech 3344 peaks
## S35004
- title: EBU R 128 s4, Loudness normalisation of cinematic content
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128s4.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: dialogue loudness, LDR at most 5 LU, centre channel or
  full stereo mix as the dialogue basis, anchor normalisation
## S35005
- title: EBU Tech 3343, Guidelines for production per R 128
- publisher: EBU
- url: https://tech.ebu.ch/docs/tech/tech3343.pdf
- published: 2023
- retrieved: 2026-12-14
- tier: P
- supports: 73 dBC per speaker at -23 LUFS pink noise 500-2000 Hz,
  rooms 125 to 250 m3, show monitor gain, dialnorm -27 and -31
  warning, -2 dBTP for MPEG-1 Layer II and AC-3
## S35006
- title: EBU Tech 3344, Guidelines for distribution and reproduction
- publisher: EBU
- url: https://tech.ebu.ch/docs/tech/tech3344.pdf
- published: 2016
- retrieved: 2026-12-14
- tier: P
- supports: -2 dBTP end-stage limiter before an encoder, AC-3 RF
  mode decoder peak -4 dBTP, distribution does not change dynamics
## S35007
- title: EBU R 37, Relative timing of sound and vision
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r037.pdf
- published: 2007-02
- retrieved: 2026-12-14
- tier: P
- supports: each stage 5 ms early to 15 ms late; at emission 40 ms
  early, 60 ms late; blip and flash header kept in files
## S35008
- title: The Audio Definition Model (guide, BW64, chna, loudness)
- publisher: EBU ADM Implementers Group
- url: https://adm.ebu.io/
- published: n.d.
- retrieved: 2026-12-14
- tier: P
- supports: BW64 successor of RF64, axml and chna chunks, chna layout,
  renderer uri urn:itu:bs:2127:0:itu_adm_renderer in loudnessMetadata
## S35009
- title: Rec. ITU-R BS.1770-5, algorithms to measure loudness
- publisher: ITU-R
- url: https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1770-5-202311-I!!PDF-E.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: Table 3 and Table 4 channel weights (+1.5 dB at 60 to 120
  degrees azimuth, elevation under 30), LFE not counted
## S35010
- title: Immersive Audio Model and Formats v2.0.0
- publisher: Alliance for Open Media
- url: https://aomediacodec.github.io/iamf/v2.0.0.html
- published: 2026-08-10
- retrieved: 2026-12-14
- tier: P
- supports: profiles 0 to 5 and limits (Simple and Base from v1.0.0
  errata), OBU types, codecs string, mix presentation loudness fields
## S38700
- title: Rec. ITU-R BS.2088-2 (11/2025), Long-form file format (BW64)
- publisher: ITU-R
- url: https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.2088-2-202511-I!!PDF-E.pdf
- published: 2025-11
- retrieved: 2026-12-14
- tier: P
- supports: chunk IDs ds64, JUNK, axml, bxml, sxml, chna; XML in UTF-8;
  chna 0x0FFF rule, ckSize 4 + 40N; editions 2015, 2019, 2025
## S38701
- title: Rec. ITU-R BS.2076-3 (02/2025), Audio Definition Model
- publisher: ITU-R
- url: https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.2076-3-202502-I!!PDF-E.pdf
- published: 2025-02
- retrieved: 2026-12-14
- tier: P
- supports: audioFormatExtended version, absent means BS.2076-0;
  profile attributes; cartesian flag; chna link rules
## S38702
- title: EBU R 128 (2023, V5), Loudness normalisation and maximum level
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: recommends h to j, plus or minus 0.5 LU since V3, 1.0 LU
  not practical, QC 0.2 LU
## S38703
- title: EBU Tech 3306 v2, RF64 (June 2018)
- publisher: EBU
- url: https://tech.ebu.ch/docs/tech/tech3306.pdf
- published: 2018-06
- retrieved: 2026-12-14
- tier: P
- supports: RF64 withdrawn in favour of BS.2088; 18-position channel
  mask removed in BW64; BS.2088-0 published October 2015

## S40203
- title: EBU R 128 (2023, V5) and R 128 s1 (short form), read in full
- publisher: EBU
- url: https://tech.ebu.ch/docs/r/r128.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: loudness QC tolerance. Verbatim R 128 i: "a tolerance of
  ±0.2 LU is allowed in order to take account of measurement errors";
  h: "a tolerance of ±1.0 LU is permitted"; history V3: "tolerance
  changed to ± 0.5 LU (except Live-programmes)"; s1 b as i

## S40204
- title: ITU-R BS.1770, status page
- publisher: ITU-R
- url: https://www.itu.int/rec/R-REC-BS.1770
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: current meter revision. Verbatim: "BS.1770-5 (11/2023)
  Algorithms to measure audio programme loudness and true-peak audio
  level In force (Main)"; "BS.1770-4 (10/2015) ... Superseded"

## S40205
- title: EBU Tech 3341 (2023, V4), EBU Mode metering, section 2.10
- publisher: EBU
- url: https://tech.ebu.ch/docs/tech/tech3341.pdf
- published: 2023-11
- retrieved: 2026-12-14
- tier: P
- supports: measurement channels. Verbatim: "ITU-R BS.1770 does not
  include the LFE channel in the measurement." and "it shall not be
  included in an 'EBU Mode' loudness meter"

## S40206
- title: ITU-R BS.2076-3, Audio Definition Model, Table A1-19
- publisher: ITU-R
- url: https://www.itu.int/rec/R-REC-BS.2076
- published: 2025-02
- retrieved: 2026-12-14
- tier: P
- supports: current revision "BS.2076-3 (02/2025) ... In force (Main)";
  cartesian field. Verbatim: "Shall be set to 0 to indicate that
  spherical coordinates are used. Shall be set to 1 to indicate that
  Cartesian coordinates are used."
