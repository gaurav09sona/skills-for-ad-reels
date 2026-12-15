---
name: davinci-resolve
description: "Write Python scripts for DaVinci Resolve's scripting API. Use when the user asks to automate Resolve workflows, write Resolve scripts, interact with timelines/media pools/color grading programmatically, render automation, or any DaVinci Resolve scripting task."
license: MIT
metadata:
  author: not-lain
  version: "1.0.0"
  category: developer-tools
compatibility: "DaVinci Resolve 18+ with scripting enabled. Python 3.6+ (64-bit). Resolve must be running for script execution."
---

# DaVinci Resolve Scripting — Automate Video Editing Workflows

Write Python scripts that interact with DaVinci Resolve's scripting API to automate editing, color grading, rendering, and media management.

## When to Use This Skill

- Writing Python scripts to automate DaVinci Resolve workflows
- Interacting with timelines, media pools, color nodes, or render queues
- Batch operations on clips (renaming, color grading, metadata, markers)
- Setting up render jobs programmatically
- Managing projects and databases via script
- Exporting timelines in various formats (AAF, EDL, FCPXML, OTIO)
- Automating Fusion compositions or Fairlight audio tasks

## Setup & Environment

### Connection Boilerplate

Every Resolve script starts with connecting to the running instance:

```python
#!/usr/bin/env python
import DaVinciResolveScript as dvr_script

resolve = dvr_script.scriptapp("Resolve")
project_manager = resolve.GetProjectManager()
project = project_manager.GetCurrentProject()
media_pool = project.GetMediaPool()
timeline = project.GetCurrentTimeline()
```

### Environment Variables (Windows)

```batch
set RESOLVE_SCRIPT_API=%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting
set RESOLVE_SCRIPT_LIB=C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll
set PYTHONPATH=%PYTHONPATH%;%RESOLVE_SCRIPT_API%\Modules\
```

### Script Placement

Scripts placed in these directories appear in Resolve's menus:

| Subfolder | Appears In |
|-----------|------------|
| `Utility/` | All pages |
| `Edit/` | Edit page |
| `Color/` | Color page |
| `Deliver/` | Deliver page + render jobs |
| `Comp/` or `Tool/` | Fusion page |

Windows paths:
- All users: `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Fusion\Scripts\`
- Current user: `%APPDATA%\Roaming\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\`

## Instructions

When writing DaVinci Resolve scripts:

1. **Always start with the connection boilerplate** — Resolve must be running.
2. **Check for None returns** — most methods return `None` on failure. Always validate:
   ```python
   timeline = project.GetCurrentTimeline()
   if not timeline:
       print("No timeline is currently open")
       exit(1)
   ```
3. **Use 1-based indexing** — track indices, node indices, and timeline indices all start at 1 (not 0). This changed in v16.2.0.
4. **Understand the object hierarchy**:
   ```
   Resolve
   ├── ProjectManager
   │   └── Project
   │       ├── MediaPool
   │       │   ├── Folder
   │       │   │   └── MediaPoolItem
   │       │   └── Timeline
   │       │       └── TimelineItem
   │       ├── Gallery
   │       │   └── GalleryStillAlbum
   │       │       └── GalleryStill
   │       └── ColorGroup
   └── MediaStorage
   ```
5. **Page context matters** — some operations only work on specific pages. Use `resolve.OpenPage("color")` to switch.
6. **Render settings use string keys** — refer to the Render Settings reference for valid keys.
7. **Timeline export uses constants** — e.g., `resolve.EXPORT_FCPXML_1_10` not string names.

## Common Patterns

### Iterate All Clips in a Timeline

```python
track_count = timeline.GetTrackCount("video")
for i in range(1, track_count + 1):
    items = timeline.GetItemListInTrack("video", i)
    for item in items:
        print(f"Track {i}: {item.GetName()}")
```

### Import Media and Create Timeline

```python
root_folder = media_pool.GetRootFolder()
media_pool.SetCurrentFolder(root_folder)
items = media_pool.ImportMedia(["/path/to/video1.mp4", "/path/to/video2.mp4"])
new_timeline = media_pool.CreateTimelineFromClips("My Timeline", items)
```

### Set Render Settings and Queue Job

```python
project.SetRenderSettings({
    "SelectAllFrames": True,
    "TargetDir": "/output/path",
    "CustomName": "final_render",
    "FormatWidth": 1920,
    "FormatHeight": 1080,
    "FrameRate": 24.0,
    "ExportVideo": True,
    "ExportAudio": True
})
project.SetCurrentRenderFormatAndCodec("mp4", "H265_NVIDIA")
job_id = project.AddRenderJob()
project.StartRendering(job_id)
```

### Add Markers to Timeline

```python
# frameId is relative to timeline start
timeline.AddMarker(100, "Blue", "Scene Start", "Beginning of scene 2", 1)
timeline.AddMarker(250, "Red", "Review", "Needs color correction", 1, "custom_data_here")
```

### Color Grading — Set CDL Values

```python
item = timeline.GetCurrentVideoItem()
item.SetCDL({
    "NodeIndex": "1",
    "Slope": "1.2 1.0 0.9",
    "Offset": "0.01 0.0 -0.01",
    "Power": "1.0 1.0 1.0",
    "Saturation": "1.1"
})
```

### Apply LUT to a Node

```python
item = timeline.GetCurrentVideoItem()
graph = item.GetNodeGraph()
graph.SetLUT(1, "path/to/my_lut.cube")
```

### Export Timeline

```python
timeline.Export("/output/path/timeline.fcpxml", resolve.EXPORT_FCPXML_1_10, resolve.EXPORT_NONE)
```

### Batch Set Clip Metadata

```python
folder = media_pool.GetCurrentFolder()
clips = folder.GetClipList()
for clip in clips:
    clip.SetMetadata("Comments", "Reviewed")
    clip.SetClipColor("Green")
```

## Key API Constants

### Export Types
- `resolve.EXPORT_AAF`, `resolve.EXPORT_EDL`, `resolve.EXPORT_DRT`
- `resolve.EXPORT_FCP_7_XML`, `resolve.EXPORT_FCPXML_1_8` / `1_9` / `1_10`
- `resolve.EXPORT_OTIO`, `resolve.EXPORT_ALE`, `resolve.EXPORT_TEXT_CSV`

### Keyframe Modes
- `resolve.KEYFRAME_MODE_ALL` = 0
- `resolve.KEYFRAME_MODE_COLOR` = 1
- `resolve.KEYFRAME_MODE_SIZING` = 2

### Cache Modes
- `resolve.CACHE_AUTO_ENABLED` = -1
- `resolve.CACHE_DISABLED` = 0
- `resolve.CACHE_ENABLED` = 1

### Timeline Item Properties (Transform)
- `Pan`, `Tilt`, `ZoomX`, `ZoomY`, `RotationAngle`, `Opacity`
- `CropLeft`, `CropRight`, `CropTop`, `CropBottom`
- `FlipX`, `FlipY`, `AnchorPointX`, `AnchorPointY`

## Important Notes

- **Resolve must be running** — scripts communicate with a live Resolve instance via IPC.
- **Headless mode** — launch Resolve with `-nogui` flag for automation without UI.
- **1-based indexing** — all node, track, and timeline indices start at 1 (since v16.2.0).
- **Return value checking** — methods return `None`/`False` on failure; always check.
- **Page sensitivity** — color operations need the Color page active, Fusion needs Fusion page, etc.
- **String-based settings** — `GetSetting`/`SetSetting` use string key/value pairs matching the UI parameter names.

## References

- [Full API Reference](./references/api-reference.md) — Complete method listing for all classes
- [X-Raym's Resolve Scripting Doc](https://extremraym.com/cloud/resolve-scripting-doc/) — Community-maintained API documentation (source for this skill)
- [BMD Official Scripting README](https://resolvedevdoc.readthedocs.io/) — Ships with Resolve installation
