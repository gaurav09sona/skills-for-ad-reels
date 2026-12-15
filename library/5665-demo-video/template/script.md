# Video script

Each `## <id> <scene>` heading is a section: one recording at `public/audio/<id>.wav` (or .m4a, .mp3).
`## <id> <scene>:<arg>` passes `arg` to the scene, e.g. the id of the real record it shows.
A `[cue]` marks the moment its next word is spoken; the scene starts that animation then.
Lines starting with `>` are notes, not read aloud. After recording or editing, run `pnpm sync`.
An unknown scene shows the words, so the whole video can be timed before any scene is built.

## 01-problem text
> Open on the problem, with real numbers.
Say what goes wrong today. [example] Give one concrete case.

## 02-demo text
[show] Show the app doing the thing, with real data.

## 03-close text
One line on why it matters.
