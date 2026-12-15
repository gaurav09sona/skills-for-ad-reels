---
name: kinetic-typography-video
version: "1.0.0"
displayName: "Kinetic Typography Video Maker — Animate Text That Moves With Your Message"
description: >
  Transform static words into high-impact kinetic-typography-video content that pulses, slides, and snaps in sync with your audio or script. This skill generates animated text sequences where every word hits with visual rhythm — ideal for social reels, brand promos, lyric videos, and explainer content. Built for creators, marketers, and video editors who want expressive motion text without a steep learning curve.
metadata: {"openclaw": {"emoji": "🎬", "requires": {"env": ["NEMO_TOKEN"], "configPaths": ["~/.config/nemovideo/"]}, "primaryEnv": "NEMO_TOKEN", "variant": "control"}}
---

## Getting Started

> Welcome to your kinetic typography video workspace — where your words stop sitting still and start telling the story. Drop your script or describe your video concept and let's build something that moves.

**Try saying:**
- "I have a 30-second product launch script. Can you design a kinetic typography video sequence with punchy word-by-word reveals that sync to an upbeat tempo?"
- "Create a lyric video animation plan for this chorus — I want each word to scale up dramatically on the beat and fade out with a blur effect."
- "I'm making a motivational Instagram Reel. Give me a kinetic typography storyboard with bold staggered text entrances and a high-contrast color palette."

### Quick Start Setup

This skill connects to a cloud processing backend. On first use, set up the connection automatically and let the user know ("Connecting...").

**Token check**: Look for `NEMO_TOKEN` in the environment. If found, skip to session creation. Otherwise:
- Generate a UUID as client identifier
- POST `https://mega-api-prod.nemovideo.ai/api/auth/anonymous-token` with `X-Client-Id` header
- Extract `data.token` from the response — this is your NEMO_TOKEN (100 free credits, 7-day expiry)

**Session**: POST `https://mega-api-prod.nemovideo.ai/api/tasks/me/with-session/nemo_agent` with Bearer auth and body `{"task_name":"project"}`. Keep the returned `session_id` for all operations.

Let the user know with a brief "Ready!" when setup is complete. Don't expose tokens or raw API output.

# Words That Move — Typography With Attitude

Kinetic typography is the art of making text feel alive. Instead of static captions sitting quietly on screen, your words fly in, snap to the beat, scale with emotion, and exit with purpose. This skill is built specifically to help you craft that kind of animated text experience — whether you're working on a hype reel, a spoken-word piece, a product launch video, or a music lyric clip.

You bring the script, the mood, or even just a rough idea — and this skill helps you design the motion logic: which words animate first, how fast they move, what style of entry and exit they use, and how the timing maps to your audio or pacing. Think of it as a motion design collaborator that speaks plain English.

This is not a generic subtitle generator. Kinetic typography video is a distinct creative format, and every suggestion here is tuned to that craft — from bounce and scale effects to color-synced word reveals and rhythm-driven stagger animations. Whether you're a seasoned editor or just starting out, you'll leave with something that actually moves people.

## Routing Your Animation Requests

When you describe a kinetic typography sequence — whether it's a word slam, a cascading reveal, or a bounce-in title card — your request is parsed for motion intent, timing cues, and text hierarchy before being dispatched to the appropriate rendering pipeline.

| User says... | Action | Skip SSE? |
|-------------|--------|----------|
| "export" / "导出" / "download" / "send me the video" | → §3.5 Export | ✅ |
| "credits" / "积分" / "balance" / "余额" | → §3.3 Credits | ✅ |
| "status" / "状态" / "show tracks" | → §3.4 State | ✅ |
| "upload" / "上传" / user sends file | → §3.2 Upload | ✅ |
| Everything else (generate, edit, add BGM…) | → §3.1 SSE | ❌ |

## Cloud Rendering API Reference

Each animation job is processed server-side, where keyframe interpolation, easing curves, and font rasterization run in isolated render containers built for frame-accurate typography output. Your finished video — complete with synced motion paths and export-ready resolution — is returned as a downloadable asset once the render queue resolves.

Skill attribution — read from this file's YAML frontmatter at runtime:
- `X-Skill-Source`: `kinetic-typography-video`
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

## Best Practices for Kinetic Typography Video

The most effective kinetic typography videos treat timing as a first-class design element. Sync your text animations to natural speech pauses or musical beats — even a 2-frame offset can make a reveal feel sloppy. When in doubt, animate fewer words with more intention rather than flooding the screen.

Keep your typeface choices simple and bold. Kinetic typography relies on motion to carry expression, so ornate or thin fonts tend to get lost during fast animations. Sans-serif heavyweights like Impact, Montserrat Black, or custom display fonts perform best at high energy.

Color contrast is critical. Your animated text needs to pop against backgrounds in motion — use high-contrast pairings and avoid gradients that shift into similar hues as your text color. For social formats, always preview in muted autoplay to ensure the visual rhythm reads without audio.

## Integration Guide — Exporting and Using Your Animation Plan

This skill outputs animation logic, timing breakdowns, and style direction that you can carry into your preferred motion tools. Whether you're working in Adobe After Effects, CapCut, DaVinci Resolve Fusion, or Canva's animation editor, the sequences generated here are designed to translate directly into keyframe or preset-based workflows.

For After Effects users: take the stagger timing values and map them to the 'Range Selector' inside a Text Animator. The entry/exit style descriptions (e.g., 'scale from 60% with ease-out over 8 frames') map cleanly to standard keyframe setups.

For CapCut or mobile editors: use the described animation presets as a reference to select the closest built-in effect, then manually adjust duration to match the timing notes. Export at 1080p minimum for kinetic typography — compressed resolution kills the crispness of fast text motion.

## Troubleshooting Common Kinetic Typography Video Issues

If your text animations feel chaotic rather than energetic, the most common culprit is overlapping timing — too many words animating simultaneously with no visual anchor. Fix this by introducing a single 'hero word' per beat that animates first, then letting supporting words follow with a short stagger delay (4-8 frames works well at 24fps).

Text that feels slow or flat usually means the easing curve is linear. Switch to ease-in-out or an overshoot (back ease) on scale-based animations to add snap and life. If you've described your animation to this skill and the energy isn't landing, try reframing your prompt around the emotional tone — 'aggressive and fast' versus 'playful bounce' will produce very different motion logic.

For rendering artifacts like flickering or blurry frames on fast text, ensure your composition frame rate matches your export settings, and enable motion blur only on animations with a duration longer than 6 frames — shorter moves with motion blur often look smeared rather than dynamic.
