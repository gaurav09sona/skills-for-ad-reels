# B-roll: yt-dlp to a native Premiere overlay

## Status and demonstrated result — 2026-09-11

Pat requested an arbitrary downloaded video as a workflow demonstration. Executed in `ASHER PRACTICE - PUSH AND TEXT`, 3840×2160, 60 fps, total duration 00:00:17:28. NASA footage on V2 starts 00:00:08:00 and ends at the exclusive boundary 00:00:11:00. Original V1 and A1 edit remains beneath it; no new audio was added. The previous adjustment-layer and text examples remain earlier in this sequence. Project saved. Awaiting Pat's feedback; this example is not a claim of contextual B-roll selection or a full listening/export review.

## Download and retain the source

Official source page: https://science.nasa.gov/resource/video-majestic-planet/
Embedded YouTube source: https://www.youtube.com/watch?v=WFIbPpRmtaE
The selected shot is Sarychev Peak eruption, Kuril Islands, June 2009, International Space Station, with attribution baked into the image. Preserve those source details alongside media.

`yt-dlp` and `ffmpeg` were available in `/opt/homebrew/bin`. The initial unauthenticated request returned HTTP 403. Pat had authorized browser-cookie use. This retry worked (run from a folder containing a B-roll directory):

```sh
yt-dlp --cookies-from-browser chrome --no-playlist -f 'bv*[ext=mp4][height<=1080]/b[ext=mp4]/best' --download-sections '*00:10-00:18' --force-keyframes-at-cuts -o 'B-roll/NASA - Majestic Planet sample.%(ext)s' 'https://www.youtube.com/watch?v=WFIbPpRmtaE' > 'B-roll/download.log' 2>&1
```

Use normal unauthenticated access first where possible; use browser cookies when authorized and required. Do not copy cookie values into skill notes or chat. Logs can contain signed download URLs, so inspect only necessary error summaries. Format availability and browser authentication can change; inspect actual output before import.

ffprobe confirmed H.264, 1280×720, 60000/1001 fps, 8.008 seconds, video only (no audio). This is a 720p workflow sample, not native 4K. Keep the existing 60fps sequence settings. Imported media was copied to the stable project-adjacent path:

`/Volumes/Pat Samsung/Personal/YouTube 2026/GPT 6 Astra_Premiere_9.8.26/B-roll/NASA - Majestic Planet sample.mp4`

The workspace also has a copy under its own B-roll folder. Do not move the imported file after saving without relinking it.

## Native import and source trim

1. Focus Project panel, Command+I. Inspect the file picker. In this session Command+Shift+G did not open Go to Folder reliably. Navigating the visible B-roll folder and file using their exposed AX secondary action `Open Finder item` succeeded. Refresh AX after navigation. Confirm the named asset appears in Project.
2. Select the asset and use Shift+O to open it in Source. Verify the Source tab names the imported asset. The beginning of the downloaded section included a black “Fire” title card; do not blindly use its first seconds.
3. Double-click Source timecode, observe the selected field, then enter `00:00:03:00` and Return. Focus the Source tab and press I. Verify the marked range starts at three seconds.
4. Enter `00:00:05:59`, focus Source, and press O. The source range duration displayed `00:00:03:00`. Source Out is inclusive. Screenshot showed actual eruption footage at both selected endpoints.

## Overlay without disturbing dialogue

1. Keep Timeline visible. Use the horizontal timeline navigator's end handle to change zoom if key-name mappings are unavailable. Literal backslash/minus and guessed named variants were rejected by this CUA runtime; do not repeatedly retry them.
2. Enter sequence timecode `00:00:08:00`. Drag Source monitor's **Drag Video Only** filmstrip icon to empty V2 near the playhead. Inspect the actual clip position. In this trial the first drop landed slightly early; at closer zoom, dragging the body of the clip to the playhead aligned the start exactly. Snapping can choose nearby edit boundaries, so a plausible drop is not verification.
3. Select the new timeline clip and click **Properties > Transform > Fill** (named in AX). Initial Scale 100% produced a small picture over the talking head. Fill changed uniform Scale to 300%, Position 1920,1080, source Anchor Point 640,360, Rotation 0, Opacity 100. This matches the 1280×720 media to 3840×2160. The small baked source border and credit were retained.
4. Inspect Command+R **Clip speed / duration** without modifying it: Speed 100%, Duration `00:00:03:00`, Ripple edit off. Cancel. For actual source trimming, use In/Out or edge trims; do not change speed to obtain a shorter B-roll excerpt.
5. Confirm the source has no audio stream and no new audio clip was added. Existing A1 waveform/edit remains in place under V2. For future sources containing sound, use video-only insertion unless source sound is wanted.

## Verification actually performed

- Program at 00:00:08:00: full-frame eruption B-roll.
- One frame before, 00:00:07:59: talking head, no B-roll.
- Program at 00:00:10:59: eruption B-roll.
- Program at 00:00:11:00: talking head again.
- Speed / duration: normal speed and exactly three seconds.
- Sequence total stays 00:00:17:28; V1/A1 remain under the overlay.
- Command+S saved the project; leave Program and Timeline visible for feedback.

Reusable locators are panel names, controls, observed field values, and outcomes, not stored pixel coordinates or AX IDs. Refresh native state after modal dismissal before further coordinate actions: an immediate follow-on coordinate action after Cancel produced a window-position error in this test.
