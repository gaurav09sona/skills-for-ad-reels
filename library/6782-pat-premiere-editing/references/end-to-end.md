# End-to-end numbered OBS edit

Executed 2026-09-11 in the existing Premiere project, new sequence `ASHER FULL EDIT - 0.0-1.45`. Pat authorized the entire edit using the demonstrated capabilities. This full edit awaits his editorial feedback.

## Assembly and source audit

Read the numbered media inventory before importing. Treat `1.10` as section 1, take 10, not a decimal or lexical successor to 1.1. This job contained 55 numbered recordings: 0.0–0.8 and 1.0–1.45. Ordinal-prefixed symlinks in a dedicated import folder let the Project bin display numeric ordering while preserving original filenames/media. Keep the links and original media available for relinking; they are not a media consolidation.

Create a new sequence in the same project, preserving existing sequences. The user's custom Alt+C created the selected-media sequence. **Do not assume the resulting timeline follows the bin display order.** Five blocks were appended out of order in this test despite ordered names. Check every contiguous source block before editorial work. A saved, read-only project XML audit can verify source order and track boundaries; do not rewrite the project XML to edit.

Verified native correction for an out-of-order block: set In at its first frame and Out at its last included frame, deselect clips by clicking empty timeline, Copy the marked range, Extract (apostrophe in this keyboard layout), set the destination playhead, then Paste Insert (Cmd+Shift+V). Confirm duration unchanged and both video/audio moved together. Clear In/Out with Option+X afterward. Check the destination against the timeline after extraction, since later points shift.

## Required addition after this demonstration

Pat subsequently required a full [waveform cleanup pass](waveform-cleanup.md) after text-based editing. The saved edit described here did not receive that pass. Future full edits must inspect and audition residual gaps inside clips, split around unwanted silence, ripple-delete the isolated segment, and verify every join before adding finishing layers.

## Transcript and editorial pass

Wait until all sources finish native transcription (55 completed here). Use the pause procedure, repeat fresh Pauses searches until No results. Initial passes went 462 → 371 → No results. Subsequent phrase edits exposed more pauses; recheck after the bad-take pass. Restore Text afterward.

Prefer Text panel ellipsis → Export → Export to text file for a full sequence transcript with current timeline times. The export submenu can open to the left; wait for it and inspect it. Maximizing Text helped expose it reliably in this job. Refresh the native app state after save dialogs close before clicking the editor again.

An earlier export attempt failed, so a read-only source-transcript extraction was used to identify candidate retakes. Such decoded text may contain binary artifacts and incomplete numbers: never treat those as spoken mistakes or reliable cut timings. The final native text export succeeded and was reread. Native export is the preferred review artifact.

Search exact abandoned phrases, inspect surrounding paragraphs and result count, then use **single-result Extract/Delete**. Delete All is appropriate for verified pauses, not repeated words whose later occurrences may be intentional. Search punctuation and paragraph boundaries matter. A blank/stale transcript immediately after deletion is a rendering delay: refresh before repeating a mutation.

Preserve tutorial playback and deliberate examples of repeated bad takes. In this video Pat quotes bad takes while demonstrating how the agent finds them; those repetitions are content. Remove actual incomplete takes in the surrounding narration. Entire retakes removed here: 0.0 (kept completed 0.1 hook), 1.5 (kept 1.6), 1.14 (kept 1.15). Numerous shorter abandoned/repeated phrases were removed natively. Reread the exported sequence transcript after cleanup, including clip joins and isolated syllables. Program/timeline In–Out extraction handled isolated fragments that were unsuitable for phrase search.

Finish transcript cutting before overlays when possible. When late ripple edits occur, verify all unlocked finishing tracks shifted with dialogue. Here the final read-only audit confirmed 384 V1 edits and 384 A1 edits with identical boundaries, no V1 gaps, and 52 retained source blocks in ascending numeric order. A2/A3 were empty.

## Talking-head finishing example

Identify footage visually rather than trusting an uncertain filename. 0.4 was the full talking head. Final span: **02:40:42–03:00:11** at nominal 60 fps. Its tail contains a baked screen transition, so keep camera treatments off that transition.

- **02:43:41–02:47:33:** native V3 `LINK BELOW`, copied from the verified text example and edited with the actual Type tool. Use Cmd+A only after confirming character-edit mode (red character selection), not merely the graphic bounding box. Bodoni 72 Book, 200, white, centered at 1920,1728. Native Text Animator: 48-frame entrance; Custom Bezier Ease In 60, Out 80; Fade 100, Distribution 40, Variation 0, Push Position 0,36; Word mode, Word Bias 10, Line Bias 18, Motion Blur 35. Other push dimensions zero. Individual-word reveal, full phrase, and end frame inspected.
- Same span V2 adjustment layer: Transform Scale 100→105 over 82 frames, then hold; eye-level Anchor/Position 1920,500. Copied the verified eased push. Inspect face headroom and eye guide after placement.
- **02:52:34–02:55:34:** three-second video-only cutaway from Pat's own `1.30` screen recording, source 00:05:00–00:07:59 inclusive. This shows Premiere while narration describes navigating Premiere. Mark Source In/Out, drag the Source **Video Only** filmstrip to V2 at the verified playhead with snapping. Native 4K media used Scale 100; narration underneath stayed intact. Both boundaries were inspected before late ripple edits and alignment audited afterward.
- **02:55:34–02:57:42:** static 105% tighter return after the B-roll. Copy adjustment layer, trim to the next V1 cut, place at a held 105% frame, disable Scale animation and confirm removal of keyframes; verify the resulting static value remains 105. Eye-level anchor retained. Return to wide on the next cut.

Timecodes describe this executed edit, not reusable fixed placements. Match future text/B-roll to narration and trim finishing layers to actual cuts.

## UI reliability

Refresh after panel/workspace resizing. Program timecode moves when panel height changes; one paste landed at the wrong time because a stale coordinate was used, and was immediately undone. Timeline timecode is useful, but first click may only focus the panel—verify the displayed destination before pasting. The actual Type tool button worked where an assumed T shortcut did not. Zoom with the observed timeline navigator handles when custom keyboard shortcuts differ; do not confuse those handles with the work-area bar.

## Verification and review boundary

Saved duration **00:27:09:51**, down from approximately **00:48:36:39**. Originals and earlier practice sequences preserved. Agent verified the full transcript review, source ordering, dialogue video/audio boundary agreement, finishing-layer ranges, and representative Program frames. This does **not** establish a complete real-time audio listening pass or export playback validation; neither was performed. Leave the timeline on the talking-head example for Pat's feedback. No final video export was requested.
