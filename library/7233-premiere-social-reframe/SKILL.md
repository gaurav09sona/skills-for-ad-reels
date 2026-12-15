---
name: premiere-social-reframe
description: Create vertical (9:16), square (1:1), portrait (4:5) and other platform versions of an Adobe Premiere Pro sequence without touching the master edit. Clones and resizes with reframe_sequence, optionally applies Premiere's Auto Reframe effect, keeps faces, action and titles inside platform safe zones, checks frames visually with preview_frame, and exports each version. Use for TikTok, Instagram Reels, YouTube Shorts, Instagram or LinkedIn feed versions, cutdowns, or any "make this vertical / square" request in Premiere.
---

# Premiere Social Reframe

Make platform versions of a Premiere sequence with this plugin's `premiere-pro` tools. **Derive every
version from the master; never resize, re-cut or overwrite the master itself.**

If Premiere isn't connected (`ppro_status` fails), follow *Setup and recovery* in the `edit-premiere-project`
skill first. Sizes and safe zones per platform are in [references/platform-specs.md](references/platform-specs.md).

## Workflow

### 1. Pin down the source
1. `list_sequences` → identify the master by **id**, not just name (names can repeat). Confirm it with the user
   if more than one could be meant.
2. `update_sequence {sequence: <id>, activate: true}`, then `list_sequences` again: stop if the active id isn't
   the master's id.
3. Agree on the deliverables: which platforms, which shapes (default 9:16 at 1080×1920; 1:1 at 1080×1080;
   4:5 at 1080×1350), and whether any version is a shorter cutdown.

### 2. Record the master
`get_sequence {sequence: <id>}` and keep: frame size, frame rate, duration, every clip's track/index/start/end,
and markers. This is the reference for step 6. Note titles/graphics (MOGRTs) and where they sit; caption
tracks aren't readable through the tools, so ask the user whether the master has captions.

### 3. Create the derivative
`reframe_sequence {sequence: <master id>, name: "<master name> - 9x16", aspect: "9:16"}`
(or `"1:1"`, `"4:5"`, or explicit `width`/`height`; `scale: "fill"` is the default and right for social).

- It clones the master, renames and resizes the clone, scales every video clip so the old frame covers the
  new one, and makes the clone active. Don't duplicate the master yourself first.
- Check the result: `derivative.id` is new, `derivative.width/height` are the target size, and `skipped` lists
  clips it couldn't scale (keyframed Scale). Run `list_sequences` and confirm exactly one sequence was added
  and that it is active.
- One call per shape. Name each version so it sorts next to the master.

### 4. Track the action (optional, recommended for people or moving subjects)
Premiere's **Auto Reframe** effect (`AE.ADBE AEFilterAutoFramer`) tracks the subject and pans the crop.
For each video clip on the **derivative** that shows a person or moving subject:
`add_effect {sequence: <derivative id>, clip: {track, index}, effect: "AE.ADBE AEFilterAutoFramer"}`.

- Analysis runs in the background; wait a few seconds before previewing.
- Once applied, Auto Reframe owns the framing: adjust it through its own params (`Reframe Offset`,
  `Reframe Scale`, `Motion Tracking`) with `set_param` on component `"Auto Reframe"`, not through Motion.
  `get_clip_components` shows current values.
- Skip it for graphics, screen recordings, text slides and static wide shots where a centred crop is right.

### 5. Review and fix the framing
For every clip on the derivative, `preview_frame {sequence: <derivative id>, time: …}` near its start and middle,
plus wherever titles or lower thirds appear. Check against the safe zones in the platform specs:
faces, key action and all text must be inside the safe area and not cut by the frame edge.

Fix what's off on the derivative only:
- Subject off-centre (no Auto Reframe): `set_param {component: "Motion", param: "Position", value: [x, 0.5]}`.
  Position is the clip's centre in the new frame, normalised to the frame width. To centre a subject that sits
  at fraction `s` across the source (0 = left edge, 1 = right edge): `x = 0.5 + (0.5 − s) × k`, where `k` is the
  clip's width in frame widths after `reframe_sequence` fill from 16:9: **3.16** for 9:16, **2.22** for 4:5,
  **1.78** for 1:1. Example: subject on the left third (s ≈ 0.33) in 9:16 → `x ≈ 1.03`. Keep `|x − 0.5| ≤ (k − 1) / 2`
  or the clip's edge shows.
- Subject moves: `keyframes` on Motion › Position at the clip's key moments.
- Too tight or loose: Motion › `Scale` (percentage; don't go below the fill value or bars appear).
- Titles and lower thirds: move them into the safe area with `set_param` on their Position params, or ask the user
  to adjust text in the Essential Graphics panel if the MOGRT text needs re-wrapping.
- Preview again after each fix. If a shot can't be framed well (two speakers at opposite edges, wide text on
  screen), **list it for the user** with its time instead of accepting a bad crop.

### 6. Validate the timeline
`get_sequence {sequence: <derivative id>}` and compare with step 2: same clip count, starts, ends and duration
(unless a cutdown was requested). Then `get_sequence` on the master to confirm it is unchanged.

### 7. Export and verify
- `export_sequence {sequence: <derivative id>, output_path: "<folder>/<name>.mp4", preset: "h264"}` to a
  **new** path; never overwrite an existing file or the master's export. Use `h264_high` or a user-supplied
  `.epr` if the platform needs higher bitrate.
- `mode: "now"` returns the file size: treat 0 bytes or an error as a failed export. With `mode: "queue"`
  report the job as queued in Media Encoder, not done.
- If `ffprobe` is available, check width, height and duration of the file with it before reporting success.

## Guardrails
- Never modify the master sequence or overwrite any export.
- Stop if an activation or readback shows a different sequence id from the one you meant to change.
- One derivative per shape; reuse it for fixes rather than creating new copies.
- Safe-zone checking is visual; the tools draw no guide overlays. Say so when reporting.
- Report clips you skipped or flagged, with times, so the user can fix them by hand.
- Remind the user each step is undoable in Edit › Undo and that you haven't saved the project unless asked.

---
Adapted from the `premiere-social-reframe` skill in
[ayushozha/AdobePremiereProMCP](https://github.com/ayushozha/AdobePremiereProMCP) (MIT), rewritten for this
plugin's tools. See THIRD_PARTY_NOTICES.md.
