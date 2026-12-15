# DaVinci Resolve 21 Python API Notes

## Source Priority

1. Local installed README: `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\README.txt` (Resolve 21 local copy checked: last updated 8 May 2026).
2. Local changelog: `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\CHANGELOG.txt` (local copy checked: last updated 5 May 2026).
3. Local module: `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules\DaVinciResolveScript.py`
4. Blackmagic Support Center for the current manual/downloads.
5. Community mirror only when the local README is unavailable: X-Raym's "DaVinci Resolve Scripting API Doc v21.0" gist, last active June 29, 2026 and based on the Resolve scripting README.

## Windows Environment

Expected Resolve 21 paths:

```powershell
$env:RESOLVE_SCRIPT_API="$env:PROGRAMDATA\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting"
$env:RESOLVE_SCRIPT_LIB="C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll"
$env:PYTHONPATH="$env:PYTHONPATH;$env:RESOLVE_SCRIPT_API\Modules"
```

User scripts menu paths:

- All users: `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Fusion\Scripts`
- Current user: `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts`

Put scripts under `Utility`, `Edit`, `Color`, `Deliver`, etc. to control where they appear in Resolve's Workspace > Scripts menu.

If external Python scripts fail with `fusionscript` initialization errors, use a compatible system 64-bit Python installation or run Lua scripts through `C:\Program Files\Blackmagic Design\DaVinci Resolve\fuscript.exe -l lua`. If `Resolve()` or `scriptapp("Resolve")` returns `None`/`nil`, enable external scripting access in Resolve preferences and restart Resolve.

## Minimal Connection

```python
import DaVinciResolveScript as dvr_script

resolve = dvr_script.scriptapp("Resolve")
if resolve is None:
    raise RuntimeError("DaVinci Resolve is not running or scripting is disabled")

project_manager = resolve.GetProjectManager()
project = project_manager.GetCurrentProject()
```

## Core Objects

- `Resolve`: `Fusion()`, `GetMediaStorage()`, `GetProjectManager()`, `OpenPage(pageName)`, `GetVersion()`, `GetVersionString()`.
- `ProjectManager`: `CreateProject(name, mediaLocationPath=None)`, `LoadProject(name)`, `GetCurrentProject()`, `SaveProject()`, `ExportProject()`, `ImportProject()`, folder/database methods.
- `Project`: `GetMediaPool()`, `GetTimelineCount()`, `GetTimelineByIndex(idx)`, `GetCurrentTimeline()`, `SetCurrentTimeline(timeline)`, render preset/job methods, project settings.
- `MediaStorage`: media path inspection and media pool import helpers.
- `MediaPool`: bin management, media import, timeline creation, `AppendToTimeline()`.
- `Timeline`: timeline item/track/marker/timecode operations vary by version; inspect live object before using less common methods.

## Rendering

Typical sequence:

1. `resolve.OpenPage("deliver")`
2. `project.SetCurrentRenderFormatAndCodec(format, codec)`
3. `project.SetRenderSettings(settings_dict)`
4. `job_id = project.AddRenderJob()`
5. `project.StartRendering(job_id)`
6. Poll `project.IsRenderingInProgress()` and `project.GetRenderJobStatus(job_id)`.

Common render setting keys include `TargetDir`, `CustomName`, `SelectAllFrames`, `MarkIn`, `MarkOut`, `FrameRate`, `FormatWidth`, and `FormatHeight`. Always verify with the local README or by checking behavior in Resolve because supported combinations vary by format/codec/preset.

## Reliability Rules

- Check each API return value; many methods return `False` or `None` without raising.
- Normalize all file paths before passing them to Resolve.
- Use absolute paths for imported media and render targets.
- Save projects after successful edits with `ProjectManager.SaveProject()`.
- Avoid deleting projects, bins, render jobs, or timelines unless the user explicitly asks.
- When a method signature is uncertain, write a probe script and inspect the live object rather than guessing.

## Resolve 21 Changelog Highlights

The local 21.0 scripting changelog lists new APIs for transcription speaker detection, audio classification, motion blur removal, IntelliSearch analysis, slate analysis marker colors, `Resolve.DisableBackgroundTasksForCurrentResolveSession`, and `Project.GenerateSpeech({speechGenerationSettings}, timecode)`. Treat these as Studio/AI-sensitive where the README says prerequisites apply, and verify availability on the live object before generating production scripts.

## Useful AI And Editing APIs

- `MediaPool.AutoSyncAudio([MediaPoolItems], {audioSyncSettings})`: sync at least one video and one audio item. Settings include `resolve.AUDIO_SYNC_MODE`, `resolve.AUDIO_SYNC_CHANNEL_NUMBER`, `resolve.AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO`, and `resolve.AUDIO_SYNC_RETAIN_VIDEO_METADATA`.
- `Folder.TranscribeAudio(useSpeakerDetection=None)` and `MediaPoolItem.TranscribeAudio(useSpeakerDetection=None)`: create transcription data, optionally with speaker detection.
- `Folder.PerformAudioClassification()` and `MediaPoolItem.PerformAudioClassification()`: classify audio into categories/subcategories.
- `Timeline.CreateSubtitlesFromAudio({autoCaptionSettings})`: create subtitles from timeline audio. Settings include language, preset, characters per line, line break, and gap constants.
- `Timeline.SetVoiceIsolationState(trackIndex, {"isEnabled": bool, "amount": int})` and `TimelineItem.SetVoiceIsolationState({"isEnabled": bool, "amount": int})`: enable voice isolation from 0 to 100.
- `TimelineItem.Stabilize()`: stabilize shaky timeline items.
- `TimelineItem.SmartReframe()`: AI-assisted reframing for alternate aspect ratios.
- `Folder.AnalyzeForIntellisearch(identifyFaces, isBetterMode)` and `MediaPoolItem.AnalyzeForIntellisearch(identifyFaces, isBetterMode)`: analyze media for AI search.
- `Folder.RemoveMotionBlur({deblurOption})` and `MediaPoolItem.RemoveMotionBlur({deblurOption})`: create deblurred media; settings include filename, format, codec, and encoding profile where applicable.
- `Project.GenerateSpeech({speechGenerationSettings}, timecode)`: generate narration/audio from text and optionally add it to the timeline.

Studio/AI functions may return `False` when Resolve Studio is not available, system requirements are not met, or required Extras packages are missing. The local README says IntelliSearch, Slate ID, extended transcription language models, and Speech Generator may require installation from Resolve Studio's Extras Download Manager.
