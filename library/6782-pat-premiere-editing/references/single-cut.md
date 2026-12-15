# Capability 1: project navigation and one cut

Status: demonstrated in native Premiere on 2026-09-10; agent visually verified; Pat's approval pending. This records an experiment, not an approved editing preference. The cut time was chosen for demonstrating control, not editorial merit.

## Exact observed procedure

1. Connected using CUA `cua.getApp("Adobe Premiere Pro 2026")`. Home showed recent projects. Clicked the visible `GPT 6 Astra_Premiere_9.8.26` recent-project row. Verified the opened project's full path in the window state.
2. Cmd+Shift+S opened Save Project. After observing the dialog, set its Save As field to `ASTRA Skill Lab - Single Cut 2026-09-10` and clicked Save. The copy was created in the original project's Premiere folder.
3. Save As left a floating Effects panel foregrounded. Shift+3 brought the sequence timeline and Program monitor forward. Cmd+Shift+3 did not accomplish timeline focus; it is not the demonstrated shortcut. Verified the new project path and active `0.0 - 0.4 PAUSECUT v1` sequence before editing.
4. Clicked the timeline's timecode at its screenshot position. Observed the new editable field, typed `00:02:15:00`, pressed Return, and verified that time in both timeline and Program monitor. The playhead was inside an existing V1/A1 clip, not on an existing edit.
5. With timeline focus confirmed, pressed Cmd+K once. Screenshot showed new boundaries on V1 and A1 at the playhead. The project acquired an unsaved asterisk. Duration remained `00:02:22:31`.
6. Cmd+S removed the asterisk. Clicking the new short video segment immediately right of the playhead visibly outlined that segment and its audio counterpart. Left the saved project open at the cut for Pat's inspection.

No media was removed and no gap was introduced. Paired selection is observed; it does not independently prove the persistent linking property. No playback/listening review or frame-rate inspection was performed in this demonstration.

## Evidence location

Practice project: `/Volumes/Pat Samsung/Personal/YouTube 2026/GPT 6 Astra_Premiere_9.8.26/Premiere/ASTRA Skill Lab - Single Cut 2026-09-10.prproj`

Original project: same directory, `GPT 6 Astra_Premiere_9.8.26.prproj`.

Before and after native screenshots are in the training conversation. The added cut is at `00:02:15:00` in sequence `0.0 - 0.4 PAUSECUT v1`.

## Orientation observed, not yet a tested button map

Program monitor above timeline; Source tab next to Program. Video tracks above audio tracks; tool strip left; audio meters right. A separate floating panel group exposed Effects, Essential Sound, Properties, Effect Controls, Graphics Templates, MCP Bridge, and Text. Their presence does not establish tested operation. Use fresh observations when mapping controls; do not encode this layout's coordinates as universal positions.

## User-requested restoration

Pat subsequently requested a copy and explicitly asked to undo the cut and make no further cuts. The demonstration had already been performed in the Save As practice copy above. Used native Edit > Undo once; visually verified the new V1/A1 boundary at 00:02:15:00 disappeared and the continuous clip was restored. Cmd+S saved the restored copy (no unsaved asterisk); duration remained 00:02:22:31. The saved practice project no longer contains the demonstration cut. Pat gave positive feedback but further cutting is not authorized by that feedback. Await his next direction before making additional timeline edits.
