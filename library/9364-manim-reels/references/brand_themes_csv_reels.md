# Brand themes for CSV reels / quiz videos

Use when the user asks for certification/exam branding on vertical MCQ reels or landscape quiz videos from CSV.

## Workflow (theme-agnostic — REQUIRED)

1. **Ask the user which theme/brand to follow** before generating any video.
2. Do **not** default to Databricks, NVIDIA, or any other brand unless the user said so for this batch.
3. Confirm palette (accent + background hex) if they say “custom” or “like X but different.”
4. Smoke-render **one** sample (Q001), verify palette + layout, then bulk.

Suggested ask:

```text
Which brand theme should these reels / quiz videos follow?
1) NVIDIA — green #76B900 on near-black
2) Databricks — lava #FF3621 on navy #0A1216
3) Custom — provide accent + background hex (+ optional brand line)
```

## Built-in palette examples (only after user picks)

### NVIDIA
| Role | Hex |
|------|-----|
| BG | `#050805` or `#0D0D0D` |
| Accent | `#76B900` |
| Text | `#F2F2F2` / white |
| Muted | `#9A9A9A` |

Title example: `NVIDIA` + exam name (NCP-AAI, NCA-AIIO, …)

### Databricks (only when user chooses Databricks)
| Role | Hex |
|------|-----|
| BG | `#0A1216` |
| Accent (Lava) | `#FF3621` |
| Navy panel | `#1B3139` / `#152228` |
| Text (Oat) | `#F9F7F4` |

Title example: `Databricks` + `ML Professional · Practice Test 1`

### Custom
Copy user’s hex codes into the generator theme constants. Keep high contrast for mobile.

## Layout rules (all brands)
- Top: brand bar (accent) + series title + progress `Q n/N`.
- Question card auto-height; no overflow off frame.
- Option letter badges centered; option text vertically centered.
- Answer reveal panel must not cover option cards.
- Vertical reels: 1080×1920; landscape long-form: 1920×1080.

## Pitfalls
- Intermediate silent files: use suffix `_silent.mp4` (slug words like `silent_failures` are not silent files).
- Exact CSV row count = exact video count for vertical one-per-question batches.
- Final long landscape MP4 appears only after **all** clips concat — mid-run “file not found” is expected.
