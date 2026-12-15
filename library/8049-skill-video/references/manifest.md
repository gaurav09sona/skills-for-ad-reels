# Starter manifest

UTF-8 JSON, with `title` (1–48 characters), optional `subtitle` (up to 90), and `scenes` (2–12). Each scene has `type`, `heading` (up to 70), `duration` in seconds (4–20), optional `label` (up to 40), optional `body` (up to 220), and `items` (a list of strings). Supported types: `prompt`, `inputs`, `process`, `result`, `conversation`, `loop`, `end`.

- prompt: `body` is the request, items are the response lines (1–3, up to 110 characters each). Combined request and response must fit within 180 characters.
- inputs: 2–6 source/tool names (up to 45 characters each).
- process: 2–5 action labels (up to 45 each), activated from left to right.
- result: 1–3 result cards (up to 110 each); `body` is the next action.
- conversation: 2–4 messages (up to 110 each). Include role in each string.
- loop: 3–4 short stage labels (up to 45 each). Only for supported recurring workflows.
- end: no items, `body` is a brief accurate outcome.

The renderer treats all manifest strings as text, never as HTML or JavaScript. Source provenance belongs in source-map.md, not on-screen internal paths. Keep dense source details in the editable project documentation and reduce on-screen copy. The character limits are guardrails; inspect actual wrapping at render time.

See `assets/example.json` for a synthetic self-demo. It explains this video skill itself; it is not evidence of a real client's results. A typical 60-second video can use durations 6, 9, 9, 10, 10, 10, 6, but content determines which scene types belong.
