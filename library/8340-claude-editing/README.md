# claude-editing

![Frames from two reels edited with it: the Day 4 title, short captions, screens over the shot, and a popup over a blurred background](examples/reels.jpg)

Edits raw talking-head footage into Reels and TikToks, for news and education videos.

```bash
npx skills add tatesocha/design-skills --skill claude-editing
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Cuts dead space and stumbles, and keeps the last clean take of each line
- Adds 2-3 word captions, overlays, split screens, sound effects and music
- Writes a hook title when you ask for one

## Try it

```text
/claude-editing make take.MOV into a reel
/claude-editing add a hook title and music to edit.mp4
```

## Needs

A music library in `assets/music/<mood>/` and sound effects in `assets/sound-effects/`. It was written for one creator's own
workflow, so change those paths, and the step that saves each reel to Apple Photos, to fit yours.

## Pairs with

[reel-plans](../reel-plans/) and [scripting-voice](../scripting-voice/) before you
film, and [explainers-assets](../explainers-assets/), [3d-explainers](../3d-explainers/)
and [arcade-assets](../arcade-assets/) for the visuals it asks for.
