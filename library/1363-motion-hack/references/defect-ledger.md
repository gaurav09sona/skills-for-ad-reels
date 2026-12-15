# Defect ledger

One row per defect seen in a real generation, newest last. Add a row when the creator says something misbehaved: the date, the model it happened on, what was seen and the fix used. Never delete a row.

A row becomes a permanent rule (in `SKILL.md`, or in the gotchas of `references/prompt-template.md`) only when the creator agrees at the review step (workflow step 10). Fill the last column when it does, so each lesson lives in one place.

| Date | Model | Defect seen | Fix used | Promoted to |
|---|---|---|---|---|
| 2026-06-23 | Seedance 2.0 | Gotchas 1 to 10 in `references/prompt-template.md`, recorded together; the per-defect dates were not kept. | The wording fixes inside each gotcha. | Already rules. |
| 2026-10-02 | Seedance 2.0 | Not a defect seen in a generation: the text rule had no safe zone, so baked text could land under the Instagram interface (the top and bottom edges and the right column). | The text rule now says all text stays inside the central band of the frame, clear of the top, bottom and right edges, with any logo well below the top edge, in English and in Chinese, as framing and not as pixel numbers. Not yet tested on a generation. | `SKILL.md` non-negotiable rules; the text rule in `references/prompt-template.md`; `scripts/verify_prompt.py` checks it. |
