# Gulf and standard Arabic in a voice

Verified: 2026-12-07

Read when a voice will speak Arabic. The register of a client's Arabic
is decided once, in the `arabic-brand-sheet`; this file says what that
decision means for the ear. Facts about the language in the UAE are in
[uae-market](../../uae-market/SKILL.md).

## The three registers

- **Standard Arabic (MSA)**: the written language, heard in news and
  formal speech. Understood everywhere; reads as formal and slightly
  distant in a retail advert. [judgment]
- **White dialect**: a plain, light register between the two, keeping
  grammar and vocabulary that most Arab speakers understand without
  local colour. The shared pack names it as the default until the brand
  sheet says otherwise. [judgment]
- **Emirati**: the local spoken variety of the UAE, a Gulf (Khaleeji)
  dialect. [S15] An Emirati line sounds close and trusted to a local
  listener. [judgment]

## What a generated voice can do

- The models pages list Arabic, and for the multilingual v2 model
  a UAE entry. [S1][S2] They name no dialect control,
  no Gulf setting and no list of Gulf voices. Treat a Gulf result as
  a thing to test, not a feature. [unverified] Test it with the
  [voice-test sheet](../playbooks/native-listener-test.md) on a
  voice from the dated [shortlist](gulf-voice-shortlist.md).
- A voice built from a standard Arabic sample speaks standard Arabic
  whatever the words. A Gulf-sounding result needs a voice whose
  sample is Gulf speech, and a script written in that register.
  [judgment]
- A cloned voice carries its owner's accent. Cloning needs the
  speaker's explicit consent. [S11]

## Choosing the register for a piece

1. Take the register from the signed `arabic-brand-sheet`. Done when
   you can quote its line.
2. No sheet line for speech: use the white dialect and say so in the
   `sound-pass`. A Gulf line only when the client sheet allows it
   and the voice test passes. [judgment]
3. Retail, food, home services, a local audience: Gulf or white; a
   bank, a clinic, a government link: standard or white. [judgment]
4. A brief that names another country is outside the agency's scope:
   say so and pass it to the account manager.

## Writing for the ear

- Write what is said, not what is read: short clauses, one idea a
  breath, no stacked genitive chains.
- Numbers, prices and dates are written out in Arabic words in the
  script, in the order the voice will say them. A price such as
  `AED 138` becomes "مئة وثمانية وثلاثون درهماً". [judgment]
- The number's case follows the sentence: after a preposition such as
  من or ب it is oblique, so "starts from AED 290" is "من مئتين
  وتسعين درهماً", not "مئتان وتسعون". The unit agrees with the count:
  3 to 10 take the plural "دراهم", 11 to 99 a singular with tanween
  ("درهماً"), 100 and over a singular genitive ("مئة درهم"). In a Gulf
  script write the number as it is said aloud. The `arabic-editor`
  confirms each number line before a request. [judgment]
- Brand names and English words inside Arabic: decide the sound once
  (Arabic spelling, English sound, or an IPA key), put it in a
  pronunciation dictionary, and read the transcript of the delivery line; no
  paid test of the
  name alone.
- Diacritics (tashkeel): add them only on the words a voice gets wrong
  (a name, a word with two readings); a fully pointed script can read
  stiffer. Choose by the Arabic editor's reading, not a paid test of
  both. [judgment]
- Religious phrases (in sha' Allah, mashallah) are said by a voice only
  where the sheet allows them and the Arabic editor has read the line.
- Direction: the script is read right to left, the sound-pass lists
  its lines by id with a transliteration for the non-Arabic reader.

## Failure modes

- A standard-Arabic voice on a Gulf-style script: stiff, comic.
- A model that reads English brand names with an Arabic accent: fix
  with the dictionary, not the speed.
- Numerals read digit by digit, or in the wrong gender: write words.
- A voice that drops into another language mid-line: send `ar` and
  re-make; if it persists change the voice.

## Mini-example

A home-care spot for Abu Dhabi households. The sheet says white dialect
with one Gulf greeting, confirmed by the client's reader. The voice is a
Gulf-sample voice at stability 0.6; the number line is written in words;
the brand name is aliased. Four takes were compared by the Arabic
editor; take 3 was kept because it held the greeting's accent without
bending the next line.

Guidance for marketers, not legal advice; check the primary source and note the
date read before acting.
