# Astra Premiere Editing

A Codex skill that teaches an agent to edit in **Adobe Premiere Pro** through computer use — driving the real application the way a person does, rather than generating a video from code.

It is built one capability at a time. For each one, the agent works out the native Premiere procedure, executes it on real footage, verifies the result, and writes the exact working procedure back into the skill. Nothing advances until the previous capability is demonstrated and approved.

## How it controls Premiere

Premiere is a native macOS app, so there is no DOM to query. The agent uses two layers:

1. **The accessibility tree** — the layer macOS publishes so that people who are blind or visually impaired can use an application. It exposes menus, panel tabs, timecode fields, transport controls and timeline tools by name, so the agent can click a control without working out where it sits on screen. This is the cheap path: computer use is slow and token-intensive, so the more that comes from the tree, the better.
2. **Screenshots** — for everything the tree does not expose (clip and bin thumbnails, transcript text, extension panel contents), the agent reads the screen and clicks by coordinate.

Accessibility indices change with UI state, so the tree is re-read after every action batch rather than cached.

## What it covers

| Capability | Reference |
|---|---|
| Control map and accessibility coverage | [`accessibility-controls.md`](references/accessibility-controls.md) |
| Open a project and make one timeline cut | [`single-cut.md`](references/single-cut.md) |
| First pass: remove transcript pauses | [`text-based-pauses.md`](references/text-based-pauses.md) |
| Second pass: waveform cleanup | [`waveform-cleanup.md`](references/waveform-cleanup.md) |
| Read the transcript and remove bad takes | [`bad-takes.md`](references/bad-takes.md) |
| Static talking-head jump cuts | [`jump-cuts.md`](references/jump-cuts.md) |
| Smooth eased push-ins | [`push-ins.md`](references/push-ins.md) |
| Word-by-word text animations | [`text-animations.md`](references/text-animations.md) |
| B-roll download and overlay | [`b-roll.md`](references/b-roll.md) |
| End-to-end numbered OBS edit | [`end-to-end.md`](references/end-to-end.md) |

## Install

Drop the folder into your Codex skills directory:

```bash
git clone https://github.com/per-simmons/astra-premiere-editing.git \
  ~/.codex/skills/astra-premiere-editing
```

Then point the agent at it and give it a folder of takes.

## Make it yours

The procedures here are one editor's workflow. The way to adapt it is the same loop that built it: describe how *you* edit, ask the agent how to replicate that in Premiere, have it run the step and verify the result, then have it write the procedure back into the skill. Repeat for anything it missed.

## Requirements

- macOS
- Adobe Premiere Pro
- A Codex agent with computer use
