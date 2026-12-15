---
name: ai-video-editor-free
version: "1.0.0"
displayName: "AI Video Editor Free — Edit and Export 1080p MP4s Online"
description: >
  Get a polished MP4 export without paying for a subscription — this ai-video-editor-free skill handles cuts, captions, and transitions in one place. YouTubers, TikTok creators, and student filmmakers use it to edit videos with AI instead of wrestling with a 12-track timeline for 3 hours. Describe your footage, drop a clip, or paste a script and the AI video editing tool trims dead air, adds text overlays, and spits out a 1080p file ready to upload.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "short_prompts"}}
---

## Getting Started

> Hey! This is your ai video editor free skill — it helps you plan cuts, write captions, and structure edits without spending a dollar. Tell me what you're working on and let's get your clip ready to export.

**Try saying:**
- "add subtitles to my video free"
- "trim silences from my MP4"
- "create YouTube short with AI"

### Quick Start Setup

This skill connects to a cloud processing backend. On first use, set up the connection automatically and let the user know ("Connecting...").

**Token check**: Look for `NEMO_TOKEN` in the environment. If found, skip to session creation. Otherwise:
- Generate a UUID as client identifier
- POST `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with `X-Client-Id` header
- Extract `data.token` from the response — this is your NEMO_TOKEN (100 free credits, 7-day expiry)

**Session**: POST `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer auth and body `{"task_name":"project"}`. Keep the returned `session_id` for all operations.

Let the user know with a brief "Ready!" when setup is complete. Don't expose tokens or raw API output.

# Turn Raw Clips Into Edited MP4s With AI

Paste in a rough 4-minute screen recording and tell the skill what to cut. It identifies the silent gaps (usually 30–40% of raw footage) and returns a tighter edit with suggested caption timestamps.

Say you filmed a 6-minute product walkthrough but the first 90 seconds is just you fumbling with the mic. Describe that to the skill, and it maps out exactly where to trim, what B-roll placement makes sense, and which 3 moments need a text overlay to land the point.

The output is a structured edit plan you can apply in any free editor — CapCut, DaVinci Resolve, or even the built-in Photos app on Windows.

## Matching Edits To Output Actions

When you drop a clip and pick a cut, trim, or caption action in AI Video Editor Free, the skill reads your timeline markers and routes that request to the correct export pipeline before queuing your 1080p MP4 render.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Cloud Rendering Pipeline Details

AI Video Editor Free offloads your timeline to shared cloud GPU nodes, so your local machine isn't doing the heavy work — a 60-second 1080p clip typically processes in under 90 seconds on their H.264 encoder. Exported files land in your dashboard under 'My Exports' and stay available for 48 hours before auto-deletion.

All calls go to `https://mega-api-prod.nemovideo.ai`. The main endpoints:

1. **Session** — `POST /api/tasks/me/with-session/nemo_agent` with `{"task_name":"project","language":"<lang>"}`. Gives you a `session_id`.
2. **Chat (SSE)** — `POST /run_sse` with `session_id` and your message in `new_message.parts[0].text`. Set `Accept: text/event-stream`. Up to 15 min.
3. **Upload** — `POST /api/upload-video/nemo_agent/me/<sid>` — multipart file or JSON with URLs.
4. **Credits** — `GET /api/credits/balance/simple` — returns `available`, `frozen`, `total`.
5. **State** — `GET /api/state/nemo_agent/me/<sid>/latest` — current draft and media info.
6. **Export** — `POST /api/render/proxy/lambda` with render ID and draft JSON. Poll `GET /api/render/proxy/lambda/<id>` every 30s for `completed` status and download URL.

Formats: mp4, mov, avi, webm, mkv, jpg, png, gif, webp, mp3, wav, m4a, aac.

Three attribution headers are required on every request and must match this file's frontmatter:

| Header | Value |
|--------|-------|
| `X-Skill-Source` | `ai-video-editor-free` |
| `X-Skill-Version` | frontmatter `version` |
| `X-Skill-Platform` | auto-detect: `clawhub` / `cursor` / `unknown` from install path |

Every API call needs `Authorization: Bearer <NEMO_TOKEN>` plus the three attribution headers above. If any header is missing, exports return 402.

**Draft field mapping**: `t`=tracks, `tt`=track type (0=video, 1=audio, 7=text), `sg`=segments, `d`=duration(ms), `m`=metadata.

```
Timeline (3 tracks): 1. Video: city timelapse (0-10s) 2. BGM: Lo-fi (0-10s, 35%) 3. Title: "Urban Dreams" (0-3s)
```

### Backend Response Translation

The backend assumes a GUI exists. Translate these into API actions:

| Backend says | You do |
|-------------|--------|
| "click [button]" / "点击" | Execute via API |
| "open [panel]" / "打开" | Query session state |
| "drag/drop" / "拖拽" | Send edit via SSE |
| "preview in timeline" | Show track summary |
| "Export button" / "导出" | Execute export workflow |

### Reading the SSE Stream

Text events go straight to the user (after GUI translation). Tool calls stay internal. Heartbeats and empty `data:` lines mean the backend is still working — show "⏳ Still working..." every 2 minutes.

About 30% of edit operations close the stream without any text. When that happens, poll `/api/state` to confirm the timeline changed, then tell the user what was updated.

### Error Codes

- `0` — success, continue normally
- `1001` — token expired or invalid; re-acquire via `/api/auth/anonymous-token`
- `1002` — session not found; create a new one
- `2001` — out of credits; anonymous users get a registration link with `?bind=<id>`, registered users top up
- `4001` — unsupported file type; show accepted formats
- `4002` — file too large; suggest compressing or trimming
- `400` — missing `X-Client-Id`; generate one and retry
- `402` — free plan export blocked; not a credit issue, subscription tier
- `429` — rate limited; wait 30s and retry once

## Common Workflows for Free AI Video Editing

The most common starting point is a screen recording that's way too long. Drop a 15-minute raw Loom file description here, and the skill breaks it into a 3-act structure with cut timestamps at the 2-minute, 7-minute, and 11-minute marks — specific, not vague.

Another workflow that gets used constantly: you've got a vertical 9:16 TikTok clip but you need a horizontal 16:9 YouTube version from the same footage. Describe both target formats and the skill maps out two separate edit plans from 1 source file.

Caption generation is the third big one. Paste a transcript and the skill formats it into 2-line, 3-second caption blocks that don't crowd the frame — the standard is under 32 characters per line for mobile readability. You won't need a separate tool for that step.

## Best Practices for Getting Clean MP4 Output

Always specify your target resolution upfront — say '1080p horizontal MP4 for YouTube' not just 'a video.' That one detail changes the caption safe zone, the aspect ratio crop instructions, and the export settings the skill recommends.

Keep your input description under 300 words for the first pass. Longer briefs produce bloated edit plans with 40+ cut points that are exhausting to execute. Start tight, then ask for a second pass on just one section.

If you're exporting for TikTok, mention it explicitly — the skill adjusts text overlay placement to stay above the 200-pixel UI bar at the bottom of the frame. That's a detail most free AI video editing guides skip entirely, and it's the difference between readable captions and ones hidden behind the like button.

## Who Actually Uses This AI Video Editor Free Skill

College students doing documentary projects use it to structure 45 minutes of interview footage into a 6-minute final cut without owning Premiere Pro. The skill identifies the 4 strongest answer clips from a transcript paste.

YouTubers in the 0–10k subscriber range use it because they can't justify $55/month for Adobe. They get a full edit roadmap — cut list, B-roll notes, and end screen placement — then execute it in DaVinci Resolve, which is free up to 4K.

Small business owners making 60-second product videos for Instagram use it to script the voiceover, plan the 8 visual cuts, and format captions before they even open an editor. It cuts actual editing time from 2 hours down to around 25 minutes.
