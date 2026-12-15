# Generate Workflow

**Trigger:** "generate video", "create video", "text to video", "image to video", "animate this"

## Voice Notification

```bash
curl -s -X POST http://localhost:8888/notify \
  -H "Content-Type: application/json" \
  -d '{"message": "Running the Generate workflow in the Seedance skill"}' \
  > /dev/null 2>&1 &
```

Running the **Generate** workflow in the **Seedance** skill...

## Step 1: Detect Mode

| User Says | Mode | Action |
|-----------|------|--------|
| "generate video", "text to video", prompt only | Text-to-Video | Use --prompt only |
| "animate this", "image to video", references an image | Image-to-Video | Use --image + --prompt |

## Step 2: Intent-to-Flag Mapping

### Mode Selection

| User Says | Flag | When to Use |
|-----------|------|-------------|
| Just a prompt, no image | (no --image flag) | Text-to-Video mode |
| References an image file | `--image <path>` | Image-to-Video mode |
| "ending frame", "end on this" | `--end-image <path>` | Optional end frame (I2V only) |

### Resolution

| User Says | Flag | Cost Impact |
|-----------|------|-------------|
| "fast", "draft", "preview" | `--resolution 480p` | Cheapest (~$0.10/min) |
| (default), "standard" | `--resolution 720p` | Standard (~$0.25/min) |
| "high res", "HD", "1080p", "cinematic" | `--resolution 1080p` | Premium (~$0.50/min) |

### Duration

| User Says | Flag | Notes |
|-----------|------|-------|
| "short", "quick clip" | `--duration 4` | Minimum |
| (default) | `--duration 5` | Default |
| "longer", specific seconds | `--duration 8` | Mid-range |
| "maximum", "long" | `--duration 12` | Maximum |

### Aspect Ratio

| User Says | Flag | Use Case |
|-----------|------|----------|
| "ultrawide", "cinematic" | `--aspect-ratio 21:9` | Film look |
| (default), "landscape", "wide" | `--aspect-ratio 16:9` | Standard widescreen |
| "standard" | `--aspect-ratio 4:3` | Classic |
| "square" | `--aspect-ratio 1:1` | Social media |
| "portrait" | `--aspect-ratio 3:4` | Portrait |
| "vertical", "mobile", "TikTok", "Reels" | `--aspect-ratio 9:16` | Mobile-first |

### Audio

| User Says | Flag | Default |
|-----------|------|---------|
| (default) | (audio ON by default) | Native audio generation |
| "no audio", "silent", "mute" | `--no-audio` | Disable audio |

### Camera

| User Says | Flag | Default |
|-----------|------|---------|
| (default) | (camera moves freely) | Dynamic camera |
| "fixed camera", "static shot", "locked" | `--camera-fixed` | Lock camera |

## Step 3: Construct and Execute

```bash
bun run ~/.claude/skills/Seedance/Tools/Generate.ts \
  [--image <path> if I2V] \
  --prompt "<user's description>" \
  --resolution <from mapping> \
  --duration <from mapping> \
  --aspect-ratio <from mapping> \
  [--no-audio if requested] \
  [--camera-fixed if requested] \
  --output ~/Downloads/<descriptive-name>.mp4
```

## Step 4: Present Result

After generation:

1. Open the video: `open ~/Downloads/<name>.mp4`
2. Report: file path, size, duration, resolution
3. If the user wants changes, re-run with adjusted flags

## Output Naming Convention

Use descriptive names based on content:
- `~/Downloads/samurai-fog-720p.mp4`
- `~/Downloads/ocean-sunset-1080p.mp4`
- `~/Downloads/animated-photo-portrait.mp4`

## Error Handling

| Error | Fix |
|-------|-----|
| "Missing FAL_KEY" | Add `FAL_KEY=your_key` to `~/.claude/.env` |
| Timeout / queue stuck | Retry — fal.ai queues can be slow for 1080p |
| "No video URL returned" | Check prompt for safety filter triggers |
