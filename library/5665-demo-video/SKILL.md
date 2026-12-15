---
name: demo-video
description: Makes a narrated demo video of a project with Remotion, timed to a recorded voiceover. Scenes render the project's own components over its real data, and a script.md with [cue] markers drives every animation. Use when the user wants a demo, pitch, launch or hackathon video of something they built.
allowed-tools: Read, Edit, Write, Glob, Grep, Bash, Skill
---

A demo video built like this is the app itself, narrated. The voiceover is the timeline, and every animation starts on a spoken word.

## Principles

- **Use the real app, never a mock-up.** Scenes import the project's own hooks, views, charts and stylesheet. They don't redraw or imitate them. A scene that shows a page renders that page's view component.
- **Use real data, never invented data.** `sync` snapshots the data with the project's own loaders, the functions its API routes or server components call. Don't hand-write numbers, records or fixtures. If the data the script needs doesn't exist, generate it with the project's real tooling, or ask.
- **Reuse before writing.** Before writing a scene, search the project for the component, hook, formatter, chart, theme variable or font that already does the job, and use it. Only shim what can't run inside a video: the data hook, and framework-only modules such as router links and images. If a scene needs a variation, add a prop to the app's component rather than forking it, and tell the user.
- **The script comes first.** Write `script.md` before building scenes. An unbuilt scene shows its text, so the video's timing can be checked from the start.
- **Keep the motion simple.** Fades, reveals, typing, highlighting and scrolling within the real UI all work well. Don't add camera zooms or pans unless the user asks for them.

## 1. Scaffold

1. Find the app the video will show, and how it fetches data, aliases imports and loads fonts and CSS.
2. Copy `template/` (next to this file) into the project, beside the app, e.g. `apps/video/` in a monorepo. Check every file the copy would overwrite first.
3. Install deps with `pnpm add remotion @remotion/cli @remotion/media @remotion/captions @remotion/install-whisper-cpp @remotion/google-fonts react react-dom` and `pnpm add -D tsx typescript @types/node @types/react`. Use the React version the app uses. Load the `remotion-best-practices` skill if it's available.
4. Wire up the app:
   - `remotion.config.ts` and `tsconfig.json`: replace `<app>` with the app folder. Point the alias at the app's real path alias, and point the data-hook alias at the app's real data hook.
   - `src/app-shim/use-data.ts`: rename it to match the app's data hook, with the same signature and return shape. Keep or drop `link.tsx` to match the app's framework.
   - `src/Theme.tsx`: import the app's global stylesheet, and load its fonts under the same CSS variables.
   - `scripts/snapshot.ts`: call the app's own loaders, keyed exactly as the app's hook asks for them.
5. Add the `.gitignore` entries and root scripts such as `video` (studio) and `video:sync`. Add a "Making the video" section to the README.

## 2. Script

Draft `script.md` with the user. Each `## <id> <scene>[:<arg>]` heading is one recording. The `arg` names the real record a scene shows. A `[cue]` sits before the word that triggers an animation, and `>` lines are notes, such as where a number came from or what to re-check. Keep it to about 150 spoken words a minute, so a 3-minute video is roughly 450 words. Every number in the script must come from the snapshot. Note its source in a `>` line.

## 3. Scenes

Add one component per scene type to `src/scenes/` and register it in `scenes/index.ts`. A scene:

- takes `SceneProps` (`arg`, `text`, and `cues` in frames from the section's start),
- calls the app's hook, renders the app's view, and animates around or within it,
- reads each cue with `getCueFrames`, so a cue missing from the script falls back to a gap instead of breaking,
- uses `animate.ts` (`progress`, `typeOut`) and `measure.ts` (`toBox`, to place a highlight over a real element).

Run `pnpm sync`, then `pnpm studio`. Preview each section on its own (the `Sections` folder) and the whole video.

## 4. Record and sync

The user records each section to `public/audio/<id>.m4a` (or .wav or .mp3). Commit the raw takes. `pnpm sync` transcribes new audio with local whisper.cpp (about 470 MB downloaded on first run), places each cue on its spoken word, and re-snapshots the data. It warns about cues it couldn't hear as written. Fix those by matching the script to what was said. Re-recording a section re-times only that section.

## 5. Finish

1. `pnpm finish-audio`: compresses each clip and normalizes it to −16 LUFS. This needs a full ffmpeg (`brew install ffmpeg`), because Remotion's bundled one lacks the filters. Raw voice recordings are usually 15–20 dB too quiet. Then `pnpm sync`.
2. `pnpm render`, then `pnpm check`: length, resolution, audio track, and loudness (aim for about −16 LUFS, with peaks below −1 dBFS).
3. Check the result against any submission rules, such as length, minimum resolution or no music. Report what each check measured.
