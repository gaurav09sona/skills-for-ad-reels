---
name: claude-code-video-toolkit-setup
description: Setup and use the claude-code-video-toolkit on dev-vm for AI video production (SadTalker talking head, LTX-2 video gen, FLUX.2 image gen, Qwen3-TTS, ACE-Step music). Use when CJ asks to make AI-animated talking head videos, test SadTalker with Lyra's image, or use the toolkit's cloud GPU tools.
tags: [video, sadtalker, modal, lyra, youtube]
---

# claude-code-video-toolkit on dev-vm

## Location & State (as of June 2025)

- **Repo:** `/opt/claude-code-video-toolkit` on `dev-vm` (azureuser@172.188.114.246, key: `~/.ssh/dev-vm_key.pem`)
- **venv:** `/opt/claude-code-video-toolkit/venv/` — already created and pip dependencies installed
- **Modal:** NOT yet configured — needs `modal token set` before any cloud GPU tools work
- **Status:** Clone + Python deps done. Blocked on Modal token.

## SSH to dev-vm

```bash
ssh -i ~/.ssh/dev-vm_key.pem -o StrictHostKeyChecking=no azureuser@172.188.114.246
```

## What's Installed

```bash
cd /opt/claude-code-video-toolkit
# Python venv with: moviepy, elevenlabs, boto3, matplotlib, pydantic, modal, etc.
source venv/bin/activate
```

## CRITICAL: Self-Review Before Shipping

CJ's explicit correction: **always check your own output before sending**. Specifically for videos:
- Watch the video yourself (use `vision_analyze` on frames, or `ffprobe` to verify streams)
- Check that AI images were actually generated — not just PIL color blocks
- Verify audio sync, subtitle rendering, and watermark placement
- If output is "PPT-level" (static color blocks + text), do NOT ship it — rebuild with FLUX

**CJ standard:** "你自己有檢查過嗎？" — if you wouldn't be proud to show it, don't send it.

---

## FLUX + Ken Burns Pipeline (Recommended — Higher Quality)

For educational YouTube Shorts using AI-generated visuals. Uses piAPI (FLUX.1-dev) — no Modal needed.

**Stack:**
- `piAPI` (key in memory) → FLUX.1-dev generates 576×1024 photorealistic scene images
- `edge-tts` → TTS narration
- `ffmpeg zoompan` → Ken Burns motion on each FLUX image
- `ffmpeg subtitles` → burned-in Chinese captions from .srt
- `drawtext` → sowork.ai watermark bar

**Workflow:**

### Step 1: Generate FLUX images (all scenes in parallel)
```python
# piAPI endpoint
POST https://api.piapi.ai/api/v1/task
headers: {"x-api-key": PIAPI_KEY}
payload: {
  "model": "Qubico/flux1-dev",
  "task_type": "txt2img",
  "input": {
    "prompt": "...",
    "negative_prompt": "blurry, watermark, text, logo, ugly, distorted, cartoon",
    "width": 576, "height": 1024,
    "guidance_scale": 7.5, "steps": 25
  }
}
# Poll GET /api/v1/task/{task_id} until status=="completed"
# Download data.output.image_url → local .png
```

**Pitfall:** Submit all 7 scene tasks first in a loop, then poll all task_ids. Don't wait serially — parallel submission saves ~5 min.

**Pitfall:** Images download to local machine but ffmpeg runs on dev-vm — must `scp` all images to dev-vm with exact filenames (`scene_01.png` → `/tmp/scene_01.png`) before running ffmpeg.

### Step 2: Generate narration audio (edge-tts)
```python
import edge_tts, asyncio
comm = edge_tts.Communicate(text, voice="zh-TW-HsiaoChenNeural", rate="+5%")
await comm.save("/tmp/ep1v2/vo_01.mp3")
```
Get actual audio duration with ffprobe — use it for clip duration, not hardcoded values.

### Step 3: Ken Burns per scene (ffmpeg zoompan)
```bash
# PUSH IN (zoom in slowly)
vf="scale=8000:-1,zoompan=z='min(zoom+0.0003,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s=1080x1920:fps=30"

# PULL OUT (zoom out slowly)  
vf="scale=8000:-1,zoompan=z='if(eq(on,1),1.1,max(zoom-0.0003,1.0))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s=1080x1920:fps=30"

# PAN RIGHT
vf="scale=8000:-1,zoompan=z='1.05':x='min(iw*(zoom-1),x+2)':y='ih/2-(ih/zoom/2)':d={FRAMES}:s=1080x1920:fps=30"

# FRAMES = int(duration_seconds * 30)
# scale=8000:-1 is required — zoompan needs source larger than output
```

### Step 4: Build SRT subtitle file
Split VO text at Chinese punctuation (，。！？) into chunks of ~10+ chars each. Each chunk = one subtitle entry with proportional timing.

### Step 5: Burn subtitles + brand watermark
```bash
ffmpeg -y -i raw_video.mp4 -i narration.mp3 \
  -map 0:v -map 1:a \
  -vf "subtitles=sub_01.srt:force_style='FontSize=52,PrimaryColour=&HFFFFFF,OutlineColour=&H001E78FF,BorderStyle=1,Outline=3,Alignment=2,MarginV=80',\
       drawtext=text='AI行銷解碼 · sowork.ai':fontcolor=white:fontsize=26:x=(w-text_w)/2:y=55:box=1:boxcolor=0xFF6B1A@0.9:boxborderw=10" \
  -c:v libx264 -c:a aac -t {DURATION} clip_01.mp4
```

### Step 6: Concat all clips
```bash
# Use -c copy for fast concat (streams are already encoded)
cat > concat.txt << EOF
file '/tmp/ep1v2/clip_01.mp4'
...
EOF
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy final.mp4
```

**Pitfall:** Final concat with `-c:v libx264` re-encodes all clips — can timeout on dev-vm for 7+ clips. Use `-c copy` instead (streams are already H.264).

**Pitfall:** `pip3 install edge-tts Pillow requests` on dev-vm Ubuntu requires `--break-system-packages` flag. Binary installs to `~/.local/bin` — use `PATH=/home/azureuser/.local/bin:$PATH python3 script.py`.

## Lightweight Shorts Pipeline (No Modal Required)

Modal is needed for GPU tools (SadTalker, LTX-2, FLUX). But for **text-based educational Shorts** (slide-based + TTS narration), you can produce 9:16 MP4s on dev-vm with zero Modal:

```bash
pip3 install edge-tts Pillow requests --break-system-packages
# ffmpeg is already on dev-vm at /usr/bin/ffmpeg
# font: /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
```

**Stack:**
- `edge-tts` → TTS narration (voice: `zh-TW-HsiaoChenNeural` for Mandarin)
- `Pillow` → generate 1080×1920 slide cards (PIL ImageDraw)
- `ffmpeg` → concat slides + merge audio → final .mp4

**Output spec:** 1080×1920 (9:16 Shorts), typically 60–90s, ~1 MB per video

**Workflow pattern:**
1. Define `SLIDES` list — each slide has title, subtitle, bg_color (RGB), accent (RGB), duration (seconds)
2. `edge-tts.Communicate(script, voice=...).save(mp3)` for narration
3. `ffprobe` to get audio duration
4. PIL renders each slide → individual ffmpeg clips → `concat` → merge with audio
5. Use `-stream_loop -1` on video so it loops if audio is longer than total slide duration

**Pitfall:** `edge-tts` binary installs to `~/.local/bin` — must use `PATH=/home/azureuser/.local/bin:$PATH python3 script.py` or call via `python3 -c "import edge_tts; ..."` directly in script (asyncio).

See `references/sowork-shorts-ep1.md` for the full working script, approved episode topic pipeline (EP.1–5), slide design system, and ffmpeg assembly commands from the June 2026 sowork.ai channel launch session.

See `references/ai-video-quality-standards-2026.md` for the full AI video tool tier list (Veo3/Kling/FLUX rankings), professional vs. amateur quality checklist, FLUX prompt structure for dark tech style, Ken Burns ffmpeg parameters, Chinese subtitle style specs, and piAPI endpoint details.

## Cloud GPU Tools Available

| Tool | Backend | What it does | Cost |
|------|---------|--------------|------|
| `sadtalker.py` | Modal or RunPod | Portrait image + audio → talking head video | ~$0.10 |
| `flux2.py` | Modal | Text/image → AI image | ~$0.02 |
| `ltx2.py` | Modal | Text/image → short video clip | ~$0.23 |
| `qwen3_tts.py` | Modal | Text → speech (9 voices) | ~$0.01 |
| `music_gen.py` | Modal/ACE-Step | Text → background music | free/~$0.05 |
| `image_edit.py` | Modal | AI image editing/style transfer | ~$0.02 |
| `dewatermark.py` | Modal | Remove video watermarks | ~$0.10 |

## Setting Up Modal (REQUIRED before GPU tools work)

1. CJ goes to https://modal.com/ → sign in with GitHub
2. Go to https://modal.com/settings → API Tokens → Create new token
3. Get two values: token ID (`ak-xxx`) and token secret (`as-xxx`)
4. On dev-vm:
```bash
cd /opt/claude-code-video-toolkit
source venv/bin/activate
modal token set --token-id ak-xxx --token-secret as-xxx
```
5. Deploy SadTalker:
```bash
modal deploy docker/modal-sadtalker/app.py
# Prints MODAL_SADTALKER_ENDPOINT_URL — save to .env
```
6. Add to `.env`:
```
MODAL_SADTALKER_ENDPOINT_URL=https://yourname--video-toolkit-sadtalker-....modal.run
```

## Running SadTalker

```bash
cd /opt/claude-code-video-toolkit
source venv/bin/activate

# Basic usage
python tools/sadtalker.py --image /path/to/portrait.png --audio /path/to/voice.mp3 --output talking.mp4

# Higher quality (512px)
python tools/sadtalker.py --image portrait.png --audio voice.mp3 --size 512 --output talking.mp4

# Still mode (less head movement)
python tools/sadtalker.py --image portrait.png --audio voice.mp3 --still --output talking.mp4
```

## Lyra Use Case

SadTalker = Lyra 靜態圖片 + 旁白音訊 → 說話頭像影片。
- Lyra 圖片位置: check `/opt/sowork-ai-v2` or Slack history for Lyra character images
- Audio: can generate with `qwen3_tts.py` or use existing MP3 from Lyra Plays pipeline

## Remotion (React-based video)

```bash
cd /opt/claude-code-video-toolkit
npm install   # if not done yet — Node.js 20 already on dev-vm
# Then use templates in templates/ with /video command workflow
```

## Key Facts

- SadTalker model cold start: ~45-60s (first call per session)
- Audio >45s is auto-chunked to prevent drift
- GFPGAN face enhancement included (improves quality)
- toolkit also has /setup, /video slash commands — these need Claude Code CLI (`claude` binary), not Hermes
- The `.claude/` directory has skills/commands for Claude Code, not compatible with Hermes directly
- Python tools (sadtalker, flux2, ltx2, etc.) are standalone CLIs — Hermes can call them via `terminal()`
