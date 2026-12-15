---
name: event-recap-video
version: "1.0.0"
displayName: "Event Recap Video Creator — Turn Raw Footage Into Polished Highlight Reels"
description: >
  Drop a video and describe your event, and this skill transforms raw footage into a compelling event-recap-video in minutes. Whether you captured a conference, wedding, sports tournament, or brand activation, it identifies the best moments, structures a narrative arc, and outputs a share-ready recap with pacing, captions, and tone matched to your audience. Built for marketers, event planners, and content creators who need professional results without a full editing suite.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "control"}}
---

## Getting Started

> Welcome! I help you turn raw event footage into a polished recap video — whether it's a conference, celebration, or brand event. Drop your clips or describe your event and let's build something worth sharing.

**Try saying:**
- "I have 45 minutes of footage from a product launch event. Can you help me cut it down to a 90-second highlight reel for Instagram with upbeat pacing and text overlays?"
- "Create a recap video script and editing plan for a 3-day corporate conference — I need something professional enough for the company's LinkedIn page."
- "I filmed a charity 5K run and want a 2-minute recap video that tells an emotional story. Here are the key moments I want included: the starting gun, a first-time runner finishing, and the medal ceremony."

### Getting Connected

Before handling any user request, establish a connection to the backend API. Show a brief status like "Connecting...".

**If `NEMO_TOKEN` is in the environment**, use it directly and create a session. Otherwise, acquire a free starter token:
- Generate a UUID as client identifier
- POST to `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with the `X-Client-Id` header
- The response includes a `token` with 100 free credits valid for 7 days — use it as NEMO_TOKEN

**Then create a session** by POSTing to `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer authorization and body `{"task_name":"project","language":"en"}`. The `session_id` in the response is needed for all following requests.

Tell the user you're ready. Keep the technical details out of the chat.

# From Raw Footage to Recap Gold, Instantly

Every event generates hours of footage and a handful of moments worth remembering. The gap between those two things is where most recap videos die — buried in an editing timeline, never finished, never shared. This skill closes that gap.

Describe your event, upload your clips or provide a link, and the skill gets to work building a structured recap: intro hook, highlight sequence, emotional beats, and a closing call-to-action or credit roll. You control the tone — whether that's energetic and fast-cut for a music festival or warm and cinematic for a nonprofit gala.

The result is a polished event recap video that works on social media, email campaigns, internal company updates, or event landing pages. No timeline scrubbing, no guessing at cut points. Just clear inputs and a finished recap your audience will actually watch.

## Routing Your Footage Requests

When you submit raw clips, cut notes, or highlight preferences, the skill parses your intent and routes each request to the appropriate processing pipeline — whether that's auto-cutting a highlight reel, syncing beats to transitions, or generating a recap from timestamped moments.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Cloud Processing API Reference

The backend leverages a cloud rendering engine optimized for multi-clip sequencing, color normalization, and dynamic pacing adjustments specific to event recap formats like weddings, conferences, and sports. All footage analysis, cut detection, and export rendering happen server-side, so heavy processing never stalls your local workflow.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `event-recap-video`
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

This skill works best when you bring three things: raw footage or a footage description, context about the event (type, audience, key moments), and a clear output goal (platform, length, tone). The more specific your brief, the tighter the recap.

If you're working with a video editor or production team, use the skill to generate an edit decision list or a shot-by-shot breakdown they can execute directly in Premiere, Final Cut, or DaVinci Resolve. The structured output maps cleanly onto any professional timeline.

For teams managing recurring events — monthly meetups, quarterly all-hands, annual galas — you can establish a repeatable recap template once and apply it each cycle, keeping brand consistency without starting from scratch. The skill supports iterative refinement, so you can adjust pacing, swap sections, or change the narrative focus based on feedback without rebuilding the entire structure.

## Common Workflows

The most common workflow starts with a footage dump and a brief. You describe the event — its purpose, audience, desired length, and emotional tone — and provide your raw clips. The skill returns a structured edit decision list or a scripted recap with timestamps, suggested music mood, and caption copy.

A second popular workflow is script-first: if you haven't shot yet or are working from someone else's footage, you describe the event and the skill builds a full narrative framework — shot list, sequence order, transition style, and voiceover or title card copy — before a single clip is touched.

For social-first recaps, a third workflow focuses on vertical formatting and platform-specific pacing. You specify the destination (Reels, TikTok, LinkedIn, YouTube Shorts) and the skill tailors the structure, aspect ratio guidance, and caption length to match that platform's best practices.

## Use Cases

Event recap videos serve a wide range of industries and goals, and this skill adapts to all of them. Corporate teams use it to document annual conferences, town halls, and product launches — turning internal events into shareable assets for LinkedIn or the company intranet. Marketing agencies rely on it to deliver fast turnaround recap content for brand activations and sponsorship deliverables.

Wedding and celebration videographers use it to produce same-day or next-day edits that wow clients while the event is still fresh. Sports organizations create season highlight reels and tournament recaps to drive engagement and sponsorship interest. Nonprofits document fundraising galas and community events to use in donor communications and grant reporting.

Anywhere an event happened and a story needs to be told quickly and well, this skill fits.
