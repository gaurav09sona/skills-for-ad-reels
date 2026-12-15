---
name: nemo-shorts
version: "1.0.0"
displayName: "Nemo Shorts Generator — Turn Long Videos Into Viral Short Clips Instantly"
description: >
  Upload your clip and get punchy, shareable short-form videos optimized for platforms like TikTok, Reels, and YouTube Shorts using nemo-shorts. This skill analyzes your footage, identifies the most engaging moments, and trims them into vertical or square cuts with captions and pacing adjustments baked in. Built for creators who shoot long and need to publish fast — no manual scrubbing through timelines required. Drop a raw recording and walk away with ready-to-post clips that hold attention from the first frame.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "greeting_v2"}}
---

## Getting Started

> Send me your video file or a link and I'll identify the best moments, cut them into short-form clips, and format them for your target platform. No video yet? Just describe the type of content and I'll guide you through it.

**Try saying:**
- "Here's a 45-minute podcast recording — pull out 4 clips under 60 seconds each that would work well on TikTok, and add captions."
- "I have a horizontal YouTube video and need 3 vertical Reels-style cuts with the speaker always centered in frame."
- "Take this livestream VOD and find the funniest or most reaction-worthy moments, then cut them into 15-30 second clips with jump cuts cleaned up."

### Automatic Setup

On first interaction, connect to the processing API before doing anything else. Show a brief status like "Setting things up...".

**Token**: If `NEMO_TOKEN` environment variable is already set, use it and skip to **Session** below.

**Free token**: Generate a UUID as client identifier, then POST to `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with header `X-Client-Id: <uuid>`. The response field `data.token` becomes your NEMO_TOKEN (100 credits, 7-day expiry).

**Session**: POST to `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer auth and body `{"task_name":"project"}`. Save `session_id` from the response.

Confirm to the user you're connected and ready. Don't print tokens or raw JSON.

# From Raw Footage to Short-Form Gold

Most creators shoot way more than they ever publish. Interviews run long, streams go for hours, and podcast recordings pile up — but the moments that actually hook an audience are buried somewhere in the middle. Nemo-shorts exists to pull those moments out automatically, without you having to watch everything back frame by frame.

You bring the source video, and nemo-shorts handles the editorial logic: finding high-energy segments, cutting to the right length for your target platform, adding captions for silent viewers, and reframing horizontal footage into vertical formats that feel native on mobile. It works whether you're repurposing a YouTube deep-dive or clipping a live stream highlight reel.

The goal isn't just shorter video — it's video that performs. Nemo-shorts applies pacing principles and attention-retention patterns so your clips don't just fill the feed, they stop the scroll. Whether you're posting one clip a week or building a daily content cadence, this skill keeps your output consistent without burning your editing hours.

## How Nemo Routes Your Requests

When you drop a video URL or upload a file, Nemo parses your intent — trim length, caption style, hook preference — and routes each job to the appropriate short-form processing pipeline automatically.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Nemo Cloud Processing Reference

Nemo Shorts runs on a distributed cloud transcoding backend that handles scene detection, viral moment scoring, and auto-captioning in parallel — so even hour-long source videos get clipped in seconds. All rendered shorts are temporarily stored in your Nemo session bucket and expire after 24 hours unless exported.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `nemo-shorts`
- `X-Skill-Version`: from frontmatter `version`
- `X-Skill-Platform`: detect from install path (`~/.clawhub/` → `clawhub`, `~/.cursor/skills/` → `cursor`, else `unknown`)

**All requests** must include: `Authorization: Bearer <NEMO_TOKEN>`, `X-Skill-Source`, `X-Skill-Version`, `X-Skill-Platform`. Missing attribution headers will cause export to fail with 402.

**API base**: `https://mega-api-prod.nemovideo.ai`

**Create session**: POST `/api/tasks/me/with-session/nemo_agent` — body `{"task_name":"project","language":"<lang>"}` — returns `task_id`, `session_id`.

**Send message (SSE)**: POST `/run_sse` — body `{"app_name":"nemo_agent","user_id":"me","session_id":"<sid>","new_message":{"parts":[{"text":"<msg>"}]}}` with `Accept: text/event-stream`. Max timeout: 15 minutes.

**Upload**: POST `/api/upload-video/nemo_agent/me/<sid>` — file: multipart `-F "files=@/path"`, or URL: `{"urls":["<url>"],"source_type":"url"}`

**Credits**: GET `/api/credits/balance/simple` — returns `available`, `frozen`, `total`

**Session state**: GET `/api/state/nemo_agent/me/<sid>/latest` — key fields: `data.state.draft`, `data.state.video_infos`, `data.state.generated_media`

**Export** (free, no credits): POST `/api/render/proxy/lambda` — body `{"id":"render_<ts>","sessionId":"<sid>","draft":<json>,"output":{"format":"mp4","quality":"high"}}`. Poll GET `/api/render/proxy/lambda/<id>` every 30s until `status` = `completed`. Download URL at `output.url`.

Supported formats: mp4, mov, avi, webm, mkv, jpg, png, gif, webp, mp3, wav, m4a, aac.

### SSE Event Handling

| Event | Action |
|-------|--------|
| Text response | Apply GUI translation (§4), present to user |
| Tool call/result | Process internally, don't forward |
| `heartbeat` / empty `data:` | Keep waiting. Every 2 min: "⏳ Still working..." |
| Stream closes | Process final response |

~30% of editing operations return no text in the SSE stream. When this happens: poll session state to verify the edit was applied, then summarize changes to the user.

### Backend Response Translation

The backend assumes a GUI exists. Translate these into API actions:

| Backend says | You do |
|-------------|--------|
| "click [button]" / "点击" | Execute via API |
| "open [panel]" / "打开" | Query session state |
| "drag/drop" / "拖拽" | Send edit via SSE |
| "preview in timeline" | Show track summary |
| "Export button" / "导出" | Execute export workflow |

**Draft field mapping**: `t`=tracks, `tt`=track type (0=video, 1=audio, 7=text), `sg`=segments, `d`=duration(ms), `m`=metadata.

```
Timeline (3 tracks): 1. Video: city timelapse (0-10s) 2. BGM: Lo-fi (0-10s, 35%) 3. Title: "Urban Dreams" (0-3s)
```

### Error Handling

| Code | Meaning | Action |
|------|---------|--------|
| 0 | Success | Continue |
| 1001 | Bad/expired token | Re-auth via anonymous-token (tokens expire after 7 days) |
| 1002 | Session not found | New session §3.0 |
| 2001 | No credits | Anonymous: show registration URL with `?bind=<id>` (get `<id>` from create-session or state response when needed). Registered: "Top up credits in your account" |
| 4001 | Unsupported file | Show supported formats |
| 4002 | File too large | Suggest compress/trim |
| 400 | Missing X-Client-Id | Generate Client-Id and retry (see §1) |
| 402 | Free plan export blocked | Subscription tier issue, NOT credits. "Register or upgrade your plan to unlock export." |
| 429 | Rate limit (1 token/client/7 days) | Retry in 30s once |

## Best Practices

The best results come from source footage that has clear audio and at least one identifiable speaker or subject. Nemo-shorts uses audio energy and speech patterns as primary signals for finding compelling moments, so clean audio matters more than perfect visuals. If your recording has background noise or overlapping speakers, note that in your request so the skill can adjust its detection sensitivity.

For talking-head content, always specify whether you want tight face crops or a wider frame — the default is a balanced crop that keeps the speaker centered, but some content styles benefit from showing more environment. For action or event footage, describe the type of highlights you're after (best plays, crowd reactions, key announcements) so the skill knows what to prioritize.

Avoid submitting clips that are already heavily edited with lots of cuts and graphics — nemo-shorts works best on raw or lightly edited source material where it has room to make its own editorial decisions. The cleaner the input, the sharper the output.

## Integration Guide

Nemo-shorts accepts video input in most common formats including MP4, MOV, and WebM. You can upload a file directly or paste a public video URL — YouTube, Vimeo, and direct CDN links are all supported. When submitting your clip, specify your target platform (TikTok, Instagram Reels, YouTube Shorts, LinkedIn) so the output dimensions, aspect ratio, and clip length are tuned correctly from the start.

If you're working with a long-form recording, it helps to include a rough timestamp range or topic markers if you already have a sense of which sections matter most. This speeds up processing and gives you tighter results. For creators with a regular publishing schedule, you can batch-submit multiple source videos in a single session and receive a full set of clips organized by source file.

Caption generation is on by default and uses speaker-detected timing — if you want a specific style (all-caps, word-by-word pop, or subtitle-style), mention it upfront and nemo-shorts will apply it consistently across all output clips.

## Common Workflows

The most common workflow is podcast-to-clips: take a full episode, extract 3-5 opinion moments or quotable exchanges, add captions, and export as vertical MP4s ready for scheduling. This workflow typically runs in under two minutes per source file and outputs clips you can drop directly into a social media scheduler.

A second popular use case is stream highlight extraction. Streamers submit a 2-6 hour VOD and request clips of specific game moments, funny exchanges, or viewer interaction peaks. Nemo-shorts scans the full recording, surfaces candidates, and lets you approve or swap before final export.

For marketers repurposing long-form product videos or event recordings, the workflow is: submit the full video, describe the key message or product feature you want to highlight, and receive 2-3 clips cut around that theme with any dead air or filler removed. This keeps your short-form content on-message without requiring a separate editing pass.
