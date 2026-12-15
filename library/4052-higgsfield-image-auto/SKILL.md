---
name: higgsfield-image-auto
description: Generate an AI image on Higgsfield using the official Higgsfield MCP. Use when the user provides an image prompt and wants to generate it on Higgsfield. Triggers on "generate image on higgsfield", "create image", "auto-generate image", "make the image on higgsfield", or any image generation request. Uses mcp__higgsfield__* tools directly — no browser automation.
version: 2.0.0
---

# Higgsfield Image Generation via MCP

Generates images directly via the official Higgsfield MCP — no browser, no Playwright.

---

## Model Selection

| Model | Best For | Identifier |
|---|---|---|
| Soul 2.0 | Fashion, editorial, portraits, UGC characters | `soul_v2` |
| Soul Cinema Preview | Cinematic film textures, movie quality | `soul_cinema_preview` |
| Nano Banana Pro | Products with text, 4K, Gemini-powered | `nano_banana_pro` |
| Nano Banana 2 | Reasoning-guided, diagrams, recognizable people | `nano_banana_2` |
| Seedream 4.5 | Structural control, keyframes for video | `seedream_v5_lite` |
| GPT Image 1.5 | Product mockups, accurate object placement | `openai_hazel` |
| FLUX.2 | Architecture, technical illustration | `flux_2` |

**Default**: Soul 2.0 — best for photorealistic portraits and UGC characters.

---

## Aspect Ratio Reference

| Ratio | Width × Height | Use Case |
|---|---|---|
| 3:4 (portrait) | `1152x2048` | Default — Instagram, TikTok profile |
| 4:3 (landscape) | `2048x1152` | Widescreen, landscape scenes |
| 1:1 (square) | `1024x1024` | Instagram feed, thumbnails |
| 9:16 (vertical) | `896x1600` | Stories, Reels |
| 16:9 (wide) | `1600x896` | YouTube thumbnails, banners |

---

## Generation Flow

1. **Select model** from table above (default: Soul 2.0)
2. **Craft prompt** — use persona rules from `/higgsfield` if invoked standalone
3. **Confirm settings** — ratio, resolution (default: 1080p/2K)
4. **Ask user for confirmation** before first generation (costs credits)
5. **Call Higgsfield MCP** image generation tool:
   - `model`: model identifier
   - `prompt`: the crafted prompt
   - `width_and_height`: e.g. `1152x2048`
   - `quality`: `1080p` or `2k`
   - `character_id`: optional — for character consistency
   - `style_id`: optional — for style presets
6. **Poll status** every 10s until `completed`
7. **Report** the image URL to the user

---

## Prompt Rules

- Use descriptive language: lighting, mood, camera, style, platform
- For portraits: include ethnicity, age range, expression, wardrobe, background
- For products: include surface, lighting setup, brand feel, text visibility
- For cinematic: anchor with "ARRI ALEXA 35, 35mm, film grain" for quality

---

## After Generation

The generated image is available in the Higgsfield asset library.
To use it as a reference for video generation:
- Pass its URL as `image_url` to the video generation tool
- Or reference it as `@image1` in a video prompt when using `/seedance-auto-generate`

---

## Pipeline Integration

1. `/ugc-hot-girl` — generates UGC character prompt
2. `/higgsfield-image-auto` ← you are here — generates the image via MCP
3. `/seedance-auto-generate` — takes the image to video
