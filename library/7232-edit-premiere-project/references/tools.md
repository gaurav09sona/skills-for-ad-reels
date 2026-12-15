# premiere-pro tools: reference

## Tools by area

| Area | Tools |
| --- | --- |
| Status / project | `ppro_status`, `list_project_items`, `import_files`, `create_bin`, `rename_item`, `save_project`, `open_project` |
| Sequences | `list_sequences`, `get_sequence`, `create_sequence`, `update_sequence`, `reframe_sequence` |
| Rough cut | `place_clip`, `modify_clip`, `split_clip`, `duplicate_clip`, `remove_clips`, `remove_range` |
| Effects & motion | `list_effects`, `get_clip_components`, `add_effect`, `remove_effect`, `set_param`, `add_transition` |
| Transcript | `transcribe`, `get_transcript` |
| Titles, preview, export | `add_marker`, `remove_marker`, `insert_mogrt`, `preview_frame`, `export_sequence` |
| Escape hatch | `run_uxp_script` |

Read-only: `ppro_status`, `list_*`, `get_*`, `preview_frame`. Everything else changes the project.

## Conventions

- **Times are seconds.** Sequence time for timeline tools, source time for project items. Edit points snap
  to frames. `remove_range` widens to whole frames so a phrase found in the transcript goes completely.
- **Sequences** are an id or exact name; omitted means the active sequence.
- **Clips** are `{ "track": "V1", "index": 0 }` (0-based order on the track, as `get_sequence` lists them) or
  `{ "track": "A1", "time": 12.5 }` (the clip under that sequence time). V1 is the bottom video track.
- **Project items** are an id, a bin path (`"Footage/interview.mp4"`) or a unique name.
- **Params** are found by component and display name; `get_clip_components` lists them. Motion `Position` is
  normalised `[x, y]` in 0–1 (`[0.5, 0.5]` is centre, `[0, 0]` top-left). Colors are `"#rrggbb"` or
  `[r, g, b(, a)]` in 0–1. Keyframe times are sequence seconds inside the clip.
- **Linked audio/video** follows moves, trims, splits and removals by default (`linked: true`). The API has
  no link info, so partners are clips with the same source, start and end.
- **Undo:** each mutating call is one `MCP: …` step in Edit › Undo (`split_clip` two, `remove_range` up to three).

## Limits of Premiere's UXP API (Premiere 26.5)

- **No razor.** `split_clip` clones the clip into itself as an insert edit, which cuts it, then removes the
  clone. Both halves keep their effects.
- **Actions must be created inside `lockedAccess`**, and wrappers such as `SequenceEditor` and tracks go stale
  after an edit. The tools handle this; custom `run_uxp_script` code must too.
- **Transitions** can be added, but are reported only as a count per track.
- **MOGRT text** (`Source Text`) can't be edited on 26.5. `insert_mogrt` sets other params and reports text
  overrides as unsupported.
- **Captions** aren't readable or editable through the tools; check caption tracks visually or ask the user.
- Immediate exports fire no encoder events, so `export_sequence` waits until the output file stops growing.
- `reframe_sequence` resizes the frame and scales clips; it doesn't run Premiere's Auto Reframe analysis.
