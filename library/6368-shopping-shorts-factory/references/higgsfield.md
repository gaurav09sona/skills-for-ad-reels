# Higgsfield CLI — Reference

## Auth verification

```bash
higgsfield account status
# → "<email> — <plan> plan, <credits> credits"

higgsfield auth token   # show the bearer token (for debugging)
higgsfield auth login   # re-auth if needed
```

## Models we use

### Images: `nano_banana_2` (Nano Banana Pro)

- **Cost**: 2 credits per image
- **Default resolution**: 2K (1536×2752 for 9:16)
- **Aspect ratios**: `9:16`, `16:9`, `1:1`, etc.
- **Strengths**: Sharp text rendering, photoreal K-beauty editorial style, accurate cosmetics product depiction

Submit:
```bash
higgsfield generate create nano_banana_2 --json \
  --prompt "<prompt>" \
  --aspect_ratio "9:16"
# Returns: ["<job_uuid>"]
```

### Videos: `kling3_0` (Kling v3.0)

- **Cost**: 1.75 credits per second
- **Duration range**: 3–15 seconds (the CLI rejects outside this range)
- **Aspect ratios**: `9:16`, `16:9`, `1:1`
- **i2v**: pass start image via `--start-image <uuid>` (an image job UUID OR an uploaded media UUID)
- **Strengths**: Smooth motion, character-consistent, good for product reveals and beauty applications

Submit:
```bash
higgsfield generate create kling3_0 --json \
  --prompt "<prompt>" \
  --duration 5 \
  --aspect_ratio "9:16" \
  --start-image <uuid>
# Returns: ["<job_uuid>"]
```

## CLI JSON output shapes

When you pass `--json`, `generate create` returns a bare JSON array of UUIDs:
```json
["1ee49b91-cffc-486b-afa2-bf0986914490"]
```

`generate get <id> --json` and `generate wait <id> --json` return a flat object:
```json
{
  "id": "...",
  "status": "completed",
  "display_name": "Nano Banana Pro",
  "job_set_type": "nano_banana_2",
  "result_url": "https://d8j0ntlcm91z4.cloudfront.net/.../*.png",
  "created_at": 1777985903,
  "params": { ... }
}
```

The MCP server returns a slightly different shape with `generation.results.rawUrl` — handle both in any wrapper script.

## Wait command flags (DO NOT confuse)

```bash
# Correct (CLI):
higgsfield generate wait <id> --timeout 8m --interval 4s --quiet --json

# Wrong (MCP/old): --wait-timeout, --wait-interval — CLI will error
```

## Cost cheatsheet

| Clip | Cost (credits) |
|------|---------------:|
| Image 9:16 (nano_banana_2) | 2 |
| Video 5s (kling3_0) | 8.75 |
| Video 8s | 14 |
| Video 10s | 17.5 |
| Video 12s | 21 |
| Video 15s | 26.25 |

## Other useful models (not used by default)

| Model | Strength | Default use |
|-------|----------|-------------|
| `seedance_2_0` | Reference-driven, identity-consistent (multi-SKU lineup) | Skip unless need multi-product consistency |
| `veo3_1` | Ultra-realistic cinematic | Higher cost, save for hero clips |
| `wan2_7` | Audio-synchronized | Use when audio must drive lip sync |
| `marketing_studio_video` | Modes: UGC / Hyper Motion / Wild Card | Use for one-click product ad style |

## Output resolution quirks

Kling 3.0 outputs vary by start_image aspect: 716×1284 or 768×1344. Always re-normalize to 720×1280 in ffmpeg:

```
scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1
```

## Polling cadence

- Image jobs: usually complete in 6–15s
- Video 5s: 60–90s
- Video 10s: 90–150s
- Video 15s: 120–200s

Use `--interval 4s --timeout 5m` for images, `--interval 5s --timeout 8m` for videos.
