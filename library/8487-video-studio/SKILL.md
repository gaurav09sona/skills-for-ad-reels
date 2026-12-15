---
name: video-studio
description: Use whenever I ask for any video (make, edit, cut, caption, resize, reel, Short, commercial, promo) to pick the right tool before starting.
---

# My Video Studio: router

Pick the lane first, load that skill, then work. Never jump straight into building.

> Make this file yours. Replace everything in [brackets], delete rows for tools you don't use,
> and add rows for your own agents and skills.

## My brands

| Brand | Colors | Fonts | Voice |
|---|---|---|---|
| [Brand 1] | [#hex primary, #hex accent] | [Headline font / body font] | [e.g. confident, plain-spoken] |
| [Brand 2] | | | |

Ask which brand before building anything if it isn't obvious.

## Routing

| Need | Use | Notes |
|---|---|---|
| Edit a talking-head recording into a reel | **ghost-editor** | Best takes, captions that avoid your face, motion graphics, B-roll, sound. Styles: clean, editorial, meme, cinematic, launch, kinetic, pop. Can copy the edit style of a reel you show it. |
| Turn a long video (webinar, class, live, podcast) into Shorts | **shorts** (`/shorts path/to/video.mp4`) | Scores the best moments, cuts on sentence ends, reframes to 9:16, animated captions. |
| Trim, join, remove dead air, resize, burn captions, fix loudness, check platform specs | **ffmpeg-skill** | Local, no keys. Checks its own output. |
| B-roll graphics for a talking-head video, drawn from what is said | **talking-head-b-roll** | From the iart b-roll pack. |
| Name and title lower thirds (transparent, for any editor) | **lower-thirds** | From the iart lower-thirds pack. |
| Download my own video from YouTube or another site | **yt-dlp** | Only footage I own or have the rights to. |
| [Animated stats, ads, explainers from scratch] | [your motion graphics skill] | |
| [Avatar / talking-head without filming] | [your avatar tool, e.g. HeyGen] | |
| [Cinematic AI footage] | [your AI video tool] | |
| [Thumbnails and stills] | [your image tool] | |

## Rules

1. Confirm the brand before building.
2. Every video gets captions. Check the render (duration, first and last frame, readable text) before calling it done.
3. Before using a tool, check it is installed in `~/.claude/skills`. If it isn't, say so and give the install command. Don't pretend.
4. Use only footage, music and images I own or have the rights to.
5. [Your own rules: words to avoid, formatting, approval steps]
