# ElevenLabs TTS — Reference

## Default voice

| Field | Value |
|-------|-------|
| Voice ID | `r2b2z8wPmZeh7CQksHSs` |
| Name | Brian — Neutral and Measured |
| Language | Korean (ko) |
| Accent | Seoul |
| Gender | Male |
| Age | Middle-aged |
| Category | Professional |
| Use case label | Advertisement |
| Recommended model | `eleven_multilingual_v2` |

Override via `VOICE_ID` env var if a different voice is preferred (e.g., a female voice for cosmetics).

## API key handling

The key is sensitive — never commit it to any file in this skill. Source it from:

1. `$ELEVENLABS_API_KEY` env var (preferred)
2. Inline user prompt (set for current shell session only)

If neither is available, ask the user before continuing.

## Endpoint

```
POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128
Headers:
  xi-api-key: <key>
  Content-Type: application/json
Body:
  {
    "text": "<korean text>",
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
      "stability": 0.4,
      "similarity_boost": 0.8,
      "style": 0.45,
      "use_speaker_boost": true
    }
  }
```

## Voice settings cheatsheet

| Setting | Hook | Body | CTA |
|---------|------|------|-----|
| stability | 0.4 | 0.4 | 0.4 |
| similarity_boost | 0.8 | 0.8 | 0.8 |
| style | 0.5–0.55 (more expressive) | 0.4 (neutral) | 0.6 (energetic) |
| use_speaker_boost | true | true | true |

Lower `stability` = more expressive (good for hooks). Higher `style` = more emotional inflection.

## Rate limits

| Plan tier | Concurrent requests |
|-----------|---------------------|
| Free / Starter | 1 |
| Creator | 3 (current account) |
| Pro | 5 |

**Critical**: If you submit more than the limit in parallel, the extra requests return a JSON error body but `curl` writes that JSON into the .mp3 file. The file looks fine size-wise (~600 bytes) but ffprobe will fail with "Failed to find two consecutive MPEG audio frames".

**Mitigation**: Generate in batches of 3 (or sequentially). The `scripts/tts_korean.sh` wrapper validates the response and fails loudly if the body is JSON instead of mpeg.

## Character cost estimate

| Plan | Characters/month included |
|------|---------------------------|
| Creator (current) | 100,000 |

A 30s shopping shorts uses ~200 characters of narration → ~500 shorts/month on Creator plan. Effectively free per video.

## Korean-specific tips

- Numbers: Write as Korean reading not digits where possible. "20,580원" works but ElevenLabs reads digits naturally. "2만 580원" sometimes reads better.
- SPF: "SPF" is read letter-by-letter (good).
- Brand names: Test once — "헤라" reads correctly, "AHC" reads as "에이에이치씨" (acceptable).
- Numbers with `%`: "68%" reads as "육십팔 퍼센트" naturally.
- Foreign loanwords: "쿠션", "리필", "선쿠션" all read correctly.
