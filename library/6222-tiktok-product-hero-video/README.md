# TikTok Product Hero Video

A Codex skill for turning a product image and product information into a five-second, vertical, static-to-motion UGC ad package.

The skill analyzes the product, selects one high-impact selling point, writes a short spoken Hook, generates a realistic creator-and-product Hero Image with `$imagegen`, and produces a concise image-to-video prompt with native synchronized dialogue direction.

## What It Produces

- Product visual and marketing analysis
- One 5-second English Hook
- Hero Image generation prompt
- An actually generated and visually checked Hero Image
- Hero Image retry and quality-control record
- Native dialogue and voice direction
- Final image-to-video motion prompt
- A manifest containing the selected settings and generated file paths

The final package is saved under:

```text
prompt-outputs/<product-slug>-hero-<timestamp>/
```

## Workflow

```text
Product reference
  -> visual and marketing analysis
  -> selling-point selection
  -> 5-second spoken Hook
  -> realistic Hero Image generation
  -> Hero Image quality check (up to 3 attempts)
  -> native-dialogue motion prompt
  -> packaged outputs and manifest
```

## Design Principles

- **Strict product fidelity:** preserve the supplied product's shape, colors, proportions, logo, and visible packaging text.
- **Real-world UGC:** favor believable smartphone footage, natural skin texture, ordinary styling, and lived-in environments over polished AI-influencer imagery.
- **Minimal motion:** use one continuous shot and one primary product interaction to reduce morphing and hand artifacts.
- **Native dialogue:** the visible creator speaks one exact line, with language, accent, voice, pacing, and lip-sync direction included in the motion prompt.
- **One selling point:** keep the message understandable within five seconds.

## Interaction Modes

The skill chooses one mode based on the product and source image:

| Mode | Typical use |
| --- | --- |
| `held_in_hand` | Compact, lightweight products |
| `used_by_creator` | Products with one simple, visible operation |
| `placed_beside_creator` | Tabletop, medium-size, fragile, or packaging-led products |
| `worn_by_creator` | Apparel, accessories, eyewear, or headphones |
| `foreground_display` | Strict-fidelity fallback when interaction may distort the product |

## Requirements

- Codex with skill support
- The built-in `$imagegen` skill available for Hero Image generation or editing
- At least one usable product image
- Product information containing supported features or selling points
- Python 3 for `scripts/write_hero_package.py`

The skill generates the Hero Image and the final video prompt. It does **not** directly submit the prompt to Seedance or another video-generation service. Native speech and lip-sync quality depend on the target video model.

## Installation

Clone the repository into your Codex skills directory:

```bash
git clone https://github.com/newkinghaaland/tiktok-product-hero-video.git \
  ~/.codex/skills/tiktok-product-hero-video
```

Restart Codex after installation so the skill can be discovered.

## Usage

Attach a product image and provide product details, then ask Codex to use the skill:

```text
Use $tiktok-product-hero-video to create a five-second product ad package.

Product: 2-in-1 airflow hair styler
Market: United States
Audience: women who style their hair at home
Key features: curling and straightening, cool airflow, reduced heat exposure
Goal: highlight fast, easy styling
```

Optional inputs include the target audience, target market, preferred creator style, setting, CTA, and target video model. When omitted, the skill infers practical defaults from the product.

## Output Files

```text
analysis.md
hook.md
hero-image-prompt.md
hero-image-qc.md
audio-direction.md
video-motion-prompt.md
manifest.json
product-reference-<n>-<filename>
hero-image-<filename>
rejected-hero-attempt-<n>-<filename>  # when applicable
```

`video-motion-prompt.md` is the final prompt intended for an image-to-video model. The generated Hero Image is its first-frame reference.

## Repository Structure

```text
tiktok-product-hero-video/
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- references/
|   `-- prompt-guidelines.md
`-- scripts/
    `-- write_hero_package.py
```

## License

No license has been added yet. Until one is provided, normal copyright restrictions apply.
