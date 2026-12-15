# ElevenLabs setup and voice selection

## Safe browser-assisted setup

When the user says they are signed in to ElevenLabs in Chrome and asks Codex to configure it:

1. Use `control-chrome`; never inspect cookies, passwords, storage, or profiles.
2. Open or claim `https://elevenlabs.io/app/api/api-keys`.
3. Create a project-specific key named `Codex Handdrawn Explainer`.
4. Restrict it to Text to Speech: Access and Voices: Read. Leave all unrelated endpoints disabled.
5. Set a modest usage cap when the UI supports one.
6. Save it directly to `<project>/.env` as `ELEVENLABS_API_KEY=...` without emitting the value to chat or terminal output.
7. Close the one-time secret dialog and verify only that `.env` exists and is non-empty.

Creating a restricted key is authorized only when the user explicitly asks Codex to configure the signed-in account.

## Manual setup

Direct the user to <https://elevenlabs.io/app/api/api-keys>. Tell them to store the key locally and never paste it into chat.

## Default model and settings

Use `eleven_multilingual_v2` for stable Chinese long-form narration:

```json
{
  "stability": 0.48,
  "similarity_boost": 0.78,
  "style": 0.22,
  "speed": 1.0,
  "use_speaker_boost": true
}
```

For calm financial education, reduce `style` to 0.10–0.18. For energetic social video, use 0.25–0.35. Avoid extreme settings that introduce unstable pronunciation.

## Automatic Chinese voice ranking

For Chinese narration, restrict automatic candidates to voices whose name, description, accent, language, or labels indicate Chinese, Mandarin, `zh`, 中文, 普通话, or 国语. Then rank narrator, educator, professional, warm, informative, or storyteller traits within that pool.

If synthesis returns `402 paid_plan_required`, try the next ranked Chinese/Mandarin candidate. Do not fall back to English role voices such as Bella, River, Sarah, George, or similar foreign-character voices for Chinese narration. If no Chinese/Mandarin candidate succeeds, stop with a clear message and ask the user to add, enable, or choose a usable Chinese voice.

Use `--allow-cross-language-voice` only when the user explicitly accepts cross-language casting.

## Voice cloning

Use a reference recording only when the user owns it or has explicit permission. Prefer 8–20 seconds of clean, single-speaker, dry speech without music or room echo.
