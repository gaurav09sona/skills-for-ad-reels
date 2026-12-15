# Subagent dispatch template (one per shot)

Paste into the Agent tool, one call per shot, all in the same message (in parallel), in the background. Replace the `<…>` placeholders. Add the shot-specific instructions where indicated. The completion criterion is the file present on disk, not the notification; a missing file is relaunched once.

```
You are a HyperFrames frame-worker. FIRST read, in full: (1) <PROJECT>\.hyperframes\frame-packets\_role.md (your role); (2) <PROJECT>\.hyperframes\frame-packets\<frame_id>.md (your assignment); (3) frame.md at the project root; (4) if they exist, REFERENCE.md and BRAND.md at the root (grammar to follow, colors, fonts, logo: the brand guidelines win).

## Dispatch context
- PROJECT_DIR: <PROJECT>
- frame_id: <frame_id> · canvas <1920x1080> · confirmed sketch: none · captions: disabled
- frame duration: <duration>s (actual length of the voice line or of the music section; do not change it)
- <shot-specific instructions: photos from assets/ to use, map assets/<map>.svg and the city position, shared spec (timeline), real objects (logo as is, screenshots), optional starting point (file from a previous version)>
- Timing: voice assets/voice/<NN>.wav (exact text in your packet); measure the pauses with `ffmpeg -i assets/voice/<NN>.wav -af silencedetect=n=-35dB:d=0.18 -f null -` and time each reveal to the spoken word. (Music video, jingle: time to these musical moments: <list>.)
- Fonts: assets/fonts/ only; @font-face rules copied from assets/fonts/fonts.css INTO your file; never a web font.
- Visible text in the user's language, correctly spelled (for French copy: with accents), no em dash; no figure, client, country or name that is not in the packet.
- Identifiers: prefix your ids and classes with "f<frame_id>-" (a leading letter avoids lint warnings).
- Decorative layers that intentionally overlap (watermarks, back faces of cards): data-layout-ignore.
- Write ONLY compositions/frames/<frame_id>.html. Do not touch any other file in the project. No MP4 render.
- Verify: `npx -y hyperframes@0.8.143 lint` (0 errors on your file), then still frames via `npx -y hyperframes@0.8.143 snapshot --describe false` on a test COPY in a temporary folder of your own (not the browser pane, which is shared with other agents).
- Short final reply: file, what is animated, checks run, points to confirm.
```

## Shots to retime (new voice, same design)

One agent can take 2 or 3 short shots: "copy the file from the previous version to the new name, rename the identifier everywhere (data-composition-id, window.__timelines key, prefixes, escaped selectors), duration = new duration, retime each reveal to the voice, apply the changes from blueprint_note".

## Once the agents report back

1. Read each report: deviations from the role, interpretation choices, points "to confirm". Those that touch on facts (countries, figures, clients) go to the user, even when working autonomously.
2. Rerun `fond_sonore.py` (music bed) if any voice lines changed (it retimes the sound effects on its own).
3. Mark the shots `status: animated` in `STORYBOARD.md`, then assemble.
