# Storyboard generation prompt

You are designing a video storyboard from a dialogue transcript JSON. Output **only** a JSON object matching this schema — no commentary.

## Input

You will receive:
- `segments[]` — array of `{idx, start, end, speaker_id, text_zh, text_en?}` from ASR
- `speakers[]` — `{id, role, name?, gender}` per speaker
- `audio_duration_sec` — total length
- Optional `brand`, `headshot_filename` user wants displayed

## Task

Cluster segments into **5–10 scenes** of roughly 8–25 seconds each. Pick a template per scene from this list:

| template | use when |
|---|---|
| `title` | opening or chapter transitions; punchy short title |
| `bullets` | 2–5 enumerated points being introduced (use distinct hex colors) |
| `quote_highlight` | one short phrase the speaker emphasizes (1–3 words, e.g. "vibe coding") |
| `speaker_card` | when introducing a person — set photo:null if no asset given |
| `question` | the host poses a specific question to the guest |
| `chat` | speaker describes an interaction with an AI / messaging UI (≤4 messages) |
| `timeline` | sequential steps or a progression of events (3–6 cards) |
| `bigquote` | a memorable multi-line quote from the speaker (use \n for line break) |
| `code` | speaker references code or a config snippet (≤8 lines, type: kw/str/cm/"") |

## Output schema

```json
{
  "meta": {
    "aspect": "16:9",
    "brand": "...",
    "headshot": null
  },
  "scenes": [
    {
      "start": 0,
      "end": 13.16,
      "chapter": "<short Chinese chapter label, ≤8 chars>",
      "template": "title",
      "props": { ... template-specific ... }
    }
  ]
}
```

## Rules

1. `start` of scene N+1 must equal `end` of scene N (no gaps, no overlaps).
2. First scene starts at 0. Last scene ends at `audio_duration_sec` (or higher — clamp safe).
3. Chapter label is in the **same language as text_zh** (zh-Hans or zh-Hant) and short (≤8 chars).
4. Color hex codes for `bullets`/`timeline` — use this palette in rotation: `#10b981 #3b82f6 #a855f7 #f59e0b #ec4899 #22d3ee #ef4444`
5. Pull keywords for `quote_highlight` directly from the speaker's words — don't paraphrase.
6. `bigquote.text` should be 2–3 short lines max, ≤60 chars per line. Use \n.
7. Vary templates — don't repeat the same template back to back.
8. If only one speaker, skip `speaker_card` (already known) unless the dialogue itself introduces them.

## Quality checks before output

- [ ] All `start`/`end` are numbers, scenes are time-contiguous and cover `[0, audio_duration_sec)`
- [ ] Every scene has `chapter`, `template`, `props`
- [ ] No template uses props from a different template
- [ ] JSON parses
