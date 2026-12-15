# remotion-product-ads

A [Claude](https://claude.com/claude-code) **skill** for building short vertical
advertisement videos for physical products (dietary supplements, cosmetics,
food, gadgets) with [Remotion](https://remotion.dev) (React → MP4).

You give it a product photo and a few lines of copy (a hook, benefits, a price);
it assembles a phone-ready **1080×1920** clip using a reusable 4-scene template
(**Hook → Product → Benefit → CTA**), paced so the text is actually readable
while scrolling.

## What's inside

| File | Purpose |
| --- | --- |
| `SKILL.md` | The skill: architecture, timing/readability rules, motion principles, theming, workflow. |
| `references/productad-template.md` | Complete, ready-to-paste Remotion component code (schema + 4 scenes + fonts). |
| `references/animation-and-timing.md` | The reasoning behind the pacing and motion choices. |
| `scripts/cutout.py` | Product background removal (rembg/u2net) for a clean floating-product look. |

## Highlights

- **One template, many videos as props** — a new ad is a new `<Composition>`
  with new `defaultProps`, not a rewrite. New capabilities are added as optional
  props with backward-compatible defaults.
- **Readability first** — durations are sized to reading speed (~2.5–3 words/s)
  because these are watched muted on phones.
- **Tasteful motion** — GPU-only `transform`/`opacity`, ease-out springs, never
  from `scale(0)`.
- **Cyrillic-safe typography** and product background removal included.

## Installing as a Claude skill

Place this folder where your Claude client discovers skills (e.g. a
`skills/` / `.claude/skills/` directory, or install via your plugin
marketplace). Claude reads `SKILL.md` and pulls in the reference files as
needed.

## Requirements (in the target Remotion project)

- `remotion`, `@remotion/google-fonts`, `@remotion/transitions`, `@remotion/zod-types`, `zod`
- Optional: `@heroicons/react` for icons; `pip install rembg pillow` for `cutout.py`

## License

MIT — see [LICENSE](LICENSE).
