---
name: capcut-alternative-free
version: "1.0.0"
displayName: "CapCut Alternative Free — Edit Videos Without Limits or Watermarks"
description: >
  Tired of watermarks ruining your finished videos or hitting paywalls mid-project? This capcut-alternative-free skill helps creators script, plan, and optimize video edits without the frustration of locked features. Get cut lists, caption drafts, transition ideas, pacing suggestions, and export-ready scripts — all tailored for short-form content on TikTok, Reels, and YouTube Shorts. Perfect for solo creators, small businesses, and students who need pro-quality results on a zero budget.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "short_prompts"}}
---

## Getting Started

> Welcome! If you're done fighting watermarks and paywalls, you're in the right place — this skill helps you edit smarter using free CapCut alternatives. Tell me about your video project and let's build your edit plan right now.

**Try saying:**
- "Best free CapCut replacement no watermark"
- "Auto-caption tool free for Reels"
- "Plan my TikTok edit for free"

### Automatic Setup

On first interaction, connect to the processing API before doing anything else. Show a brief status like "Setting things up...".

**Token**: If `NEMO_TOKEN` environment variable is already set, use it and skip to **Session** below.

**Free token**: Generate a UUID as client identifier, then POST to `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with header `X-Client-Id: <uuid>`. The response field `data.token` becomes your NEMO_TOKEN (100 credits, 7-day expiry).

**Session**: POST to `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer auth and body `{"task_name":"project"}`. Save `session_id` from the response.

Confirm to the user you're connected and ready. Don't print tokens or raw JSON.

# Free Video Editing Power, Zero Watermark Headaches

If you've ever exported a polished video only to find a CapCut watermark stamped across it — or discovered that the one effect you need is locked behind a subscription — you already know the frustration this skill was built to solve. The capcut-alternative-free skill gives you a creative co-pilot for planning, scripting, and structuring your video projects using tools that are genuinely free, open, or watermark-clean.

This skill doesn't just list alternatives — it helps you actually use them. Describe your video idea and get a full edit breakdown: which free tool fits your workflow, how to structure your cuts, where to place captions, and how to time your transitions for maximum engagement. Whether you're editing a 15-second product clip or a 3-minute travel montage, the guidance is specific to your format and platform.

Built for TikTok creators, Instagram Reels makers, YouTube Shorts editors, and anyone producing content on a tight budget, this skill bridges the gap between having a great idea and actually executing it cleanly — without paying for software you'll only use twice.

## Routing Your Edit Requests

When you submit a video edit request, ClawHub parses your intent — trim, merge, add subtitles, remove watermark, apply transitions — and routes it to the matching CapCut-free processing pipeline best suited for your clip format and resolution.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Cloud Processing API Reference

The backend leverages a distributed cloud rendering engine that handles multi-track timelines, subtitle burn-in, and watermark-free exports without local software dependencies. All processing runs server-side, so heavy 4K edits won't tax your device while keeping your final export clean and unbranded.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `capcut-alternative-free`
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

## Integration Guide

Getting started with free CapCut alternatives is easier than most creators expect. Tools like DaVinci Resolve (desktop), VN Video Editor (mobile), and Clipchamp (browser-based) cover the core features CapCut offers — without watermarks or subscription gates.

For auto-captions, pair your main editor with a free tool like Clideo or Kapwing's free tier for subtitle generation. Export your rough cut from your primary editor, upload it for captioning, then bring it back in for final touches. This two-step workflow takes under 10 minutes and produces clean, readable subtitles at no cost.

If you're on mobile and miss CapCut's template library, VN and InShot both offer template-style presets for free. For desktop users who want effects and color grading without a paywall, DaVinci Resolve's free version rivals professional paid software. Describe your current setup to this skill and get a personalized tool stack built around your device and content style.

## Best Practices

The biggest mistake creators make when switching from CapCut is trying to replicate the exact same workflow in a new tool. Instead, match the tool to the task: use VN or InShot for quick mobile cuts, Kapwing for caption-heavy content, and DaVinci Resolve when color and audio quality matter.

Always export at the highest resolution your free plan allows and check watermark settings before your final render — some tools apply watermarks only on lower-res exports or free-tier accounts. Create a short test export first to confirm your output is clean.

For short-form content, keep your edit plan simple: hook in the first 2 seconds, core message in the middle, and a clear visual or text CTA at the end. Ask this skill to generate a timestamped edit script before you touch any software — it saves editing time and reduces the chance of structural mistakes that are painful to fix after the fact.

## Use Cases

This skill is used daily by creators who need practical, platform-specific editing guidance without spending money on software. A freelance social media manager uses it to plan Reels edit structures for five different clients in an afternoon. A college student uses it to find free tools that work on a Chromebook for a class project. A small restaurant owner uses it to script and plan a weekly TikTok without hiring an editor.

Beyond individual creators, small e-commerce brands use the capcut-alternative-free skill to build repeatable video workflows — same free tools, same edit structure, consistent output every week. Teachers and educators use it to plan explainer video cuts for YouTube without buying Premiere Pro.

Whether you need a one-time video for a job application or a recurring content pipeline for a growing brand, this skill helps you produce clean, professional-looking video using tools that cost nothing — and keeps you from wasting hours figuring out which free option actually works.
