---
name: transcript-podcast-clipper
description: >-
  Transcript-first workflow to mine high-curiosity 25s–45s moments from long-form
  podcasts, interviews, and creator bounty campaigns without downloading full VODs upfront.
---

# Transcript-First Podcast & Bounty Clipper Skill

A lightweight, bandwidth-efficient workflow for turning 1–3 hour podcasts, interviews, and creator bounty campaigns into high-retention 9:16 Reels and YouTube Shorts.

---

## 1. Core Principles

1. **Transcript-First, Video-Second**: Never download multi-GB 4K source videos just to hunt for clips. Fetch subtitles and chapters first, score the transcript for viral hooks, and download only the winning timestamp slices.
2. **Strict Channel Isolation**: Keep podcast/talking-head accounts 100% separate from gaming or other niche pages. Mixing unrelated niches onto a warmed account triggers instant seed-audience swipe-aways (>80% skip rate).
3. **Curiosity-Gap Selection**: Counter-intuitive science, hidden history/mysteries, AI/future career impacts, and heated debates outperform abstract philosophy or slow personal anecdotes on cold feeds.

---

## 2. End-to-End Workflow

### Step 1: Inspect Metadata, Chapters & Subtitles (Zero Video Download)
```bash
yt-dlp --dump-json --skip-download "<VIDEO_URL>"
yt-dlp --list-subs "<VIDEO_URL>"
yt-dlp --write-auto-sub --sub-lang en --skip-download --output "work/sub" "<VIDEO_URL>"
```

### Step 2: Mine Self-Contained 25s–45s Hooks
Scan the transcript and chapter markers for segments that meet all three criteria:
- **Instant Hook (0–2s)**: Opens on a bold question, paradox, or surprising claim—never mid-context ("so like I was saying earlier...").
- **Self-Contained Payoff**: Delivers the full answer or punchline within **25s–45s** to maximize completion rate and loop replays.
- **Share / Comment Trigger**: Prompts viewers to forward to a friend or debate in the comments.

### Step 3: Targeted Slice Download
Download only the exact winning timestamp windows instead of the full episode:
```bash
yt-dlp --download-sections "*30:00-30:40" -f "bestvideo[height<=1080]+bestaudio/best" "<VIDEO_URL>" -o "work/clip_01.mp4"
```

### Step 4: 9:16 Framing & Dynamic Captions
- Crop 9:16 centered on the active speaker (single-speaker center crop or split-screen for two-person debates).
- Place a bold **Frame-1 curiosity hook banner** inside the 1:1 chest safe zone ($Y \in [1380, 1560]$ or top safe band).
- Burn in high-contrast word-by-word animated captions for muted mobile autoplay.

### Step 5: Campaign Qualification Checklist (For Bounty Marketplaces)
Before committing a new account to a performance-based clipping campaign:
- **Runway $\ge 7\text{ Days}$**: Brand-new accounts need 12–48 hours to clear the cold-account sandbox; skip campaigns expiring in 1–3 days.
- **Remaining Budget $\ge 50\%$**: Avoid nearly-drained pools where hundreds of existing clips will exhaust funds before new uploads clear the minimum view floor.
- **Dual-Platform Output**: Publish to both Instagram Reels and YouTube Shorts when both are eligible, spacing posts 3–4 hours apart per channel.
