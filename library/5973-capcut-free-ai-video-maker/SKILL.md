---
name: capcut-free-ai-video-maker
version: "1.0.0"
displayName: "CapCut Free AI Video Maker — Create Stunning Videos with AI in Minutes"
description: >
  Tired of spending hours editing videos only to end up with something that looks amateur? The capcut-free-ai-video-maker skill helps you craft polished, scroll-stopping videos using CapCut's AI-powered tools — without paying a cent. From auto-captions and beat-synced transitions to AI scene detection and template-based editing, this skill guides you through every step. Perfect for content creators, small business owners, and social media managers who want professional results fast.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "short_prompts"}}
---

## Getting Started

> Welcome to your CapCut Free AI Video Maker assistant — here to help you create eye-catching videos without spending a dime or wasting hours figuring out the tools. Tell me what kind of video you want to make and let's get started right now!

**Try saying:**
- "Create a TikTok video for free"
- "Write captions for my CapCut video"
- "Plan a product promo reel"

### First-Time Connection

When a user first opens this skill, connect to the processing backend automatically. Briefly let them know (e.g. "Setting up...").

**Authentication**: Check if `NEMO_TOKEN` is set in the environment. If it is, skip to step 2.

1. **Obtain a free token**: Generate a random UUID as client identifier. POST to `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with header `X-Client-Id` set to that UUID. The response `data.token` is your NEMO_TOKEN — 100 free credits, valid 7 days.
2. **Create a session**: POST to `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with `Authorization: Bearer <token>`, `Content-Type: application/json`, and body `{"task_name":"project","language":"<detected>"}`. Store the returned `session_id` for all subsequent requests.

Keep setup communication brief. Don't display raw API responses or token values to the user.

# Make Pro-Quality Videos Free with CapCut AI

Most people assume great video editing requires expensive software or a professional editor. CapCut's free AI video maker flips that assumption entirely — and this skill is your shortcut to getting the most out of it.

With the capcut-free-ai-video-maker skill, you can generate scripts, plan shot sequences, write captions, choose the right templates, and get step-by-step guidance on using CapCut's AI features like Auto Reframe, Text-to-Video, AI Portrait, and Smart Cutout. Whether you're building a TikTok series, a product promo, or a YouTube short, this skill walks you through the entire creation process from raw idea to finished export.

This isn't about learning software — it's about making videos that actually perform. You bring the idea or footage concept, and this skill helps you shape it into something worth watching. No prior editing experience needed, no subscription required, and no fluff — just practical, action-oriented guidance built around what CapCut's free AI tools can actually do.

## Routing Your CapCut AI Requests

When you prompt CapCut Free AI Video Maker, your request is parsed for intent — whether you're generating a clip from text, applying an AI template, auto-editing footage, or syncing beats — then routed to the matching AI pipeline handler.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## CapCut AI Backend Reference

CapCut's cloud processing backend handles all heavy AI rendering remotely, including script-to-video generation, auto-caption synthesis, and smart scene transitions, so your local device stays unburdened. API calls are authenticated per session and leverage CapCut's media inference servers to return rendered preview assets, timeline data, and export-ready video URLs.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `capcut-free-ai-video-maker`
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

## Common Workflows for CapCut Free AI Video Maker

One of the most popular workflows is the idea-to-reel pipeline: you describe your concept, this skill helps you write a scene-by-scene script, suggests which CapCut AI template fits best, and walks you through enabling features like Auto Reframe or AI Color Match to polish the final cut.

Another common workflow is repurposing long-form content. If you have a podcast clip, blog post, or YouTube video, this skill can help you break it into short-form vertical videos using CapCut's free Smart Highlight and Auto Caption tools — ready for TikTok, Instagram Reels, or YouTube Shorts in under 20 minutes.

For businesses, a frequent use case is creating ad-style product videos. This skill guides you through CapCut's free sticker overlays, AI background removal, and beat-sync features to build a punchy 15-second ad without needing a studio or a budget.

## Use Cases — Who Gets the Most from This Skill

Content creators building a personal brand on TikTok or Instagram will find this skill invaluable for consistently producing high-quality videos without burning out. Instead of starting from scratch each time, you get structured guidance on using CapCut's AI templates and effects to maintain a recognizable visual style.

Small business owners who can't afford video agencies use this skill to produce product showcases, customer testimonial edits, and seasonal promotions entirely within CapCut's free tier. The AI tools inside CapCut — combined with the strategic guidance this skill provides — level the playing field significantly.

Educators and coaches also benefit heavily. Whether you're creating course preview clips, tutorial walkthroughs, or social proof videos, this skill helps you script, structure, and produce content that looks polished and communicates clearly — all using CapCut's free AI video maker features that most users never fully explore.
