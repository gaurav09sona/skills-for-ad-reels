# Premiere accessibility and control map

Inspected September 11, 2026 using native CUA on macOS, bundle `com.adobe.PremierePro.26`. This is partial verified coverage, not a claim that every button works. Pat explicitly authorized moving on to button exploration and creating a test sequence.

## Saved test sequence

Project: `/Volumes/Pat Samsung/Personal/YouTube 2026/GPT 6 Astra_Premiere_9.8.26/Premiere/ASTRA Skill Lab - Single Cut 2026-09-10.prproj`.

On resuming, active sequence was `FINAL`, not the previous day's `0.0 - 0.4 PAUSECUT v1`. Observed FINAL as 3840×2160, 60 fps, duration 00:03:52:48 in the Project List view. Duplicated FINAL using Edit > Duplicate, producing FINAL Copy 01. Renamed it `ASHER TEST - DO NOT EDIT` and saved. Screenshot verified both original and duplicate rows with matching displayed format and duration. No cuts made. Opening the duplicate in the timeline remains unverified; the last observed active timeline was FINAL. Before any test edit, verify the active timeline is ASHER TEST - DO NOT EDIT.

Working duplication route despite failed coordinate clicks in a floating Project panel:
- Shift+1 focused Project. Clicked AX List View; it switched from thumbnails to metadata rows.
- Project rows still were not named AX objects. Tab/Home/Down landed on the bin's inline name field; Escape left editing, and Down selected FINAL. Use screenshots to verify selection, not a fixed key count.
- Clicked AX Edit menu then Duplicate. New row FINAL Copy 01 appeared selected.
- Return exposed a named editable UI_HotText containing FINAL Copy 01. Typed the full test name, Return, Cmd+S. Sorting/focus moved afterward, so reacquire selection before further commands.
- Shift+F10 did not open a context menu here. Escape did not dismiss one native menu; its exposed Cancel secondary action did.

## What the tree includes

The tree describes the current foreground window/panel, not a complete project model. Numbers are transient action targets. They can be renumbered after menu or window changes. Typical fields: role, description, current value, disabled/selected state, settable status, secondary actions. Many tab values read off even when visible; don't infer active sequence from that flag alone.

| Surface | Observed named AX entries | Gaps and action implications |
|---|---|---|
| Application | Project path in main window, unsaved asterisk; Premiere/File/Edit/Clip/Sequence/Markers/Graphics and Titles/View/Window/Help menus | Floating panel window title can be empty. Verify project via Project tab plus main window when possible. |
| Menus | Expanded items and nested submenus; enabled/disabled state; dispatchMenuSelection IDs | This is command availability, not proof of successful execution. Menu state depends on selection/focus. |
| Project panel | Search, New Bin, New Item choices, List/Icon/Freeform View, Sort Icons choices, Automate to Sequence, Clear, writable indicator | Neither thumbnails nor unselected list row names were exposed. Selected metadata cells and inline rename fields appeared dynamically. Screenshot plus keyboard selection was required. |
| Program monitor | Current and duration timecodes, zoom options, playback resolution, Settings, In/Out, Go to In/Out, marker, frame steps, Play/Stop, Loop, Lift, Extract, Export Frame, Proxies, Comparison View, Mute, Search Similar Frames, Button Editor | Picture, guides, playhead geometry, and monitor manipulation handles are visual. Generic UI_Button entries also occur. |
| Timeline | Sequence tab/title, Close, panel menu, timecode, display settings, linked selection, snap, nests toggle, caption visibility menu | Clip bodies, edit edges, waveforms, empty gaps, rulers and precise source/target track mapping were not named clip objects. Need screenshot inspection. |
| Track headers | Lock, Sync Lock, Output, Mute, Solo, voice-over record, Show Keyframes, previous/add/next keyframe | Same labels repeat by track. Associate each with screenshot position and track before changing it. Some toggles lack an explicit state value. |
| Tool strip | Selection, Track Select Forward, Ripple Edit, Razor, Slip, Pen, Rectangle, Hand, Type, selected/not selected states | Two tools were only ToolPictureButtonRich. Their identities are unresolved, not confirmed from their proximity. Hidden tool variants need fresh flyout inspection. |
| Panel group | Effects, Essential Sound, Properties, Effect Controls, Graphics Templates, MCP Bridge, Text tabs | Tabs alone do not prove inner controls are accessible. Those inner controls were not inspected in this pass. |
| Window menu | Workspaces, native panels, Extensions, UXP Plugins, active Projects/Timelines/Program/Source entries | Third-party extension names are visible, but their internals and operations have not been tested. |
| Native Save dialog, prior demonstration | Filename, destination popup, file rows, Save/Cancel, Open Finder item secondary action | This is richer than the custom Project list. Do not extrapolate native-dialog row access to all Premiere panels. |

## Control families and where to find them

The meanings below combine current UI labels and Adobe documentation. Unless listed in the executed section, they are orientation knowledge, not procedures proven on this machine.

### Project and workspace

Shift+1 / Window > Projects opens the asset collection. List View emphasizes metadata; Icon View emphasizes thumbnails; Freeform arranges assets spatially. Search filters bin contents; New Bin organizes assets; New Item offers sequences, adjustment layers, transparent video, mattes and other generated media. Duplicate applies to the selected project item. Do not confuse sequence duplication with Save As of a whole project.

Window > [panel] is the explicit route to a named panel. Workspaces are layouts of panels and floating windows. Current custom workspace was Editing NEW. Avoid encoding absolute screen coordinates as the map: window placement changes them.

### Source and Program monitor

Source prepares individual media; Program previews the active sequence. Both provide timecode, transport, range markers and viewing controls. Source Insert/Overwrite places prepared media; Program Lift/Extract removes a marked range, with Extract closing the range. These are edit commands, not playback controls. Export Frame produces a still. Zoom changes viewing magnification; playback resolution changes preview quality. Neither is the sequence frame size. Button Editor customizes the transport strip. [Adobe monitor overview](https://helpx.adobe.com/premiere/desktop/get-started/source-and-program-monitor-adjustments/about-source-monitor-and-program-monitor.html).

### Timeline tools

Selection chooses and manipulates items. Track Select selects a run of clips. Ripple trims and closes the resulting gap. Razor splits a clip. Slip changes the source portion while keeping its timeline duration. Pen manipulates keyframes/connector lines. Shape and Type create graphics. Hand pans the timeline. Adobe also documents Generative Extend; the generic AX tools were not individually identified. Tool modifiers can change behavior, so don't infer a modifier action from the base icon. [Adobe tools reference](https://helpx.adobe.com/premiere/desktop/get-started/tour-the-workspace/tools-panel-and-options-panel.html).

Track lock protects a track from edits; output affects whether video is shown; Mute/Solo govern audio auditioning. Snapping aids alignment. Linked Selection affects how linked components select together; it does not create a link. Track targeting and source patching need a separate practical check before insertion or multitrack edits.

### Properties, effects, color, audio, text

| Panel route via Window | Purpose / controls to inspect next | Current verification |
|---|---|---|
| Properties | Contextual clip position, scale, anchor, rotation, opacity, Fit/Fill, Crop, Speed | Menu/tab exposed only; Adobe documents these controls. |
| Effects | Find and apply effects/transitions; search and effect categories | Tab exposed; inner list not inspected this pass. |
| Effect Controls | Applied effects, property values, animation/keyframes | Tab/menu exposed; inner controls not inspected. |
| Lumetri Color / Lumetri Scopes | Correction/grading controls and signal measurement | Menu exposed; no color changes tested. |
| Essential Sound | Clip audio classification and processing controls | Tab/menu exposed; no processing tested. |
| Audio Clip Mixer / Audio Track Mixer / Audio Meters | Clip vs track mixing and levels | Menu exposed; no fader/meter measurement test. |
| Text | Transcript, captions, and text editing | Tab/menu exposed; no transcript edit tested here. |
| Graphics Templates | Browse reusable motion graphics | Tab/menu exposed; no template application tested. |
| Markers / History / Info / Metadata | Navigation annotations, edit history, clip information | Menu exposed; contents not yet inspected. |
| Media Browser / Search | Media discovery/import and search | Menu exposed; no import performed. |
| Sequence Index | Searchable table of sequence assets, filtering, jump-to-item, CSV export | Menu exposed; potentially useful alternative to visual clip selection, AX rows unverified. |
| File > Export > Media | Output filename/location, format/preset, range, video/audio/captions, Export or Media Encoder | Documentation reviewed; export UI not opened this pass. |

## Executed in this pass

- Shift+1 Project focus; List View AX click; keyboard project selection.
- Edit > Duplicate; inline rename; Cmd+S. Saved named copy verified visually.
- Opened Edit, Clip and Window menus and read enabled/disabled commands.
- Exposed Cancel secondary action closed a menu that Escape did not dismiss.

## Timeout history and next checks

Coordinate clicks in the floating panel returned windowNotFoundAtPosition; AX clicks and keyboard navigation still worked. A subsequent Window > Workspaces > Editing click returned timeoutReached. Further state/screenshot calls, getApp reconnect, and a fresh CUA runtime all timed out. This does not prove whether Premiere itself is frozen or the AX bridge is stalled; the workspace change is not verified. No forced quit or preference reset performed.

When responsive, first confirm active project, select the saved ASHER TEST sequence and open it in Timeline. Then inspect Sequence Index for accessible clip rows, each panel's inner controls with and without a selected clip, tool flyouts, Program Settings/Button Editor, timeline display options, and export dialog (without exporting). Save observed results and separately obtain Pat's approval. Pat later narrowed the scope to important controls, not an exhaustive all-buttons audit; select subsequent checks based on the capability being learned.

## Documentation used

- [Keyboard accessibility and remaining mouse-dependent operations](https://helpx.adobe.com/premiere/desktop/get-started/set-up-accessibility-features/navigate-premiere-using-the-keyboard.html): focus indicated by blue border; panel/dialog keyboard navigation; some operations still need mouse input.
- [Default shortcuts](https://helpx.adobe.com/premiere/desktop/get-started/keyboard-shortcuts/default-keyboard-shortcuts.html): references only; Pat's custom bindings take precedence. Project Return can move field focus; don't assume it opens a sequence.
- [Workspaces](https://helpx.adobe.com/premiere/desktop/get-started/tour-the-workspace/what-are-workspaces.html).
- [Properties controls](https://helpx.adobe.com/premiere/desktop/edit-projects/intro-to-editing/edit-video-using-the-properties-panel.html).
- [Sequence Index](https://helpx.adobe.com/premiere/desktop/organize-media/file-organization/navigate-timelines-with-sequence-index.html).
- [Effect animation](https://helpx.adobe.com/premiere/desktop/add-video-effects/control-effects-and-transitions-using-keyframes/about-keyframes.html).
- [Essential Sound](https://helpx.adobe.com/uk/premiere/desktop/add-audio-effects/adjust-volume-and-levels/audio-editing-with-essential-sound-panel.html).
- [Export](https://helpx.adobe.com/premiere/desktop/render-and-export/export-files/export-video.html).

## Connection recovery and important controls — later September 11

Computer Use `cua.getState()` succeeded; a subsequent `getApp` returned Premiere immediately. Screenshot and AX showed EDITING, confirming that the previously timed-out workspace switch eventually completed. No root cause was established and no restart was required. Do not describe the earlier timeout as a persistent lack of connection or proof that Premiere froze.

In the recovered workspace, some AX target actions led to unexpected menus. The tool also reported user changes during navigation. Cause not isolated; refresh state and verify every result rather than trusting labels/indices alone. Keyboard focus shortcuts worked reliably in the checks below.

| Important control | Stable locator / tested route | Actual verification |
|---|---|---|
| Project assets | Shift+1, Window > Projects | Focus moved to current Project/bin group; it does not necessarily return to root Project. |
| Effect Controls | Shift+5; Window > Effect Controls | Tab foregrounded, blue panel border, “no clip selected.” Parameter controls require a selected clip. |
| Timeline | Shift+3; named sequence tab | Timeline focus preceded tool activation. Verify sequence name before edits; current was FINAL. |
| Razor | C; Tools > Razor Tool | AX changed Razor to Selected, Selection to Not Selected; status bar described splitting. No clip click, so no cut. |
| Selection | V; Tools > Selection Tool | AX changed Selection to Selected and Razor to Not Selected. Restored after test. |
| Program monitor | Shift+4; Program tab | Screenshot showed Program foregrounded and focused. |
| Save / Undo | Cmd+S / Edit > Undo | Previously verified in this training series; save removed asterisk, Undo removed demonstrated cut. |
| Add Edit | Cmd+K with timeline focus | Previously verified and undone; do not execute just to test navigation. |

Essential Sound now exposed its inner empty-selection UI: Dialogue, Music, SFX, Ambience and Auto Tag were named but disabled; No Selection and Preset text appeared. This proves access to those entries only, not processing operation. Current controls can therefore vary with selection as well as workspace.

For exact location, record structural context (e.g., Program transport row, Timeline tool strip, track header beside A1), then use the live screenshot to derive coordinates. A timestamp-specific clip coordinate becomes invalid after timeline zoom/scroll or trimming. A named menu route survives those changes better.


## Important controls tested in ASHER TEST — latest continuation

Opened saved ASHER TEST - DO NOT EDIT by double-clicking its Project row in a fresh screenshot. Verified the active timeline and Program monitor names; duration was 00:03:52:48. Other timelines remained open, so do not use Shift+3 without checking the active sequence.

- D selected the V1 video and A1 audio at 00:02:08:17; white selection outlines appeared. This establishes Select Clip at Playhead behavior on the current targets, not independent proof of persistent linking.
- S switched the magnet button from highlighted to unhighlighted. S again restored its highlighted state. AX text showed no change on either press: snapping requires visual state verification. No drag snapping behavior was tested.
- A named Toggle Track Lock AX entry was clicked. It locked V3, confirmed by the hatched V3 lane, not V1 as initially inferred from tree order. The AX Selected state changed and associated Sync Lock/Output controls disabled. Clicking the same entry restored unlocked V3, removed hatching and re-enabled controls. Never identify tracks just by order of repeated AX labels.
- Window > Sequence Index opened the floating Sequence Index: ASHER TEST - DO NOT EDIT. AX reported 2 of 216 items Selected. Search, filter, Export to CSV, Select in timeline and row-scale slider were named. Rows were generic UI_SubView entries; screenshot showed clip names, V1/A1 tracks, start timecodes, duration and speed. Search click returned cannotClickOffscreenElement; attempted visual fallback was interrupted by outside-state/capture errors. Search and CSV export are not verified.
- Linked Selection AX click visibly removed its highlighted background in the test timeline. Before testing single-component selection or restoring it, Computer Use failed with ScreenCaptureKit error -3811 (audio/video capture failure). Subsequent focus and reconnect attempts also failed. Restoration was initially unverified; the recovery below subsequently confirmed it enabled again.

No cuts, trims or imports were intentionally made. A project unsaved asterisk already existed before these tests; do not blanket Undo to discard it, since other work appeared between observations. Save of the current project was not performed in this continuation.

Track targeting/source patching operational tests remain pending. They require a stable screen and verified target identity; the documented distinction is recorded in the pending notes alongside this skill copy. An external backup was created during the capacity issue. A later check showed 4.7 GiB free internally, so these findings were copied into the installed skill.


## Final recovery and restoration in this pass

Computer Use reconnected. Clicked the named Linked Selection control; screenshot verified its highlighted background restored. No underlying Link/Unlink command was used.

Visually identified the separate V1 header columns in Editing workspace: source patch at the left of the lock column; track target to the right of that lock. Clicked the track target off, verified its blue background disappeared while source V1 stayed blue, then clicked it on. Clicked source V1 off, verified it dimmed while target V1 stayed blue, then clicked it on. Final screenshot showed both restored, snapping highlighted, Linked Selection highlighted and tracks unlocked. These are UI-toggle tests, not proof of Insert/Overwrite or ripple behavior. AX text did not change for these patch/target toggles. Determine columns from current layout; do not preserve the example pixel coordinates as locators.

The important-control pass now covers opening the test timeline, D selection, S snapping state, track-lock state, Linked Selection state, separate source/target toggles, and Sequence Index panel inspection. Deeper editing operations and Index search/export remain untested; do not expand this into all-buttons testing unless requested.
