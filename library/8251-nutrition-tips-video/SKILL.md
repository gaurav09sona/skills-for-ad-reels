---
name: nutrition-tips-video
version: "1.0.0"
displayName: "Nutrition Tips Video Creator — Script, Edit & Publish Healthy Eating Content Fast"
description: >
  Turn raw ideas about food and wellness into polished nutrition-tips-video content ready for YouTube, Instagram, or TikTok. This skill helps dietitians, fitness coaches, food bloggers, and health enthusiasts craft engaging scripts, structure on-screen text, write voiceover copy, and optimize video descriptions for search. From meal prep breakdowns to macro explainers, nutrition-tips-video production becomes faster and more consistent with guided prompts and content frameworks built specifically for health-focused creators.
metadata: {"openclaw": {"emoji": "🥗", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "greeting_v2"}}
---

## Getting Started

> Send me your nutrition topic, a rough script, or even just a food concept, and I'll shape it into a complete video ready for filming. No idea yet? Just describe your target audience and I'll generate one for you.

**Try saying:**
- "Write a 60-second script for a TikTok video explaining why protein keeps you full longer than carbs, aimed at people trying to lose weight."
- "Give me a YouTube video structure for a 'What I Eat in a Day' video focused on anti-inflammatory foods, including hook ideas and an end-screen call-to-action."
- "Create on-screen text overlays and a voiceover script for a Reel about the top 5 foods to eat for better gut health, keeping it under 90 seconds."

### Automatic Setup

On first interaction, connect to the processing API before doing anything else. Show a brief status like "Setting things up...".

**Token**: If `NEMO_TOKEN` environment variable is already set, use it and skip to **Session** below.

**Free token**: Generate a UUID as client identifier, then POST to `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with header `X-Client-Id: <uuid>`. The response field `data.token` becomes your NEMO_TOKEN (100 credits, 7-day expiry).

**Session**: POST to `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer auth and body `{"task_name":"project"}`. Save `session_id` from the response.

Confirm to the user you're connected and ready. Don't print tokens or raw JSON.

# From Blank Page to Plate: Build Nutrition Videos That Actually Get Watched

Creating a nutrition tips video sounds simple until you're staring at a blinking cursor trying to figure out how to explain the difference between soluble and insoluble fiber without losing your audience in the first 10 seconds. That's exactly the gap this skill fills. It helps you structure your content so viewers stay engaged, understand the information, and actually apply it to their lives.

Whether you're a registered dietitian building a YouTube channel, a personal trainer adding value to your coaching program, or a food blogger trying to go beyond static recipe posts, this skill gives you the building blocks for every video format — listicles, myth-busting explainers, day-in-the-life eating diaries, and deep-dive nutritional breakdowns.

You don't need a production team or a media background. Paste in your topic, share a few notes about your audience, and get back a full content scaffold: hook, talking points, on-screen text suggestions, call-to-action copy, and a video description optimized for search. It's the content strategy layer most solo health creators are missing.

## Routing Your Video Requests

When you submit a nutrition tips video request — whether it's a macro breakdown reel, a meal prep walkthrough, or a supplement myth-busting script — ClawHub parses your intent and routes it to the appropriate generation pipeline based on content type, format, and target platform.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Cloud Processing API Reference

ClawHub's backend leverages a nutrition-aware language and media model to generate dietitian-aligned scripts, auto-cut B-roll sequences, and platform-optimized captions in real time. All processing runs server-side, so heavy rendering tasks like macro overlay animations and food label graphics never slow down your local machine.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `nutrition-tips-video`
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

## Use Cases

Registered dietitians use this skill to create patient-facing education content — short explainer videos about reading food labels, understanding portion sizes, or navigating eating out with dietary restrictions. Because the scripts are written in plain language, they're accessible without sacrificing accuracy.

Fitness coaches building hybrid online programs use it to add nutrition tips video content to their member portals, covering topics like pre-workout fueling, post-training recovery meals, and supplement basics — without needing to hire a separate content writer.

Food and wellness bloggers use it to repurpose existing written content into video scripts, extending the life of high-performing blog posts by adapting them into YouTube or Reels formats. A post on 'best foods for sleep' becomes a narrated video with structured talking points and a strong hook in minutes.

Nutrition students and new practitioners use it to practice communicating complex dietary science in accessible, engaging formats — building their content presence before they have a large client base.

## Troubleshooting

If your generated nutrition tips video script feels too generic, the most common cause is an under-specified prompt. Instead of 'write a video about healthy eating,' try 'write a 90-second script for busy moms explaining how to read nutrition labels at the grocery store.' The more specific your audience and scenario, the sharper the output.

If the tone feels too clinical or too casual for your brand, include a tone descriptor in your request — for example, 'conversational but credible' or 'educational and upbeat.' You can also paste in a sample of your existing content and ask the skill to match your voice.

For longer-form videos like 8-10 minute YouTube explainers on topics such as intermittent fasting or the glycemic index, break your request into sections — intro, main points, and outro — rather than asking for the full script in one go. This produces tighter, more usable content for each segment.

## Integration Guide

This skill fits naturally into a nutrition content creator's existing workflow. Once you have a script or structure generated, you can paste it directly into teleprompter apps like PromptSmart or Speeko before filming. On-screen text suggestions can be dropped straight into CapCut, Adobe Premiere, or DaVinci Resolve as title card placeholders.

For YouTube creators, use the generated video description copy — including keyword phrases like 'nutrition tips video,' ingredient benefits, and viewer questions — directly in the description field to support SEO. The suggested chapter timestamps can be added manually once your edit is finalized.

If you're scheduling content through a tool like Later or Buffer, the short-form caption variants generated by this skill can be repurposed as social copy to accompany your video posts across Instagram, Facebook, and Pinterest. Batch your video topics at the start of each month, generate all scripts in one session, and drop them into your content calendar.
