---
name: video-upload
description: "Run only when the user asks for it by name ($video-upload). Prepares the upload pack for one finished video (title, description with chapters, tags, AI disclosure decision, audience settings, end screen, Shorts, schedule) and saves it, without uploading anything."
---

# $video-upload 📤

> **Using this in Codex:** Codex reads `AGENTS.md` where Claude Code reads `CLAUDE.md`; keep the same rules in both.
> Where this skill mentions a Claude Code agent (for example `fresh-reviewer`), run the Codex skill of the same name,
> ideally in a new Codex session so it starts fresh. Where it mentions a Claude Code hook, do that check yourself as a step.
> Approval prompts in Codex depend on your approval mode and sandbox: keep them on for anything that writes, deletes, pushes or deploys.

Prepare the upload for **what the user typed after the skill name**. Upload nothing.

1. Read the video's files: script, `scene-list.txt` (for chapter times), the chosen title and thumbnail, `voice.md`, the CHECK list.
2. Follow the `upload-pack` skill in this plugin, field by field.
3. For the AI disclosure, ask the user to paste YouTube's current disclosure page with today's date, then check the plan line by line against it. Don't decide from memory.
4. Show the pack as a list of fields in the order YouTube Studio asks for them, and save it as `upload/<video-id>.md` after a yes.
5. End with what the user must do in YouTube Studio themselves: upload the file and thumbnail, paste the fields, set disclosure and audience, schedule or publish.
