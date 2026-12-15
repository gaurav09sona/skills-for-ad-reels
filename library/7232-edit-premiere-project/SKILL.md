---
name: edit-premiere-project
description: Inspect, edit and export Adobe Premiere Pro projects through this plugin's premiere-pro MCP tools. Covers project and media discovery, importing, rough cuts, trims and splits, transcript-based edits (remove filler or a phrase), effects, motion and keyframes, transitions, MOGRT titles, markers, frame previews and exports. Use whenever the user asks to do anything in Premiere Pro or to a Premiere project, sequence, timeline or clip, or when a premiere-pro tool call fails because Premiere isn't connected.
---

# Edit Premiere Project

Drive a running Adobe Premiere Pro through the `premiere-pro` MCP tools (in Claude Code they appear as
`mcp__plugin_premier-ai-plugin_premiere-pro__<tool>`). Keep the user's project safe, make only the changes
they asked for, and check every change with a follow-up read.

For tool arguments, conventions (seconds, clip and item references, params) and the limits of
Premiere's UXP API, read [references/tools.md](references/tools.md) before the first edit.

## 1. Establish a live session

1. Call `ppro_status`. It reports the connection, the open project and the active sequence.
   - An error saying Premiere Pro is not connected → go to **Setup and recovery** below. Don't attempt edits
     until `ppro_status` returns `connected: true`.
   - `project: null` → ask which project to open, then `open_project`.
2. Look before you edit:
   - `list_sequences` → which sequences exist and which one is active.
   - `get_sequence` → tracks, clips with their `{track, index}` addresses, markers, duration.
   - `list_project_items` → media and bins, with ids and bin paths.
3. Name the sequence you are about to change back to the user when it isn't obvious.

## 2. Editing rules

- **Read first.** Get clip addresses from `get_sequence` and item ids from `list_project_items`, not from
  guesses. Clip indices shift after inserts, ripples and removals, so re-read before the next edit.
- **Ask before destructive or hard-to-reverse steps:** `remove_clips` or `remove_range` on the user's own
  edit, overwriting an existing export file, `save_project` over the user's project file, and
  `open_project` (switches away from the current project).
- **Work on a copy when generating an edit.** For a new cut, assembly or variant, build a new, clearly named
  sequence (`create_sequence`, or `reframe_sequence` for a resized copy) instead of rewriting the active one,
  unless the user asked to change that sequence.
- **Errors stop the flow.** If a tool returns an error, don't repeat the same call. Read the message,
  re-inspect the state (`get_sequence`, `get_clip_components`), fix the arguments, then retry once.
- **Verify every change** with the narrowest read that proves it: `get_sequence` for timing and placement,
  `get_clip_components` for effects and params, `preview_frame` for anything visual (titles, framing,
  color, opacity). Report what you verified, not what you intended.
- **Undo is available.** Every editing tool runs as one named step (`MCP: …`) in Premiere's **Edit › Undo**;
  `split_clip` and `remove_range` can take two or three. Tell the user this after bigger changes.
- Use `run_uxp_script` only when no tool covers the task, and follow the rules in its description
  (create actions inside `lockedAccess`, re-fetch wrappers after an edit).

## 3. Common workflows

**Rough cut from media**
`import_files` (into a bin) → `create_sequence {name, from_items}` (matches the first clip's settings and lays
the clips out in order) → `place_clip` / `modify_clip` / `split_clip` to tighten → `get_sequence` to confirm.

**Transcript edit (remove a phrase, filler words, a tangent)**
`transcribe` (on the item or the timeline track) → `get_transcript {find: "…"}` → confirm the passages with the
user → `remove_range {start, end}` for each, **latest first** so earlier times stay valid → `get_transcript`
again to check that the cut reads cleanly.

**Effects, motion and keyframes**
`list_effects {filter}` → `add_effect` → `get_clip_components` (param names and current values) →
`set_param` with a `value`, or `keyframes` for animation. Motion `Position` is normalised `[x, y]` in 0–1,
`Scale` is a percentage. Check the result with `preview_frame`.

**Transitions:** `add_transition {clip, transition, position, duration}`. The API reports transitions only as a
count per track.

**Titles and graphics:** `insert_mogrt` with a `.mogrt` path (Premiere's built-ins live in
`/Applications/Adobe Premiere Pro <year>/Adobe Premiere Pro <year>.app/Contents/Essential Graphics/`).
On Premiere 26.5 the text itself can't be set through the API; set the other params and tell the user to type
the text in the Essential Graphics panel.

**Markers:** `add_marker` / `remove_marker` (indices from `get_sequence`).

**Export:** `export_sequence {output_path, preset}` with a shortcut (`h264`, `h264_high`, `prores422`,
`prores422hq`, `prores4444`, `wav`, `mp3`, `gif`) or an absolute `.epr` path. `mode: "now"` renders in Premiere
and returns the file size; `mode: "queue"` hands the job to Adobe Media Encoder, so report it as queued, not
finished. Choose a new file name rather than overwriting.

## 4. Setup and recovery

The MCP server reaches Premiere through a small UXP plugin, **Premiere MCP**, that runs inside Premiere Pro
(macOS, Premiere 25.6 or later).

1. Make sure Premiere Pro is running with a project open.
2. Install or reinstall the UXP plugin (no Premiere restart needed):
   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/install-premiere-plugin.sh"
   ```
3. In Premiere, **Window › UXP Plugins › Premiere MCP** shows the connected Claude sessions and recent commands.
   The plugin rescans every 3 seconds, so call `ppro_status` again after a few seconds.
4. Still not connected:
   - No premiere-pro tools at all: the MCP server didn't start. It needs Node.js 22+;
     `scripts/start-server.sh` searches PATH, nvm, Volta, fnm, asdf and Homebrew, or uses `PREMIERE_MCP_NODE`.
     Check `/mcp` for the server's error, then restart the session.
   - Plugin log: `~/Library/Logs/Adobe/Adobe Premiere Pro <year>/UXPLogs_*.log`, lines prefixed `[premiere-mcp]`.
   - "No free port in 47650-47659": each Claude session uses one port; close unused sessions.
   - Connection refused with "bad token" in the log: the plugin and server read the shared secret
     `~/Library/Application Support/premiere-mcp/token`. Don't edit or print it; reinstall the plugin (step 2)
     and restart the Claude session.
   - "did not respond within …": Premiere is busy (export, modal dialog). Ask the user to dismiss dialogs;
     the command may still have completed, so re-read state before retrying.

---
Adapted from the `edit-premiere-project` skill in
[hetpatel-11/Adobe_Premiere_Pro_MCP](https://github.com/hetpatel-11/Adobe_Premiere_Pro_MCP) (MIT), rewritten for
this plugin's tools. See THIRD_PARTY_NOTICES.md.
