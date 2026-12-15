# ComfyUI Wan2.1 Video Generation Pipeline

End-to-end AI video generation automation using ComfyUI + Wan2.1 model. Supports text-to-video (T2V), image-to-video (I2V), audio-first workflow, and Real-ESRGAN upscaling.

## Features

- **Audio-First Workflow**: Generate narration audio first, then match video duration to audio length
- **T2V & I2V Support**: Text-to-video and image-to-video with automatic scene transition handling
- **Batch Rendering**: Render all shots with progress tracking and auto-retry
- **Audio-Video Synthesis**: Align and merge per-shot audio segments with video
- **AI Upscaling**: Real-ESRGAN x2 upscale from 480x832 to 1080x1920
- **CosyVoice3 TTS**: Emotion/speed/style control tags for narration
- **Jianying Draft Export**: Generate draft projects for Jianying (剪映) video editor

## Project Structure

```
├── scripts/
│   ├── auto_pipeline.py      # Full automated pipeline (Python)
│   ├── auto_pipeline.sh      # Full automated pipeline (Bash)
│   ├── workflow_generator.js # ComfyUI workflow JSON generator
│   ├── submit_workflow.js    # Submit workflow to ComfyUI API
│   ├── env_check.sh          # Environment validation
│   ├── validate_prompts.sh   # Prompt quality validation
│   ├── generate_audio.sh     # Edge-TTS audio generation
│   ├── generate_per_shot_audio.sh  # Per-shot audio generation
│   ├── merge_audio.sh        # Audio merging with ffmpeg
│   ├── merge_videos.sh       # Video concatenation
│   ├── align_by_audio.sh     # Audio-video alignment
│   ├── split_script.py       # Script parsing and shot splitting
│   ├── upscale_video.py      # Real-ESRGAN upscaling script
│   └── download_videos.py    # Download rendered videos from ComfyUI
├── templates/
│   └── characters.json       # Character prompt templates
├── run_video_gen.sh          # Main orchestration script
├── render_all_shots.sh       # Batch render all shots
├── wanvideo-comfyui-reference/  # WanVideo node reference docs
├── wanvideo-nodes-reference/    # ComfyUI WanVideo nodes reference
├── jianying-draft-creator/      # Jianying draft project generator
├── cosyvoice3-emotion-tags/     # CosyVoice3 TTS emotion tags guide
└── .env.example               # Configuration template
```

## Prerequisites

- **ComfyUI** with Wan2.1 models installed
- **Node.js** 18+ (for workflow_generator.js and submit_workflow.js)
- **Python** 3.11+ with ffmpeg, edge-tts
- **ffmpeg**, **jq**, **curl**, **sshpass**
- **Real-ESRGAN** on the ComfyUI machine (for upscaling)
- **GPU**: Tested on RTX 4060 8GB (using --lowvram mode)

## Quick Start

1. Copy `.env.example` to `.env` and fill in your configuration:
```bash
cp .env.example .env
# Edit .env with your actual values
```

2. Check your environment:
```bash
bash scripts/env_check.sh
```

3. Prepare your `script.json` (shot-by-shot script):
```json
{
  "title": "Video Title",
  "total_duration": 30,
  "shots": [
    {
      "shot": 1,
      "duration": 5,
      "video_prompt": "detailed scene description",
      "negative_prompt": "nsfw, low quality",
      "audio_text": "Narration text for this shot",
      "scene_type": "ancient_palace"
    }
  ]
}
```

4. Run the full pipeline:
```bash
bash run_video_gen.sh /path/to/project
```

5. Upscale to 1080p:
```bash
python scripts/upscale_video.py input.mp4 output_1080p.mp4
```

## Configuration

All sensitive configuration is managed via `.env` file (not tracked in git):

| Variable | Description |
|----------|-------------|
| `COMFYUI_HOST` | ComfyUI server IP address |
| `COMFYUI_PORT` | ComfyUI port (default: 8188) |
| `SSH_USER` | SSH username for remote operations |
| `SSH_PASS` | SSH password for remote operations |
| `TTS_HOST` | Remote TTS server IP (if applicable) |

## Key Technical Notes

- **WanVideo Nodes**: Must use WanVideo-specific nodes (WanVideoSamplerv2, WanVideoTextEncodeCached, VHS_VideoCombine), NOT generic KSampler/CLIPTextEncode
- **Audio-First**: Always generate audio before video to match durations
- **I2V Transitions**: Extract last frame of previous shot for scene continuity
- **Upscaling**: AI upscaling runs on the ComfyUI remote machine via SSH

## Performance

- Average render time: ~16.5 minutes per shot (RTX 4060, --lowvram)
- 29 shots took ~8 hours in testing
- Upscaling: ~2 minutes per video (Real-ESRGAN x2)

## License

MIT
