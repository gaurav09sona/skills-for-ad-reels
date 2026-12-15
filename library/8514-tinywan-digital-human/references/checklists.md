# Tinywan Digital Human Production Checklists

## Directory Layout

```text
project/
├── inputs/
│   ├── portrait.jpg
│   ├── voice-source.mp3
│   └── script.md
├── work/
│   ├── voiceover-full.mp3
│   ├── preview-15s.mp3
│   └── job-state.json
└── outputs/
    ├── preview-15s.mp4
    ├── preview-16x9.mp4   (optional ffmpeg composite)
    └── final.mp4
```

## State Template

```json
{
  "project": "digital-human-demo",
  "created_at": "YYYY-MM-DD",
  "minimax": {
    "endpoint": "https://api.minimaxi.com",
    "source_file_id": "redacted",
    "voice_id": "brand_person_yyyymmdd",
    "tts_model": "speech-2.8-hd",
    "full_audio": "work/voiceover-full.mp3",
    "preview_audio": "work/preview-15s.mp3"
  },
  "dashscope": {
    "image_url": "redacted",
    "audio_url": "redacted",
    "ratio": "3:4",
    "face_bbox": null,
    "ext_bbox": null,
    "style_level": "normal",
    "preview_task_id": "redacted",
    "final_task_id": null
  },
  "status": {
    "preview": "not_started",
    "approved_by_user": false,
    "final": "not_started"
  },
  "outputs": {
    "preview_video": "outputs/preview-15s.mp4",
    "final_video": null
  }
}
```

Never store full API keys, Authorization headers, or signed temporary URLs in this file.

## Preview Review Checklist

- Voice sounds like the intended speaker.
- Chinese mouth shape follows the audio naturally.
- Face shape, teeth, lips, and jaw do not warp.
- Blinking, nodding, and shoulder movement look natural.
- Portrait framing fits the target platform (3:4 vertical, 1:1 square, or ffmpeg-composed 16:9).
- Audio speed is not too fast for lip sync.
- There are no clipped words at the start or end.

## Reusable Prompt: Preview Only

```text
Use $tinywan-digital-human to make only a preview.

Inputs:
- Script: inputs/script.md
- Portrait: inputs/portrait.jpg
- Voice sample: inputs/voice-source.mp3
- MiniMax key: MINIMAX_API_KEY (国内版 api.minimaxi.com)
- DashScope key: DASHSCOPE_API_KEY (华北2 北京)

Requirements:
- Validate assets before API calls; image and audio must be public URLs for EMO.
- Clone voice on MiniMaxi (include model param), generate work/voiceover-full.mp3 and work/preview-15s.mp3.
- Run emo-detect-v1 then emo-v1; download to outputs/preview-15s.mp4.
- Record IDs and status in work/job-state.json.
- Stop after preview and wait for my approval.
- Do not reveal full keys or signed URLs.
```

## Reusable Prompt: Final After Approval

```text
Use $tinywan-digital-human to continue from work/job-state.json.

The preview is approved. Generate the final version.

Requirements:
- Reuse existing voice_id, face_bbox, ext_bbox, and public URLs when unchanged.
- Do not reclone the voice unless required.
- Submit the final emo-v1 job, poll by task_id, download to outputs/final.mp4.
- Decode-check the full MP4.
- Update work/job-state.json.
```

## Reusable Prompt: Batch Previews

```text
Use $tinywan-digital-human for batch preview production.

Inputs:
- Scripts: inputs/scripts/*.md
- Portrait: inputs/portrait.jpg
- Voice sample: inputs/voice-source.mp3

Requirements:
- Create one independent state record per script.
- Generate previews only (EMO runs one task at a time; queue the rest).
- Put preview videos in outputs/previews/.
- Create outputs/preview-review.md with paths, durations, task IDs, and review notes.
- Do not generate full videos until I approve specific previews.
```
