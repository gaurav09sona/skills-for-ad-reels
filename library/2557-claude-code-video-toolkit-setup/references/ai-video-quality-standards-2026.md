# AI Video Quality Standards — June 2026 Research

Source: Comprehensive research from Synthesia, HeyGen, Kling.ai, Remotion, digitalsamba/claude-code-video-toolkit

## AI Video Generation Tool Tier List (June 2026)

| Rank | Tool | Best For | Max Res | Max Clip | Audio |
|------|------|----------|---------|----------|-------|
| 1 | **Veo 3** (Google) | Cinematic realism | 4K | 6-8s | ✅ Native |
| 2 | **Seedance 2** (ByteDance) | Cinema motion dynamics | 720p | 15s | ✅ Native |
| 3 | **Kling 3.0** | Controllable, production-ready | 4K | 15s | ✅ |
| 4 | **Runway Gen-4.5** | Camera motion, creative tools | 720p | 10-12s | ❌ |
| 5 | **Luma Ray3** | Atmospheric, artistic | 4K (upscale) | 5-10s | ❌ |
| 6 | **Grok Imagine** | Creative/emotional mood | 720p | 15s | ✅ |
| 7 | **Wan 2.6** | Unrestricted prompts (cheap) | 1080p | 5-15s | ✅ |
| 8 | **Pika 2.5** | Viral/social sandbox | 480p free | 5-10s | ❌ |

**For sowork.ai educational Shorts:** Kling 3.0 (image-to-video) is the best accessible option for keyframe-to-motion workflow. FLUX.1-dev via piAPI for keyframe image generation.

## Remotion / claude-code-video-toolkit Architecture

The digitalsamba toolkit uses **Remotion** (React → MP4) for programmatic video, NOT AI video gen for layout:
- Videos coded as React TypeScript components, frame-accurate
- AI generates: B-roll footage, background images, talking heads (SadTalker), music (ACE-Step)
- Remotion handles: layout, typography, transitions, timing, captions
- Transition effects: `glitch()`, `rgbSplit()`, `zoomBlur()`, `lightLeak()`, `clockWipe()`, `pixelate()`

This is production-grade but requires Node.js + Modal GPU setup.

## Professional vs. Amateur AI Video — Concrete Differences

### ✅ Professional
- Teal-orange cinematic color grading
- Shallow depth of field (blur background)
- Volumetric lighting / god rays in AI prompts
- Motion blur during camera moves
- Consistent brand palette all scenes
- Ken Burns on every static image
- Animated captions synced to speech
- VO + music bed + SFX (3 audio layers)
- Vignette overlay for cinematic feel
- Scene transitions (not hard cuts)
- 30fps

### ❌ Amateur
- Generic purple gradient on white
- Default Inter/Arial system fonts
- PIL-generated color block slides
- No motion (or only zoom, no variety)
- Uniform centered layouts
- AI-rendered text in images (always blurry/wrong)
- No captions
- No SFX layer
- No scene transitions
- "AI slop" look from identical prompt style

## FLUX Image Prompt Structure for Dark Tech Style

```
Cinematic photorealistic [SUBJECT], dark tech [SETTING], 
[LIGHTING: neon orange rim light / soft blue holographic glow / dramatic side light],
[COMPOSITION: shallow depth of field / bokeh background / 45-degree angle],
[STYLE: Bloomberg documentary aesthetic / 8K / moody dramatic professional],
[AVOID: watermark, text overlay, logo, blurry, cartoon, anime]
```

## Ken Burns ffmpeg Parameters

```bash
# Must scale image LARGER than output first (scale=8000:-1)
# d = total_frames = duration_seconds × fps (30)

# Push In:  zoom 1.0 → 1.1
zoompan=z='min(zoom+0.0003,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s=1080x1920:fps=30

# Pull Out: zoom 1.1 → 1.0
zoompan=z='if(eq(on,1),1.1,max(zoom-0.0003,1.0))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s=1080x1920:fps=30

# Pan Right: fixed zoom, drift x
zoompan=z='1.05':x='min(iw*(zoom-1),x+2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s=1080x1920:fps=30
```

## Chinese Subtitle Style for Shorts

```
FontSize=52
PrimaryColour=&HFFFFFF  (white text)
OutlineColour=&H001E78FF (blue outline — visible on dark AND light backgrounds)
BorderStyle=1, Outline=3
Alignment=2 (bottom center)
MarginV=80 (pixels from bottom)
```

Split VO text at Chinese punctuation (，。！？、) into subtitle chunks of ≥10 chars each.
Use proportional timing: each chunk duration = total_audio_duration / num_chunks.

## piAPI FLUX.1-dev Endpoint

```
POST https://api.piapi.ai/api/v1/task
GET  https://api.piapi.ai/api/v1/task/{task_id}

Model: "Qubico/flux1-dev"
Task type: "txt2img"
Size for Shorts: width=576, height=1024
Good settings: guidance_scale=7.5, steps=25
Poll until status=="completed", then download data.output.image_url
```

Costs ~0.15 piAPI points per image. 7 scenes ≈ ~1 point total.
