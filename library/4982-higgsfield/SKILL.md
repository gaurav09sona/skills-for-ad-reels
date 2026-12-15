---
name: higgsfield
description: Generate cinematic AI videos and images via Higgsfield Cloud API for video brainstorming, ad prototyping, storyboarding, and social content automation.
version: 1.0
last_updated: 2026-03-17
status: beta
category: media
tags: [video, ai-generation, higgsfield, content]
---

# Higgsfield Skill

**Purpose:** Generate cinematic AI videos and images using Higgsfield Cloud API
**Trigger phrases:** "generate video", "create video", "higgsfield", "ai video", "cinematic video", "text to video", "image to video"

**Dependencies:** Higgsfield API key, curl/httpie

---

## Overview

The Higgsfield skill enables AI video and image generation directly from Claude Code sessions. Higgsfield AI provides cinematic video generation with support for Kling, WAN 2.5, Veo 3.1 integrations, presets, and UGC Factory.

**Use Cases:**
- Video brainstorming → generation
- Ad prototyping
- Storyboarding-to-video
- Social content automation

**API Base:** `https://api.higgsfield.ai/v1/`
**Dashboard:** `https://cloud.higgsfield.ai/`

---

## Authority Boundaries

| Operation | Permission | Notes |
|-----------|------------|-------|
| Generate video from text | Ask first | Costs API credits |
| Generate video from image | Ask first | Costs API credits |
| List presets | Can do without asking | Read-only |
| Check generation status | Can do without asking | Read-only |
| Download generated video | Can do without asking | Read-only |

---

## Input Validation

### Required Inputs

| Field | Type | Validation | Example |
|-------|------|------------|---------|
| prompt | string | Non-empty, <500 chars | "cinematic shot of cyberpunk city at night, neon rain" |

### Optional Inputs

| Field | Type | Default | Example |
|-------|------|---------|---------|
| preset | string | "cinematic_default" | "ugc_factory", "commercial" |
| duration | integer | 5 | 3, 5, 10 (seconds) |
| resolution | string | "1080p" | "720p", "1080p", "4k" |
| image_url | string | null | URL for image-to-video |

### Invalid Input Handling

| Invalid Input | Response |
|---------------|----------|
| Empty prompt | "Please provide a video prompt describing what you want to generate" |
| Invalid preset | "Unknown preset. Available: cinematic_default, ugc_factory, commercial" |
| Duration out of range | "Duration must be between 3 and 30 seconds" |

---

## Setup

### 1. Get an API Key

1. Sign up at https://higgsfield.ai or https://cloud.higgsfield.ai/
2. Go to API / Developer section in dashboard
3. Generate API key (format: `hfsk_xxxxxxxx`)
4. Store securely (do not commit to git)

### 2. Configure API Key

Set the environment variable:

```bash
export HIGGSFIELD_API_KEY="hfsk_your_key_here"
```

Or store in a local config file (make sure it's gitignored):

```bash
mkdir -p ~/.config/higgsfield
echo "hfsk_your_key_here" > ~/.config/higgsfield/credentials
chmod 600 ~/.config/higgsfield/credentials
```

### 3. Install the Skill

Copy or symlink this skill into your Claude Code skills directory:

```bash
# Option A: Symlink (stays up to date with repo)
ln -s /path/to/higgsfield-skill ~/.claude/skills/higgsfield

# Option B: Copy
cp -r /path/to/higgsfield-skill ~/.claude/skills/higgsfield
```

---

## API Endpoints

### Text-to-Video

```bash
curl -X POST https://api.higgsfield.ai/v1/generate/video \
  -H "Authorization: Bearer $HIGGSFIELD_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "cinematic shot of cyberpunk city at night, neon rain",
    "preset": "cinematic_default",
    "duration": 5,
    "resolution": "1080p"
  }'
```

### Image-to-Video

```bash
curl -X POST https://api.higgsfield.ai/v1/generate/video \
  -H "Authorization: Bearer $HIGGSFIELD_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://example.com/source-image.jpg",
    "prompt": "add gentle camera movement and rain effects",
    "duration": 5
  }'
```

### Check Status

```bash
curl https://api.higgsfield.ai/v1/status/{generation_id} \
  -H "Authorization: Bearer $HIGGSFIELD_API_KEY"
```

---

## Workflows

### Text-to-Video Generation

```
1. Validate prompt and parameters
2. Confirm with user (costs credits)
3. Submit generation request
4. Poll status endpoint until complete
5. Return video URL or download
```

### Image-to-Video Generation

```
1. Validate image URL is accessible
2. Validate prompt for motion/effects
3. Confirm with user (costs credits)
4. Submit generation request
5. Poll status until complete
6. Return video URL
```

---

## Error Handling

| Error | Cause | Action |
|-------|-------|--------|
| 401 Unauthorized | Invalid/expired API key | Check key, regenerate if needed |
| 402 Payment Required | Insufficient credits | Report, suggest top-up |
| 429 Rate Limit | Too many requests | Wait 60s, retry once |
| 500 Server Error | Higgsfield issue | Retry after 30s, report if persists |
| Generation failed | Content policy or processing error | Report error message to user |

### Rate Limits

| Limit | Strategy |
|-------|----------|
| Requests/min | 10 req/min default, wait between requests |
| Concurrent generations | Max 3, queue additional requests |

---

## Examples

### Example 1: Generate Cinematic Video

**User:** "Generate a video of a sunset over mountains with dramatic clouds"

**Claude:**
```
Generating video with Higgsfield...

Prompt: "sunset over mountains with dramatic clouds"
Preset: cinematic_default
Duration: 5 seconds
Resolution: 1080p

This will use API credits. Proceed? [Y/n]
```

**User:** "Y"

**Claude:**
```
Submitted generation request...
Status: Processing (45%)...
Status: Processing (78%)...
Status: Complete!

Video URL: https://cdn.higgsfield.ai/generations/abc123.mp4
Duration: 5s | Resolution: 1080p | Credits used: 10
```

---

### Example 2: Image-to-Video

**User:** "Turn this product image into a rotating showcase video: https://example.com/product.jpg"

**Claude:**
```
Creating image-to-video generation...

Source: https://example.com/product.jpg
Motion: 360 product rotation with studio lighting
Duration: 8 seconds

This will use API credits. Proceed? [Y/n]
```

---

## Available Presets

| Preset | Description | Best For |
|--------|-------------|----------|
| `cinematic_default` | Film-quality, dramatic lighting | Trailers, mood pieces |
| `ugc_factory` | User-generated content style | Social media, TikTok |
| `commercial` | Clean, professional look | Ads, product videos |
| `documentary` | Natural, realistic style | Explainers, education |
| `anime` | Animated style | Creative content |

---

## References

- Higgsfield Cloud: https://cloud.higgsfield.ai/
- API Documentation: https://cloud.higgsfield.ai/docs
- Pricing: https://higgsfield.ai/pricing
