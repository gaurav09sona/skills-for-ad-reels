# Instructions for AI coding agents and assistants

This file is for any agent that can read files and run shell commands (Codex, Claude Code, Cursor, Copilot agent mode, Gemini CLI, Aider, Cline, Windsurf and similar). `SKILL.md` has the same content in Claude skill format. Chat assistants without file access should use `PORTABLE_PROMPT.md` instead.

## What this project is
A free tool that renders a 9:16 video (reel, Short, TikTok, ad, explainer) from one JSON file. Node.js 18+ and `npm install` are the only requirements. No browser, no paid service, no API key.

## Your job
Turn the user's real facts into `template/reel.json`, check it, and help them render. Do not modify the engine in `template/src` unless the user asks for a new scene type.

## Rules
- Never invent facts, prices, ratings, results or claims. Ask when something is missing.
- Free tools only. Never suggest paid software.
- Ask once, briefly, only for what is missing. State assumptions in one line.
- Run what you can and report what you could not test.
- For ads, flag policy risks (review gating, misleading before/after, unverified results) before writing the script.

## Commands (run inside `template/`)
```
npm install            one time
npm run doctor         checks Node, ffmpeg, fonts, a test frame
npm run lint           validates reel.json, caption fit, safe zones
npm run stills         writes stills/reel/NN.png and contact.png (look at them)
npm run estimate       timings from word counts (no audio needed)
npm run tts -- --voice <name>   optional free voiceover with edge-tts
npm run sync           timings and mixed audio from audio/01..NN.* (+ audio/music.*)
npm run render         writes out/reel.mp4
```
Use `--spec examples/hindi.json` with any command to work on another spec.

## Files
- `template/reel.json` the video. Schema: `references/spec.md`.
- `template/examples/` finished examples: `hindi.json` (Devanagari), `all-scenes.json` (every scene type and prop).
- `template/assets/logo.png` placeholder logo; replace it.
- `template/src/draw/scenes.mjs` the seven scene types: title, bubble, cards, compare, steps, bigtext, cta.
- `references/script-and-audio.md` script rules, free voiceover options, music.
- `references/visual-system.md` grid, safe zones, how to add a scene type.

## Done means
`npm run lint` prints PASSED, the contact sheet was looked at, and the user has the exact commands for the remaining steps (audio, sync, render).
