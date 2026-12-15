# Tools and other skills

Checked 2026-12-05. Licence terms change: read the vendor's current page before publishing and record it in `credits.md`.

## Skills worth having next to this one

| Skill | Install | Use |
|---|---|---|
| Remotion official (14 skills: best-practices, create, markup, render, captions, studio, elements, maps, multimedia, saas, interactivity, docs, license, upgrade) | `npx skills add remotion-dev/skills` (global), `npx remotion skills add` (project), or `npx create-video --skills` | every Remotion API detail; this skill defers to it |
| ElevenLabs (TTS, sound effects, music, STT, dubbing, voice isolation) | `npx skills add elevenlabs/skills`; CLI `npm i -g @elevenlabs/cli` with `ELEVENLABS_API_KEY` | paid narration, SFX, music |
| HyperFrames (HeyGen), Apache-2.0: HTML/CSS → MP4 | `npx skills add heygen-com/hyperframes` | alternative renderer if the Remotion company licence is a problem; `reverse-any-video` and `style-sampling` skills for studying a reference video |
| video-use (browser-use) | github.com/browser-use/video-use | edits filmed footage: cuts filler words, grades, burns subtitles |
| OpenMontage | github.com/openmontageinc/openmontage | reference for music beat analysis, reference-video breakdown, voice direction and slideshow-risk checks |
| charlie947 motion-graphics-skills, liamrjohnston remotion-motion-graphics-skill, mort1d motion-graphics-skills | skills.sh | Remotion launch-film, camera rig and QA patterns this skill borrowed from |
| Anthropic `brand-guidelines`, `theme-factory` | github.com/anthropics/skills | style references only; no video skill there |

Revideo and Motion Canvas: not recommended (Revideo looks inactive).

## Narration

A flat read sinks a brand film: on the ucast.me event film (2026-12-05) Kokoro scored 4/10 for voice performance. Kokoro has no direction input; pick a model you can direct, write the direction down in `script.md`, and treat the read as a performance with takes.

### Direction that works on any model

- One style line for the whole film (who speaks, to whom, register), then one line per act (how it changes). Models follow emotion words better than stage directions about timing.
- Put pauses in the text and the timeline, not in the instruction: a full stop for a beat, "…" for a longer one, a separate file per line when the gap matters. On Qwen3-TTS an instruction asking for "a short pause" and "slightly hushed" slowed the whole line to 0.87 words/s (below).
- One change per take; keep the seed or voice fixed while you change the direction.
- The agent cannot hear prosody: generate 2–3 takes per key line, run `vo-check.sh`, and let the user pick at the animatic gate. Never claim a take sounds better.

Direction for the ucast.me event film (warm brand narration, fall then rise):

```
Style (whole film): A warm, close storyteller in her thirties, talking to one person, not to an audience. Natural conversational pace, mid-low pitch, a smile you can hear but never a sales lift. Sentence ends settle down, they do not go up.
Setup: curious and light, like recalling a good day.
Fall ("Then, the break. Polite smiles. No common language."): quieter, a touch of awkward sympathy; a small dry note on "Polite smiles"; "No common language" lands soft and low, like admitting something.
Turn ("And everyone understands."): relief opening up; warmer and a little brighter, never excited.
End card: settled, simple, confident; say "you cast dot me" as separate words.
```

### Local and open (Apple silicon)

| Model | Direction | Licence | Notes |
|---|---|---|---|
| Kokoro-82M | none; voice, `speed`, punctuation; misaki `[word](/phonemes/)` for pronunciation | Apache-2.0 | `pip install "kokoro>=0.9.4" soundfile`; fast; fr/es need `espeak-ng`. Tricks: speed 0.85, `tts.py`'s default (Kokoro reads about 3.5 words/s at 0.95), checked per take with `vo-check.sh`; one call per sentence with silences placed in the timeline, exclamation and question marks lift pitch; stress markup `[word](+1)` [unverified] |
| Qwen3-TTS 12Hz CustomVoice 0.6B / 1.7B (mlx-audio) | natural-language `instruct` ("Very happy and excited."); VoiceDesign 1.7B builds a voice from a description | Apache-2.0 | `pip install -U mlx-audio`; `load_model("mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit").generate_custom_voice(text=…, speaker="Ryan", language="English", instruct=…)`; English speakers Ryan, Aiden; 0.6B 8-bit is ~2 GB, 1.7B 8-bit ~3 GB |
| Kyutai Pocket TTS | by the voice prompt only: clone a 5–10 s reference read in the wanted mood (`--voice ref.wav`); `--temperature` | CC-BY-4.0 (credit Kyutai) | `pip install pocket-tts`; `pocket-tts generate --text … --output-path vo.wav`; CPU, English plus fr/es/pt/de/it voices |
| Chatterbox (Resemble AI) | `exaggeration` 0–1+ and `cfg_weight` (expressive: exaggeration ≥ 0.7, cfg_weight ~0.3); Turbo: tags `[laugh]`, `[chuckle]`, `[cough]`, no exaggeration | MIT; Perth watermark in every file | retired August 2026, unmaintained; original weights ~3.2 GB, Turbo ~3 GB; `device="mps"` |
| Dia 1.6B (Nari Labs) | dialogue `[S1]`/`[S2]` and nonverbals in the text | Apache-2.0 | in mlx-audio (`mlx-community/Dia-1.6B-fp16`); made for two-voice dialogue, not narration |
| Sesame CSM-1B | none beyond context audio | Apache-2.0 | in mlx-audio (`mlx-community/csm-1b`); conversational |
| Orpheus 3B (Canopy Labs) | inline tags `<laugh>`, `<sigh>` [unverified] | Apache-2.0 | not listed in mlx-audio; Mac run [unverified] |
| Kyutai TTS 1.6B en/fr | voice prompt | CC-BY-4.0 | streaming; Mac run [unverified] |
| F5-TTS | voice prompt | weights CC-BY-NC-4.0 | non-commercial: do not use for a brand film |

Tried here, 2026-12-05, MacBook (Apple silicon), line "Then, the break. Polite smiles. No common language.", files in the session scratchpad `tools/`:
- Pocket TTS, built-in voice `alba`, `--temperature 0.3`: ran; 4.3 s wall per call once loaded (39 s on the first call), 4.36 s take, Whisper transcript exact, ~2.05 words/s of speech. With "Then… the break." and `--temperature 0.6`: a ~0.5 s pause after "Then", ~1.6 words/s.
- Qwen3-TTS 0.6B CustomVoice 8-bit, speaker Ryan, instruct "Warm, intimate storyteller, slightly hushed; let a little awkwardness show on 'Polite smiles', and land 'No common language' softly, with a short pause before it.": ran; 58 s first load (download), 16.9 s to generate; 10.16 s take, transcript exact, but ~0.87 words/s: far too slow. Retry with emotion-only wording and no pause request [not tried].
- Quality by ear: not judged.

Local pick for warm narration: **Qwen3-TTS CustomVoice 1.7B** through mlx-audio, an Apache-2.0 open model that takes plain-language direction (Ming-3.0 TTS, Higgs Audio v3 and Fish Audio Drama 3 in mlx-audio also take cues; untried), with the style block above as `instruct` minus timing words; fall back to Pocket TTS with a reference clip read warmly by a person who consents (credit Kyutai, CC-BY-4.0).

### Paid

| Service | Direction | Commercial terms | Price |
|---|---|---|---|
| ElevenLabs `eleven_v4` / `eleven_v3` | audio tags in the text (`[sighs]`, `[whispers]`, `[curious]`, `[excited]`, `[laughs]`…); no SSML breaks, use "…" and structure; stability presets Creative/Natural/Robust [unverified on current docs] | paid plan: commercial use, indefinitely; free plan: non-commercial and must credit "elevenlabs.io" | $0.08 per 1K characters (~$0.08/min); Flash/Turbo $0.04 |
| Google Gemini TTS `gemini-3.8-flash-tts` (`-lite` cheaper) | `speech_metadata.style` per turn ("warm and gentle") + inline `<short pause>`, `<sigh>`, `<laugh>`; text is read verbatim, no directions in it; voices Sulafat (warm), Achird (friendly), Vindemiatrix (gentle) | Gemini API terms: Google does not claim ownership; paid tier for EEA/UK/CH apps | $9 per 1M audio tokens, 25 tokens/s (~$0.0135/min) until 2026-12-31, then $18/M (~$0.027/min) |
| OpenAI `gpt-4o-mini-tts` | `instructions` field; voices `marin`, `cedar` best | you own Output; must disclose the voice is AI | $12 per 1M audio tokens; **shuts down 2027-01-06**, the named successor `gpt-realtime-2.1-mini` does not serve `/v1/audio/speech`: do not start new work on it |
| Hume Octave | `description` acting instructions (Octave 1 only), `speed`, `trailing_silence` | — | Hume announced the TTS API sunset on 2026-11-13 [unverified]; check before use |

Paid pick for warm narration: **ElevenLabs `eleven_v4`** (paid plan for the commercial licence), one warm Voice Library voice, the tags below; runner-up Gemini 3.8 Flash TTS with the style block, about 6× cheaper.

```bash
curl -s -X POST "https://api.elevenlabs.io/v1/text-to-speech/$VOICE_ID?output_format=pcm_24000" \
  -H "xi-api-key: $ELEVENLABS_API_KEY" -H "Content-Type: application/json" \
  -d '{"model_id":"eleven_v4","text":"[sighs] Then… the break. Polite smiles. No common language."}' > s05.pcm
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" -d '{
  "model":"gemini-3.8-flash-tts",
  "input":[{"type":"user_input","content":[{"type":"text","text":"Then, the break. <short pause> Polite smiles. No common language.",
    "annotations":[{"type":"speech_metadata","style":"warm, close storyteller; quieter, a touch of awkward sympathy; last words soft and low"}]}]}],
  "response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":"Sulafat"}]}}' > s05.json
```

`pcm_24000` is raw 16-bit mono: `ffmpeg -f s16le -ar 24000 -ac 1 -i s05.pcm s05.wav`. Gemini returns a base64 WAV in the output step (decode with `jq` + `base64 --decode`).

Sources, checked 2026-12-05: huggingface.co model cards (hexgrad/Kokoro-82M, kyutai/pocket-tts, kyutai/tts-1.6b-en_fr, SWivid/F5-TTS, canopylabs/orpheus-3b-0.1-ft, nari-labs/Dia-1.6B, sesame/csm-1b, ResembleAI/chatterbox, Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice); github.com/Blaizzy/mlx-audio (README, qwen3_tts README); github.com/resemble-ai/chatterbox (README); github.com/hexgrad/misaki; elevenlabs.io/docs/overview/models, /docs/overview/capabilities/text-to-speech/best-practices, elevenlabs.io/pricing/api, elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform; aistudio.google.com/docs/speech-generation; cloud.google.com/text-to-speech/pricing; developers.openai.com/api/docs/guides/text-to-speech, /docs/deprecations, /api/docs/models/gpt-4o-mini-tts; dev.hume.ai/docs/text-to-speech-tts/acting-instructions.

### Measure every take

Record one file per scene (`public/vo/<scene>.wav`) and run `sh scripts/vo-check.sh public/vo/*.wav`: it prints the speech length without the silences. Set each scene's `seconds` to lead-in (`voAt`, default 0.4 s, plus the take's own lead silence) + speech + ≥ 0.5 s, except for deliberate J/L cuts. Words per second of speech over 2.9 is rushed, under 2.1 slow: rewrite the line and regenerate (at most 3 tries per line), never time-stretch. Send the spoken form of brand terms to the voice, not the display form; pick it with `say-check.sh` (it needs `WHISPER_MODEL` set to a whisper.cpp ggml model; `KOKORO_VOICE` sets the voice and, by its first letter, the language).

## Music

| Source | Commercial use |
|---|---|
| Artlist (Pro) | ads and client work; music must stay background |
| Epidemic Sound (Business) | digital ads and social; brands under $10M revenue |
| Musicbed | single-song or subscription; check paid-ad limits [unverified] |
| Pixabay Music | free, no attribution, but some tracks trigger YouTube Content ID; keep the certificate |
| ElevenLabs Music | API; paid plans; check the plan's rights table (film/TV need Enterprise) |
| Suno | paid plans only, use rights not ownership; avoid for brand work |

Safest for a brand: Artlist, Epidemic or Musicbed. Generated music adds ownership ambiguity.

Free, scriptable (not for monetized YouTube: third parties claim Kevin MacLeod tracks in Content ID, see `youtube.md`): Kevin MacLeod / Incompetech, CC BY 4.0, direct MP3 at `https://incompetech.com/music/royalty-free/mp3-royaltyfree/<Track%20Name>.mp3` (e.g. "Heartwarming", "Inspired", "Wholesome", "Carefree"). Credit on the end card and in `credits.md`: `"<Track>" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0`. Download 4–8 candidates and measure tempo and energy curve before choosing (`craft.md` § Mix as an arc).

## Captions

- Captions come from the script text, not from the transcription: align the authored words to Whisper's word timings and fail if any word is lost. Limits: ≤ 2 lines, ≤ 42 characters per line, ≥ 1 s on screen, broken at clauses (higgsfield `audio_to_captions.py`). The starter's `Caption` splits each scene's `vo` into cues within those limits and spreads them over the scene by word count, never ending on a one-word cue; on the end card every cue lands before `END_STILL_FROM` (in 9:16 a cue may take 3 lines there) so the held still never changes; replace the spread with Whisper timings when there is real VO.
- Timed word captions: `npx remotion add @remotion/whisper-webgpu @huggingface/transformers`, then `npx remotion whisper transcribe public/vo.mp3` → `public/vo-captions.json` (`Caption` type from `@remotion/captions`); CPU fallback `@remotion/install-whisper-cpp` (16 kHz WAV in). Display with the official `remotion-captions` skill. Without Node Whisper: `whisper-cli -m <ggml model> -f vo.wav -ml 1 -sow -ojf -of vo` gives one word per segment with times in `vo.json` (`-ml 1` max one word, `-sow` split on word).
- Existing `.srt`: import with the captions skill.

## Generated footage and images

- Use generated footage only for abstract or environmental B-roll, textures and short transitions. Avoid generated faces, crowds, hands, text, logos, packaging, liquids and shots over ~8 s: viewers read them as fake, and "AI-made" itself is a reputational risk for a brand (Coca-Cola 2024 and 2025 holiday ads).
- Type, logo and UI always go in Remotion, never in generated pixels.
- Directing a generated shot: one camera move chosen for what it says (push in = tension, pull out = reveal, orbit = display, crane up = ending); action with a cause and a reaction ("holds still 1 s, then…"); chain the last frame into the next shot only for continuous action; one model for the whole sequence; draft every shot cheaply before paying for finals; fix a bad clip from its source, not by rerolling (layer `layer-video-direction`, `layer-video-continuity`, `layer-video-fixes`).
- Consistency: 1–3 locked reference images, one model version, fixed seed and style block, logged per shot; one grade over all shots. New stills of an existing cast: `plates.md` § 6.
- Options: Google Gemini Omni Flash / Veo 3.1 (SynthID watermark), Runway Gen-4 (References for consistent characters), Luma Ray3 and Kling (commercial on paid plans), FLUX via BFL API (commercial rights on API output). Sora's API was shut down in Sep 2026.
- Real footage under open licences: Blender Foundation films (CC BY), with credit.
