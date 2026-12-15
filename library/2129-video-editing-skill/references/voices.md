# Voices

Narration for faceless videos, voiceovers on top of footage, and the owner's own voice in any language.
Every voice comes with a word-timed transcript, so captions, cuts and anchors treat it like a recording.

```
vedit voice list [--language bn] [--ready]            every voice with its licence and commercial flag
vedit voice say --voice <id> --file script.txt --out vo.wav
vedit voice vo <p> --voice <id> --file script.txt [--place main|audio] [--at 12] [--name vo1] [--speed 1.05]
vedit voice clone <name> --files a.wav b.wav --consent "I, <speaker>, agree to ..."   [--eleven]
vedit voice compare --files a.wav b.wav                speaker similarity (did the clone land?)
vedit voice check <p> [--source <sid>] [--asr "Rafiq=Rafique"]   Whisper reads the voiceover back
vedit dub plan|make|status <p> --to bn [--voice <id>]     the edit in another language (see Dubbing)
```

## Picking a voice

| Need | Voice | Notes (measured here, Intel Core Ultra 5 laptop, no GPU) |
|---|---|---|
| English narration, offline | `kokoro:af_heart`, `kokoro:am_michael`, `kokoro:bf_emma`, ... (54 voices) | Apache-2.0, commercial OK. With `kokoro_fp32` faster than real time here (RTF 0.87); the int8 file alone is 2.6-3.5x slower |
| Hindi, Spanish, French, Italian, Japanese, Portuguese, Chinese | `kokoro:hf_alpha`, `kokoro:ef_dora`, `kokoro:ff_siwis`, ... | same model |
| Bangla, best free quality | `edge:bn-BD-NabanitaNeural` (f), `edge:bn-BD-PradeepNeural` (m), `edge:bn-IN-TanishaaNeural`, `edge:bn-IN-BashkarNeural` | online (the script goes to Microsoft), exact word timings, ~8 s per paragraph; commercial terms unclear |
| Bangla offline | `bn_coqui:female` (natural), `bn_mimic3:0`..`15` (16 speakers, plainer) | coqui: IIT Madras data, licence looks permissive, verify before paid work; mimic3: CC BY-SA, credit "Mimic 3 (Mycroft)" |
| The owner's voice, English | `pocket:<name>` after `voice clone` | Pocket TTS from a 15 s reference; check `voice compare` (a clone scored 0.50 vs 0.13 for another voice) |
| The owner's voice, Bangla or any language | `openvoice:<name>@edge:bn-BD-PradeepNeural` (any base voice) | the base voice speaks, OpenVoice moves it to the owner's timbre (0.50 vs 0.38 for the base alone) |
| Premium, paid | `eleven:<name or id>` | ElevenLabs key; best Bangla prosody and clones |

Numbers in Bangla scripts are spelled out for the offline Bangla voices (২০২৬ -> দুই হাজার ছাব্বিশ); Edge and
ElevenLabs normalise numbers themselves. Captions show the script as written.

## Word timing

Sentences are spoken one by one and joined with pauses vedit places (0.28 s between sentences, 0.6 s
between paragraphs), so every sentence boundary is exact. Inside sentences:
- Edge and ElevenLabs: the service's own word times.
- English offline voices: Whisper (base.en) aligned to the script; the script's spelling always wins.
- Other offline voices: words spread inside the sentence by length (Whisper reads synthetic Bangla poorly).
`alignment.method` and `matched` in the result say which was used.

## Voiceover in an edit

- `--place main` (faceless videos): the voice becomes the main track. Its picture is the canvas colour, so
  put b-roll, stills (`vedit kenburns`, `vedit vfx parallax`) and graphics over it; captions come from it.
- `--place audio --at 12`: a VO clip over footage; captions include its words, music ducks under it.
The source carries the voice's licence in its notes and `assets/provenance.json`.

## Checking what the voice said

`vedit voice check` reads a voiceover back with Whisper and compares each sentence with the script:
- English word by word, Bangla by character similarity (0.75);
- numbers by value ("47", "forty-seven" and "৪৭" are the same; years said in pairs count);
- names: a capitalised word inside a sentence must be heard.

It catches a TTS that read 47 as 74 or skipped a name.

When Whisper spells a name its own way (Kokoro's "Rafiq" comes back as "graphic"), listen once. If the voice said it
right, teach the spelling: `--asr "Rafiq=graphic"`, kept in `personal/voice_asr.json`.

`vedit voice vo ... --check` runs it after speaking. A failing sentence makes it say the script once more with
hints (numbers in words, a breath before the name) and keep the take with fewer failing sentences.

## VoiceStudio and OmniVoice

When the owner's VoiceStudio app is running (vedit looks at `http://localhost:3900/v1`, or `VEDIT_VOICESTUDIO_URL`):
- its voices show up as `voicestudio:<engine>/<voice>` and speak through its local OpenAI-style API;
- interop only: VoiceStudio is AGPL and nothing of it is copied into vedit;
- each engine keeps its own licence. OmniVoice (Bangla and 600+ languages, cloning) has non-commercial weights,
  so those voices are flagged `commercial: no`.

OmniVoice inside vedit itself (its own venv, 3,267.5 MB of model files plus PyTorch, about 5 GB of free memory to run)
waits until the owner wants it.

## Dubbing

`vedit dub` (add-on `dub`) puts the edit's speech into another language, line by line in the same slots.

1. `vedit dub plan <p> --to bn` writes `dub/bn/lines.json`: each spoken sentence with its time slot (it may run up
   to 0.6 s into the pause after it) and a length budget (`budget_chars`: about 12.5 characters a second for Bangla,
   15 for English).
2. Translate each line into `to`: the meaning first, as people say it, within the budget. Numbers go in words for
   Bangla voices.
3. `vedit dub make <p> --to bn --voice bn_coqui:female [--background auto|separate|clips|none] [--check]` speaks
   each line and fits it to its slot:
   - the voice's own speed first, then up to 1.15x tempo;
   - a line still too long is reported in `rephrase`: shorten it and run `make` again;
   - lines that did not change keep their takes.

The result is `edit_dub_bn.json` next to the edit; the original stays as it was:
- the original speech is muted;
- the dub is a voiceover clip, and captions come from its words, in Bangla;
- the edit's music and effect clips stay;
- with `separate` (auto picks it when the separation model is here), the background mixed into the recording
  comes back under the dub.

Render it with `vedit render <p>/edit_dub_bn.json`.

## Cloning (consent first)

Only the owner's voice, or a speaker who agreed in their own words. `--consent` is stored with the voice in
`personal/voices/<name>/voice.json` together with the samples (1-5 clean recordings, 30-120 s in total is
plenty; no music, little room echo). `--eleven` also uploads the samples to ElevenLabs: ask first, the voice
leaves the PC. Never present a cloned voice as a real recording of the person. Pocket TTS's terms forbid
cloning without explicit, lawful consent.

## Setup

`vedit setup voice` (~20 MB: sherpa-onnx 1.13.8 + edge-tts in their own venv; sherpa-onnx 2.x removed the
espeak step that Kokoro needs for names and non-English text) and `vedit setup openvoice` (~0.8 GB with
PyTorch CPU; ask first). Models download when asked: `kokoro_multi` 132 MB (+ `kokoro_fp32` 326 MB, the same voices 3-4x faster),
`bn_coqui` 108 MB, `bn_mimic3` 80 MB, `pocket_tts` 98 MB, `openvoice_v2` 131 MB (`vedit models get <id>`).
