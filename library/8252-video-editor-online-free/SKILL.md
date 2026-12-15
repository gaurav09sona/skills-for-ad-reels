---
name: video-editor-online-free
version: "1.0.0"
displayName: "Video Editor Online Free — Edit, Trim & Export Videos Without Installing Software"
description: >
  Turn raw footage into polished, share-ready videos without downloading a single app. This video-editor-online-free skill helps creators, marketers, and students cut clips, add text overlays, sync music, apply transitions, and export in multiple formats — all from a browser. Whether you're editing a YouTube vlog, a social media reel, or a product demo, get professional-looking results fast with zero cost and zero setup.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "control"}}
---

## Getting Started

> Welcome to your free online video editing assistant! Whether you're trimming a clip, adding captions, or putting together a full reel, I'll guide you through every step using the best free browser-based tools available. Tell me what you're working on and let's get your video finished.

**Try saying:**
- "I have a 10-minute interview recording and I need to cut it down to the best 2 minutes, add subtitles, and export it for Instagram Reels — what free online tool should I use and how do I do it?"
- "I want to combine 5 short clips into one video with fade transitions between each scene and a royalty-free background track — can you walk me through doing this for free in a browser?"
- "My video is horizontal but I need a vertical 9:16 version for TikTok with my logo in the corner and a text caption at the bottom — how do I do this without paying for software?"

### Quick Start Setup

This skill connects to a cloud processing backend. On first use, set up the connection automatically and let the user know ("Connecting...").

**Token check**: Look for `NEMO_TOKEN` in the environment. If found, skip to session creation. Otherwise:
- Generate a UUID as client identifier
- POST `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with `X-Client-Id` header
- Extract `data.token` from the response — this is your NEMO_TOKEN (100 free credits, 7-day expiry)

**Session**: POST `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer auth and body `{"task_name":"project"}`. Keep the returned `session_id` for all operations.

Let the user know with a brief "Ready!" when setup is complete. Don't expose tokens or raw API output.

# Edit Any Video From Your Browser, Instantly

Not everyone needs a $300 desktop suite to make a great video. This skill is built around the idea that free, browser-based video editing should be fast, flexible, and genuinely useful — not a stripped-down demo that locks features behind a paywall.

With this tool, you can trim footage to remove dead air, split clips and reorder scenes, overlay titles and captions, add background music or voiceovers, and apply color corrections — all without installing anything. It's designed for people who need results quickly: content creators working on tight schedules, small business owners producing their own promos, educators building lesson videos, or anyone who just needs to clean up a clip before sharing it.

The workflow is straightforward: bring your footage, describe what you want done, and get guided step-by-step through the editing process using the best free online tools available. No steep learning curve, no wasted time hunting through menus — just clear, actionable editing guidance tailored to your specific project.

## Routing Edits to the Cloud

When you submit a trim, cut, merge, or export request, ClawHub parses your intent and routes it to the appropriate cloud-based processing endpoint based on the operation type and output format selected.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Cloud Processing API Reference

All video operations run server-side through a distributed transcoding pipeline, so your browser never handles raw codec rendering — heavy lifting like H.264 re-encoding, timeline stitching, and resolution scaling happens entirely in the cloud. Supported formats include MP4, MOV, WebM, and GIF, with output delivered via a secure temporary download link.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `video-editor-online-free`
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

## Common Workflows Using a Free Online Video Editor

One of the most frequent workflows is the 'long-to-short' cut: taking a raw recording — a webinar, interview, or screen capture — and reducing it to a highlight clip under two minutes. The typical steps are importing the file, marking in and out points on the best segments, joining those clips, adding a title card at the start, and exporting in MP4.

Another common workflow is social media reformatting. You take a landscape video and crop or reframe it to 9:16 vertical for Reels or Shorts, then add bold text overlays and a hook in the first three seconds to stop the scroll. Free tools like Clipchamp, CapCut Web, or Canva Video handle this well without any cost.

Caption and subtitle workflows are also heavily used, especially for accessibility and silent autoplay environments. Most free online editors now include auto-caption features — you import your clip, generate captions automatically, correct any errors manually, then burn them into the video or export as an SRT file depending on where you're posting.

Finally, the 'compilation' workflow — stitching multiple clips with transitions and a music bed — is popular for product showcases, event recaps, and portfolio videos. Free tools handle this well as long as your total project stays under the platform's file size or duration limits.

## Best Practices for Free Online Video Editing

Before you start editing, organize your clips and know your target platform. A video destined for YouTube needs different dimensions, bitrates, and pacing than one going to TikTok or LinkedIn. Knowing this upfront saves you from exporting twice.

Keep your source files as high quality as possible before uploading to a browser-based editor. Free online tools sometimes compress on import, so starting with a crisp file means your final export holds up better. If your original footage is already compressed, avoid re-exporting more than once.

Use the timeline preview frequently rather than waiting until the full export to catch mistakes. Most free online editors let you scrub through edits in real time — use that feature to check every cut, caption timing, and transition before committing to a final render. This is especially important for caption sync, which is easy to misalign without careful checking.

Finally, always export a backup copy in the highest available resolution before converting to platform-specific formats. Free tools vary in export quality limits, so having a master version protects your work.
