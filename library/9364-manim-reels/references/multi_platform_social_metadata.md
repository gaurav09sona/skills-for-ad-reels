# Multi-platform social metadata for exam/practice reels

Use when the user wants to publish bulk vertical quiz reels to YouTube Shorts, Instagram Reels, and/or LinkedIn.

## Master-CSV append pattern (preferred)

Maintain **one master CSV** and **append platform columns** as the user requests each platform:

1. Start: YouTube Shorts columns (`youtube_shorts_title`, `youtube_description`, `youtube_tags`, pinned comment, thumbnail text).
2. Append Instagram: `instagram_caption`, `instagram_hashtags`, `instagram_first_comment`, `instagram_share_title`, `instagram_cover_text`, `instagram_alt_text`.
3. Append LinkedIn: `linkedin_headline`, `linkedin_post`, `linkedin_hashtags`, `linkedin_first_comment`, `linkedin_visibility`.

Also emit:
- Lean multi-platform upload CSV
- Platform-only lean CSVs (`instagram_reels_upload_ready.csv`, `linkedin_posts_upload_ready.csv`)
- Per-video copy packs: `Q###_youtube.txt`, `Q###_instagram.txt`, `Q###_linkedin.txt`
- Keep `video_file` + absolute `video_path` on every row for upload matching

Do **not** force the user to re-describe titles/descriptions for each platform — regenerate from the same question bank + manifest.

## Voice per platform

| Platform | Tone | Title/hook | Body | Tags |
|----------|------|------------|------|------|
| YouTube Shorts | Viral + SEO | Hook-first ≤100 chars, rotate templates | Structured desc with Q/A/why + CTA + hashtags | Comma-separated keyword tags |
| Instagram Reels | Casual scroll-stop | First caption line is the hook | Scannable Q → answer → 3-step use → save/follow | ~20–28 mixed volume/niche hashtags; optional first-comment dump |
| LinkedIn | Professional peer | Headline ≤150 chars | Opener with series progress, full question, answer, takeaway, why-posting bullets, soft CTA | ~8–10 professional hashtags only |

## Content rules that work

- Titles/hooks rotate so 60 posts do not look identical.
- Always include: domain, series name, question number (e.g. Q12/60), correct letter + short option text, overall explanation.
- CTA: comment A/B/C/D, save for revision, ask next domain (Model Development / MLOps / Deployment).
- Map `Domain` → platform-specific extra tags/hashtags.
- Caption/post length: IG ~1–1.3k chars fine; LinkedIn ~1–1.3k fine; YT description can be longer.

## Wiring to reel batches

Source of truth for copy generation:
- Practice CSV (`Question`, options, `Correct Answers`, `Overall Explanation`, `Domain`)
- Batch `manifest.csv` (`question_in_csv`, `video` path, `duration`)

Output root example:
```text
databricks_ml_reels/
  YOUTUBE_SHORTS_METADATA.csv          # master (all platforms)
  SOCIAL_METADATA/
    youtube_shorts_upload_ready.csv    # lean multi-platform
    instagram_reels_upload_ready.csv
    linkedin_posts_upload_ready.csv
    per_video/Q001_youtube.txt
    per_video/Q001_instagram.txt
    per_video/Q001_linkedin.txt
```

## Pitfalls

- Do not regenerate only a new platform file and leave the master CSV stale — **append into the master**.
- Do not count MP4s with naive `grep -v silent` filters: question slugs can contain the word `silent` (e.g. “prevent silent failures”). Count by `_Q(\d+)_` in filenames instead.
- On Windows, call Python with `C:/Users/...` paths (native), not MSYS `/c/Users/...` paths when using Windows CPython.
- For long batch jobs use `terminal(background=true, notify_on_complete=true)` so the process is not killed by the 60s foreground timeout.
