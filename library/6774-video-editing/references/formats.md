# Formats & safe zones

Default delivery is 1080 × 1920 (9:16), MP4 / H.264 / AAC, square pixels. Safe-zone insets are top/right/bottom/left in px on a 1080 × 1920 frame: keep titles, captions and the signature inside them so platform UI doesn't cover them.

| Platform | Size | Safe zone (T/R/B/L) | Notes |
|---|---|---|---|
| Instagram Reels | 1080×1920 | 240 / 60 / 420 / 60 | Grid shows the central 3:4 (1080×1440) of the cover |
| TikTok | 1080×1920 | 160 / 140 / 480 / 60 | Right column holds like/comment/share buttons |
| YouTube Shorts | 1080×1920 | 160 / 140 / 420 / 60 | Similar right-side button rail |
| Instagram Stories | 1080×1920 | 250 / 60 / 340 / 60 | |

Check other sizes with `scripts/check-video-export.py --width W --height H`.

Notes
- Captions usually sit just above the bottom safe edge; the signature/logo goes bottom-right inside the safe zone, clear of captions.
- Reel covers: keep the title inside the central 3:4 so it survives the profile-grid crop.
- Platform UI changes often; if the user reports a different safe area, use theirs.
