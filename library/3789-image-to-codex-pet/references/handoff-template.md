# `$hatch-pet` handoff template

Fill every placeholder with grounded information, then explicitly invoke `$hatch-pet` with the completed handoff.

```text
Use $hatch-pet to create and install a full Codex-compatible animated pet from the supplied image references.

Pet name: <display name>
Pet id: <ascii-kebab-case-id>
Description: <one short sentence>
Style preset: <auto|pixel|plush|clay|sticker|flat-vector|3d-toy|painterly|brand-inspired>
Style notes: <preserve source medium, line quality, palette, material, and mood>

Reference images:
- <absolute path> — primary identity reference; authoritative for face, body type, silhouette, proportions, outfit, palette, markings, and signature props
- <absolute path> — <additional detail or style role>

Identity lock:
Preserve <compact list of clearly visible defining traits>. For uncertain details, preserve them exactly as shown in the primary reference rather than inventing replacements.

User-requested changes:
- <explicit changes, or “none”>

Workflow constraints:
- The concrete image references are authoritative; skip brand discovery and web research.
- Generate the full nine-state Codex Pet contract: idle, running-right, running-left, waving, jumping, failed, waiting, running, and review.
- Preserve one consistent character identity and style across every row.
- Keep the whole body readable inside each 192x208 cell.
- Do not add readable text, logos, UI, scenery, detached effects, floor shadows, glow, motion blur, or unrequested props.
- Run deterministic validation and visual QA, repair only failing rows, and install the final pet under ${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>/.
- Return the package directory, pet.json path, spritesheet.webp path, official validation result, contact-sheet QA result, and repaired row IDs if any.
```
