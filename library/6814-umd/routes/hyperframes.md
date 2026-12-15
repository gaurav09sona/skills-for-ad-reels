# Route: HyperFrames (HTML compositions, TTS, captions)

Use when: the user has HyperFrames (HeyGen's HTML-to-video engine, Apache-2.0; Studio desktop app is separate) or wants quick voice-over, captions and HTML motion. The craft rules are the same; the tool differs. Check the installed skills for current commands; this is a summary, not a manual.

## Do not launch the GUI
On a machine with Studio installed, the `hyperframes` command on PATH can be the **desktop launcher**; running it opens a window. `tools/probe.mjs` only looks it up on PATH. For CLI work inside a project, use the plugin CLI script that ships with the skills (`node <skills>/hyperframes/scripts/plugin-cli.mjs <command>`, what its docs call `npx hyperframes <command>`). Ask before running anything that opens an app.

## Route contract
**(a) Still and segment.** Its preview and `snapshot` commands render stills; segments via its render command (check the CLI help).
**(b) Low-fi full preview.** Render the whole composition at a lower quality to a new path first.
**(c) Determinism.** Compositions are a **paused timeline seeked frame by frame**. No CSS transition or keyframes, no `Math.random` or `Date.now`, no infinite or `repeat` motion, entrances stated with explicit from-states, and no exit motion except on the final frame (its doctrine). Drive all motion from the timeline.
**(d) Assets.** Media lands as project files with a ledger (`media-use resolve`); renders never fetch. Record rights in `assets.md`.
**(e) Source checks.** The determinism lint (`tools/lint-determinism.mjs`) covers the shared CSS and timer bans; per-frame text boxes need a probe like the Remotion one.

## Voice-over and captions
- Local, free: `tts` (Kokoro on device), then `transcribe` (Parakeet or whisper) for word times.
- HeyGen voices (best quality) also return word timestamps in one call; sign-in or a key is required, and the skill asks you to choose between signing in and the local voice before generating.
- Word times land as flat `[{id,text,start,end}]` in seconds. Feed them to captions and to [voice](../references/voice.md).
- Mixing helpers exist for ducking and carving music under the voice; measure levels first.

## Doctrine worth keeping (its own guidance, which UMD shares)
Smooth long-tail settles over bouncy; reveal pieces when the voice names them; stillness over fake aliveness; velocity-matched cuts; one camera feel across the film; varied beat shapes. See [motion physics](../references/motion-physics.md) and [transitions](../references/transitions.md).

## Checks
Always: the file-level evidence pack on the rendered file, `tools/voice-check.mjs` on `voice.json`, and a voice-only listen.
