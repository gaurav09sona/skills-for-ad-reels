# Changelog

## 2.0.0

Rewrite focused on zero cost, no browser, and use with any AI or agent.

- Rendering moved from headless Chrome (puppeteer) to Node.js with @napi-rs/canvas. Frames are piped straight into ffmpeg: no browser download, no temporary PNG folder.
- ffmpeg is bundled through ffmpeg-static, so `npm install` is the only setup step. A system ffmpeg is used if present.
- The video is now described by one file, `reel.json`, using a library of seven scene types. AIs write JSON instead of drawing code. Custom drawing is still possible by adding a scene type.
- Added `lint` (structure, caption fit with real font metrics, pixel-level safe-zone check, caption-zone check), `doctor` (environment check), `estimate` (timings without audio) and `tts` (optional free voiceover helper).
- Safe zones corrected: the old template drew about 41 px from the right edge and 130 px from the top; the new layout keeps everything inside about 68 px sides, 256 px top, 341 px bottom.
- Word-by-word pop-in captions, bundled Latin and Devanagari fonts (including the rupee sign), automatic trimming of silence from voice takes, voice and music mixing with ducking, loudness normalisation, BT.709 colour tagging.
- Stale `timings.json` is detected instead of silently used.
- Removed brand-specific content and the review-routing example from the template.
- Added AGENTS.md and a rewritten PORTABLE_PROMPT.md so any AI or coding agent can drive the project.
- Removed the old puppeteer files, `index.html`, `tokens.js`, `scenes.js` and `timeline.js`.
