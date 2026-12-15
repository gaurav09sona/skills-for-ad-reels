# External Audio Generation

Use this reference when the edit needs generated narration, voice-over, music, loops, or a temporary soundtrack beyond Resolve Studio's local AI speech generator.

## Secrets

Never write API keys into `SKILL.md`, scripts, references, Resolve projects, logs, or prompts.

Read keys from environment variables at runtime:

- `ELEVENLABS_API_KEY`: ElevenLabs API key.
- `ELEVENLABS_VOICE_ID`: default ElevenLabs voice ID.
- `OPENROUTER_API_KEY`: OpenRouter API key.
- `OPENROUTER_MUSIC_MODEL`: optional explicit music model override.

If environment variables are missing, the OpenRouter script falls back to a local secrets file at `<SINAPSEED_HOME>/secrets/openrouter.env` (`SINAPSEED_HOME` defaults to `~/.sinapseed`). Override the path with `OPENROUTER_SECRETS_FILE`. This file must stay outside the skill folder and must be ignored by git. Do not paste or echo secret values back to the user.

Expected local file format:

```text
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=
OPENROUTER_API_KEY=
OPENROUTER_MUSIC_MODEL=
```

## ElevenLabs Voice-Over

Use ElevenLabs for polished narration, product voice-over, multilingual delivery, or voice style consistency. Prefer Resolve's `Project.GenerateSpeech()` for quick temporary guide narration when quality is not critical.

Current API shape verified from ElevenLabs docs:

- Endpoint: `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}`.
- Auth header: `xi-api-key`.
- Common query: `output_format`, for example `mp3_44100_128`.
- Common body keys: `text`, `model_id`, and optional `voice_settings`.

Default workflow:

1. Write or approve the narration script.
2. Generate narration with `scripts/generate_elevenlabs_voice.py`.
3. Import the resulting MP3/WAV into Resolve with `MediaStorage:AddItemListToMediaPool()`.
4. Place it as audio-only media on a dedicated voice-over track.
5. Duck music under narration and run subtitles from final timeline audio when needed.

## OpenRouter Music

Use OpenRouter music only when the final video benefits from a generated soundtrack and the user is comfortable sending the prompt/context externally.

Model availability changes. Before a paid music run, query `https://openrouter.ai/api/v1/models`.

Selection order:

1. If `OPENROUTER_MUSIC_MODEL` is set, use it.
2. Prefer an available model whose id/name contains `ace` and whose `output_modalities` include `audio`.
3. Otherwise use `google/lyria-3-clip-preview` for short loops/clips when available.
4. Use `google/lyria-3-pro-preview` only when a full-length song is needed.
5. If no audio-output model is found, do not fake music with a text model; ask for a local music file or another provider.

OpenRouter audio output uses the chat completions API with `modalities` including `audio`; streaming responses contain base64 audio chunks in `choices[].delta.audio.data`.

Do not trust the requested format alone. Some preview models return MP3 bytes even when `wav` is requested. `scripts/generate_openrouter_music.py` detects the actual container and converts recognized non-WAV responses to real 48 kHz PCM WAV when the output path ends in `.wav`.

## Music Prompt Contract

Keep prompts production-oriented:

- target platform: reel, YouTube, cinematic trailer, tutorial, product demo;
- duration or loop length;
- mood and energy curve;
- instrumentation;
- vocal/no-vocal requirement;
- avoid copyrighted artist imitation unless the user owns rights or requests a legally safe "inspired by broad genre" direction;
- include edit points if useful, such as hook, build, drop, calm outro.

Example:

```text
Instrumental 30-second cinematic technology reel soundtrack. No vocals.
Modern synth pulse, restrained percussion, warm bass, hopeful build.
First 3 seconds must work as a hook, then steady forward momentum.
Clean ending suitable for a product reveal.
```

## Editorial Rules

- Generated music should support the edit, not dictate it.
- Keep dialogue intelligible; duck music under voice-over.
- Treat generated music as rejected by default until the rendered mix has been checked for taste, not only for loudness. Reject beds that sound cheap, harsh, distorted, rhythmically wrong, emotionally mismatched, or distracting under dialogue.
- If no good music is available, prefer a clean dialogue/ambient draft with a marker requesting a replacement track instead of forcing a poor generated bed into the final.
- For dialogue-led reels, start with music at least 18 dB below dialogue, then adjust by audition and loudness analysis. Leave headroom for platform transcoding with true peak no higher than about `-1.0 dBTP`.
- Use generated music transparently when disclosure matters.
- For commercial delivery, verify licensing/commercial-use terms for the selected provider/model.
- Cache generated audio with prompt, model id, date, and intended usage notes.
- Run `scripts/analyze_music_timing.py` before timing final picture cuts to a generated or supplied track.
- For copyrighted commercial music, use a user-provided local file and flag synchronization/master-use rights; do not download or rip from streaming services.
