# DaVinci Resolve Scripting API — Complete Reference

> Source: [X-Raym's Resolve Scripting Doc](https://extremraym.com/cloud/resolve-scripting-doc/)

## Object Hierarchy

```
Resolve
├── Fusion()
├── GetMediaStorage() → MediaStorage
├── GetProjectManager() → ProjectManager
│   └── GetCurrentProject() → Project
│       ├── GetMediaPool() → MediaPool
│       │   ├── GetRootFolder() → Folder
│       │   │   ├── GetClipList() → [MediaPoolItem]
│       │   │   └── GetSubFolderList() → [Folder]
│       │   └── CreateEmptyTimeline() → Timeline
│       │       └── GetItemListInTrack() → [TimelineItem]
│       ├── GetGallery() → Gallery
│       │   └── GetCurrentStillAlbum() → GalleryStillAlbum
│       │       └── GetStills() → [GalleryStill]
│       └── GetColorGroupsList() → [ColorGroup]
└── OpenPage(pageName)
```

---

## Resolve

| Method | Return | Description |
|--------|--------|-------------|
| `Fusion()` | Fusion | Returns the Fusion object |
| `GetMediaStorage()` | MediaStorage | Returns media storage object |
| `GetProjectManager()` | ProjectManager | Returns project manager for current database |
| `OpenPage(pageName)` | Bool | Switches to page: `media`, `cut`, `edit`, `fusion`, `color`, `fairlight`, `deliver` |
| `GetCurrentPage()` | String | Returns current page name or None |
| `GetProductName()` | string | Product name |
| `GetVersion()` | [major, minor, patch, build, suffix] | Version fields |
| `GetVersionString()` | string | Version as "major.minor.patch[suffix].build" |
| `LoadLayoutPreset(presetName)` | Bool | Load UI layout preset |
| `UpdateLayoutPreset(presetName)` | Bool | Overwrite preset with current layout |
| `ExportLayoutPreset(presetName, presetFilePath)` | Bool | Export preset to file |
| `DeleteLayoutPreset(presetName)` | Bool | Delete preset |
| `SaveLayoutPreset(presetName)` | Bool | Save current layout as preset |
| `ImportLayoutPreset(presetFilePath, presetName)` | Bool | Import preset from file |
| `Quit()` | None | Quits Resolve |
| `ImportRenderPreset(presetPath)` | Bool | Import and set render preset |
| `ExportRenderPreset(presetName, exportPath)` | Bool | Export render preset |
| `ImportBurnInPreset(presetPath)` | Bool | Import burn-in preset |
| `ExportBurnInPreset(presetName, exportPath)` | Bool | Export burn-in preset |
| `GetKeyframeMode()` | int | Current keyframe mode |
| `SetKeyframeMode(keyframeMode)` | Bool | Set keyframe mode |
| `GetFairlightPresets()` | [names] | List of Fairlight preset names |

---

## ProjectManager

| Method | Return | Description |
|--------|--------|-------------|
| `ArchiveProject(projectName, filePath, isArchiveSrcMedia=True, isArchiveRenderCache=True, isArchiveProxyMedia=False)` | Bool | Archive project |
| `CreateProject(projectName, mediaLocationPath)` | Project | Create project (None if name exists) |
| `DeleteProject(projectName)` | Bool | Delete project if not loaded |
| `LoadProject(projectName)` | Project | Load project by name |
| `GetCurrentProject()` | Project | Currently loaded project |
| `SaveProject()` | Bool | Save current project |
| `CloseProject(project)` | Bool | Close without saving |
| `CreateFolder(folderName)` | Bool | Create folder |
| `DeleteFolder(folderName)` | Bool | Delete folder |
| `GetProjectListInCurrentFolder()` | [names] | Project names in folder |
| `GetFolderListInCurrentFolder()` | [names] | Folder names in folder |
| `GotoRootFolder()` | Bool | Navigate to root |
| `GotoParentFolder()` | Bool | Navigate to parent |
| `GetCurrentFolder()` | string | Current folder name |
| `OpenFolder(folderName)` | Bool | Open folder |
| `ImportProject(filePath, projectName=None)` | Bool | Import project file |
| `ExportProject(projectName, filePath, withStillsAndLUTs=True)` | Bool | Export project |
| `RestoreProject(filePath, projectName=None)` | Bool | Restore project |
| `GetCurrentDatabase()` | {DbType, DbName, IpAddress} | Current database info |
| `GetDatabaseList()` | [{dbInfo}] | All databases |
| `SetCurrentDatabase({dbInfo})` | Bool | Switch database. Keys: `DbType` (Disk/PostgreSQL), `DbName`, `IpAddress` |
| `CreateCloudProject({cloudSettings})` | Project | Create cloud project |
| `LoadCloudProject({cloudSettings})` | Project | Load cloud project |
| `ImportCloudProject(filePath, {cloudSettings})` | Bool | Import cloud project |
| `RestoreCloudProject(folderPath, {cloudSettings})` | Bool | Restore cloud project |

---

## Project

| Method | Return | Description |
|--------|--------|-------------|
| `GetMediaPool()` | MediaPool | Media Pool object |
| `GetTimelineCount()` | int | Number of timelines |
| `GetTimelineByIndex(idx)` | Timeline | Timeline at index (1-based) |
| `GetCurrentTimeline()` | Timeline | Current timeline |
| `SetCurrentTimeline(timeline)` | Bool | Set active timeline |
| `GetGallery()` | Gallery | Gallery object |
| `GetName()` | string | Project name |
| `SetName(projectName)` | Bool | Set project name |
| `GetPresetList()` | [presets] | List of presets |
| `SetPreset(presetName)` | Bool | Apply preset |
| `AddRenderJob()` | string | Add render job, returns job ID |
| `DeleteRenderJob(jobId)` | Bool | Delete render job |
| `DeleteAllRenderJobs()` | Bool | Delete all render jobs |
| `GetRenderJobList()` | [jobs] | List of render jobs |
| `GetRenderPresetList()` | [presets] | List of render presets |
| `StartRendering(jobId1, jobId2, ...)` | Bool | Start specific jobs |
| `StartRendering([jobIds], isInteractiveMode=False)` | Bool | Start jobs with options |
| `StartRendering(isInteractiveMode=False)` | Bool | Start all queued jobs |
| `StopRendering()` | None | Stop rendering |
| `IsRenderingInProgress()` | Bool | Check rendering status |
| `LoadRenderPreset(presetName)` | Bool | Load render preset |
| `SaveAsNewRenderPreset(presetName)` | Bool | Save new render preset |
| `DeleteRenderPreset(presetName)` | Bool | Delete render preset |
| `SetRenderSettings({settings})` | Bool | Set render settings |
| `GetRenderJobStatus(jobId)` | {status, percentage} | Job status |
| `GetQuickExportRenderPresets()` | [names] | Quick export presets |
| `RenderWithQuickExport(preset_name, {params})` | {status} | Quick export render |
| `GetSetting(settingName)` | string | Get project setting |
| `SetSetting(settingName, settingValue)` | Bool | Set project setting |
| `GetRenderFormats()` | {format: ext} | Available render formats |
| `GetRenderCodecs(renderFormat)` | {desc: name} | Codecs for format |
| `GetCurrentRenderFormatAndCodec()` | {format, codec} | Current format/codec |
| `SetCurrentRenderFormatAndCodec(format, codec)` | Bool | Set format/codec |
| `GetCurrentRenderMode()` | int | 0=Individual clips, 1=Single clip |
| `SetCurrentRenderMode(renderMode)` | Bool | Set render mode |
| `GetRenderResolutions(format, codec)` | [{Width, Height}] | Available resolutions |
| `RefreshLUTList()` | Bool | Refresh LUT list |
| `GetUniqueId()` | string | Unique project ID |
| `InsertAudioToCurrentTrackAtPlayhead(mediaPath, startOffsetInSamples, durationInSamples)` | Bool | Insert audio at playhead |
| `LoadBurnInPreset(presetName)` | Bool | Load burn-in preset |
| `ExportCurrentFrameAsStill(filePath)` | Bool | Export current frame |
| `GetColorGroupsList()` | [ColorGroup] | All color groups |
| `AddColorGroup(groupName)` | ColorGroup | Create color group |
| `DeleteColorGroup(colorGroup)` | Bool | Delete color group |
| `ApplyFairlightPresetToCurrentTimeline(name)` | Bool | Apply Fairlight preset |

---

## MediaStorage

| Method | Return | Description |
|--------|--------|-------------|
| `GetMountedVolumeList()` | [paths] | Mounted volumes |
| `GetSubFolderList(folderPath)` | [paths] | Subfolders |
| `GetFileList(folderPath)` | [paths] | Files in folder |
| `RevealInStorage(path)` | Bool | Show in Media Storage |
| `AddItemListToMediaPool(item1, item2, ...)` | [MediaPoolItem] | Add files to pool |
| `AddItemListToMediaPool([items])` | [MediaPoolItem] | Add files (array) |
| `AddItemListToMediaPool([{itemInfo}])` | [MediaPoolItem] | Add with startFrame/endFrame |
| `AddClipMattesToMediaPool(MediaPoolItem, [paths], stereoEye)` | Bool | Add mattes |
| `AddTimelineMattesToMediaPool([paths])` | [MediaPoolItem] | Add timeline mattes |

---

## MediaPool

| Method | Return | Description |
|--------|--------|-------------|
| `GetRootFolder()` | Folder | Root folder |
| `AddSubFolder(folder, name)` | Folder | Create subfolder |
| `RefreshFolders()` | Bool | Refresh (collaboration) |
| `CreateEmptyTimeline(name)` | Timeline | Create timeline |
| `AppendToTimeline(clip1, clip2, ...)` | [TimelineItem] | Append clips |
| `AppendToTimeline([clips])` | [TimelineItem] | Append clips (array) |
| `AppendToTimeline([{clipInfo}])` | [TimelineItem] | Append with clipInfo: `mediaPoolItem`, `startFrame`, `endFrame`, `mediaType` (1=Video, 2=Audio), `trackIndex`, `recordFrame` |
| `CreateTimelineFromClips(name, clip1, clip2, ...)` | Timeline | Create timeline from clips |
| `CreateTimelineFromClips(name, [clips])` | Timeline | Create timeline (array) |
| `CreateTimelineFromClips(name, [{clipInfo}])` | Timeline | Create timeline with clipInfo |
| `ImportTimelineFromFile(filePath, {importOptions})` | Timeline | Import AAF/EDL/XML/FCPXML/DRT/ADL/OTIO. Options: `timelineName`, `importSourceClips` (Bool), `sourceClipsPath`, `sourceClipsFolders`, `interlaceProcessing` |
| `DeleteTimelines([timeline])` | Bool | Delete timelines |
| `GetCurrentFolder()` | Folder | Current folder |
| `SetCurrentFolder(Folder)` | Bool | Set current folder |
| `DeleteClips([clips])` | Bool | Delete clips |
| `ImportFolderFromFile(filePath, sourceClipsPath='')` | Bool | Import DRB folder |
| `DeleteFolders([subfolders])` | Bool | Delete folders |
| `MoveClips([clips], targetFolder)` | Bool | Move clips |
| `MoveFolders([folders], targetFolder)` | Bool | Move folders |
| `GetClipMatteList(MediaPoolItem)` | [paths] | Get mattes |
| `GetTimelineMatteList(Folder)` | [MediaPoolItem] | Get timeline mattes |
| `DeleteClipMattes(MediaPoolItem, [paths])` | Bool | Delete mattes |
| `RelinkClips([MediaPoolItem], folderPath)` | Bool | Relink clips |
| `UnlinkClips([MediaPoolItem])` | Bool | Unlink clips |
| `ImportMedia([items])` | [MediaPoolItem] | Import media files |
| `ImportMedia([{clipInfo}])` | [MediaPoolItem] | Import with frame ranges. Example: `[{"FilePath":"file_%03d.dpx", "StartIndex":1, "EndIndex":100}]` |
| `ExportMetadata(fileName, [clips])` | Bool | Export metadata CSV |
| `GetUniqueId()` | string | Unique ID |
| `CreateStereoClip(Left, Right)` | MediaPoolItem | Create 3D stereo clip |
| `AutoSyncAudio([MediaPoolItems], {audioSyncSettings})` | Bool | Sync audio |
| `GetSelectedClips()` | [MediaPoolItem] | Selected clips |
| `SetSelectedClip(MediaPoolItem)` | Bool | Set selection |

---

## Folder

| Method | Return | Description |
|--------|--------|-------------|
| `GetClipList()` | [MediaPoolItem] | Clips in folder |
| `GetName()` | string | Folder name |
| `GetSubFolderList()` | [Folder] | Subfolders |
| `GetIsFolderStale()` | bool | Stale in collaboration mode |
| `GetUniqueId()` | string | Unique ID |
| `Export(filePath)` | bool | Export as DRB |
| `TranscribeAudio()` | Bool | Transcribe all clips |
| `ClearTranscription()` | Bool | Clear transcriptions |

---

## MediaPoolItem

| Method | Return | Description |
|--------|--------|-------------|
| `GetName()` | string | Clip name |
| `SetName(name)` | bool | Set clip name |
| `GetMetadata(metadataType=None)` | string/dict | Get metadata (all if no key) |
| `SetMetadata(metadataType, metadataValue)` | Bool | Set metadata |
| `SetMetadata({metadata})` | Bool | Set metadata (dict) |
| `GetThirdPartyMetadata(metadataType=None)` | string/dict | Third-party metadata |
| `SetThirdPartyMetadata(metadataType, metadataValue)` | Bool | Set third-party metadata |
| `SetThirdPartyMetadata({metadata})` | Bool | Set third-party metadata (dict) |
| `GetMediaId()` | string | Unique media ID |
| `AddMarker(frameId, color, name, note, duration, customData)` | Bool | Add marker |
| `GetMarkers()` | {frameId: {info}} | All markers |
| `GetMarkerByCustomData(customData)` | {info} | Find marker by data |
| `UpdateMarkerCustomData(frameId, customData)` | Bool | Update marker data |
| `GetMarkerCustomData(frameId)` | string | Get marker custom data |
| `DeleteMarkersByColor(color)` | Bool | Delete markers by color ("All" for all) |
| `DeleteMarkerAtFrame(frameNum)` | Bool | Delete marker at frame |
| `DeleteMarkerByCustomData(customData)` | Bool | Delete by custom data |
| `AddFlag(color)` | Bool | Add flag |
| `GetFlagList()` | [colors] | Flag colors |
| `ClearFlags(color)` | Bool | Clear flags ("All" for all) |
| `GetClipColor()` | string | Clip color |
| `SetClipColor(colorName)` | Bool | Set clip color |
| `ClearClipColor()` | Bool | Clear clip color |
| `GetClipProperty(propertyName=None)` | string/dict | Get clip property |
| `SetClipProperty(propertyName, propertyValue)` | Bool | Set clip property |
| `LinkProxyMedia(proxyMediaFilePath)` | Bool | Link proxy (absolute path) |
| `LinkFullResolutionMedia(fullResMediaPath)` | Bool | Link full-res media |
| `UnlinkProxyMedia()` | Bool | Unlink proxy |
| `ReplaceClip(filePath)` | Bool | Replace underlying media |
| `ReplaceClipPreserveSubClip(filePath)` | Bool | Replace preserving sub-clip extents |
| `GetUniqueId()` | string | Unique ID |
| `TranscribeAudio()` | Bool | Transcribe audio |
| `ClearTranscription()` | Bool | Clear transcription |
| `GetAudioMapping()` | json string | Audio mapping info |
| `GetMarkInOut()` | {video: {in, out}, audio: {in, out}} | Mark in/out |
| `SetMarkInOut(in, out, type='all')` | Bool | Set mark in/out |
| `ClearMarkInOut(type='all')` | Bool | Clear mark in/out |
| `MonitorGrowingFile()` | Bool | Monitor growing file |

---

## Timeline

| Method | Return | Description |
|--------|--------|-------------|
| `GetName()` | string | Timeline name |
| `SetName(timelineName)` | Bool | Set name |
| `GetStartFrame()` | int | Start frame |
| `GetEndFrame()` | int | End frame |
| `SetStartTimecode(timecode)` | Bool | Set start timecode |
| `GetStartTimecode()` | string | Get start timecode |
| `GetTrackCount(trackType)` | int | Track count (`audio`/`video`/`subtitle`) |
| `AddTrack(trackType, subTrackType)` | Bool | Add track. Audio subtypes: `mono`, `stereo`, `5.1`, `7.1`, `adaptive1`-`adaptive36` |
| `AddTrack(trackType, newTrackOptions)` | Bool | Add track with options: `audioType`, `index` |
| `DeleteTrack(trackType, trackIndex)` | Bool | Delete track |
| `GetTrackSubType(trackType, trackIndex)` | string | Audio track format |
| `SetTrackEnable(trackType, trackIndex, Bool)` | Bool | Enable/disable track |
| `GetIsTrackEnabled(trackType, trackIndex)` | Bool | Track enabled? |
| `SetTrackLock(trackType, trackIndex, Bool)` | Bool | Lock/unlock track |
| `GetIsTrackLocked(trackType, trackIndex)` | Bool | Track locked? |
| `DeleteClips([timelineItems], Bool)` | Bool | Delete clips (ripple if True) |
| `SetClipsLinked([timelineItems], Bool)` | Bool | Link/unlink clips |
| `GetItemListInTrack(trackType, index)` | [TimelineItem] | Items on track (1-based) |
| `AddMarker(frameId, color, name, note, duration, customData)` | Bool | Add marker |
| `GetMarkers()` | {frameId: {info}} | All markers |
| `GetMarkerByCustomData(customData)` | {info} | Find marker |
| `UpdateMarkerCustomData(frameId, customData)` | Bool | Update marker |
| `GetMarkerCustomData(frameId)` | string | Get custom data |
| `DeleteMarkersByColor(color)` | Bool | Delete by color |
| `DeleteMarkerAtFrame(frameNum)` | Bool | Delete at frame |
| `DeleteMarkerByCustomData(customData)` | Bool | Delete by data |
| `GetCurrentTimecode()` | string | Current playhead timecode |
| `SetCurrentTimecode(timecode)` | Bool | Set playhead |
| `GetCurrentVideoItem()` | TimelineItem | Current video item |
| `GetCurrentClipThumbnailImage()` | {width, height, format, data} | Thumbnail (base64 RGB) |
| `GetTrackName(trackType, trackIndex)` | string | Track name |
| `SetTrackName(trackType, trackIndex, name)` | Bool | Set track name |
| `DuplicateTimeline(timelineName)` | Timeline | Duplicate timeline |
| `CreateCompoundClip([timelineItems], {clipInfo})` | TimelineItem | Create compound clip |
| `CreateFusionClip([timelineItems])` | TimelineItem | Create Fusion clip |
| `ImportIntoTimeline(filePath, {importOptions})` | Bool | Import AAF with options |
| `Export(fileName, exportType, exportSubtype)` | Bool | Export timeline |
| `GetSetting(settingName)` | string | Get setting |
| `SetSetting(settingName, settingValue)` | Bool | Set setting |
| `InsertGeneratorIntoTimeline(generatorName)` | TimelineItem | Insert generator |
| `InsertFusionGeneratorIntoTimeline(generatorName)` | TimelineItem | Insert Fusion generator |
| `InsertFusionCompositionIntoTimeline()` | TimelineItem | Insert Fusion comp |
| `InsertOFXGeneratorIntoTimeline(generatorName)` | TimelineItem | Insert OFX generator |
| `InsertTitleIntoTimeline(titleName)` | TimelineItem | Insert title |
| `InsertFusionTitleIntoTimeline(titleName)` | TimelineItem | Insert Fusion title |
| `GrabStill()` | GalleryStill | Grab still from current clip |
| `GrabAllStills(stillFrameSource)` | [GalleryStill] | Grab stills (1=First, 2=Middle) |
| `GetUniqueId()` | string | Unique ID |
| `CreateSubtitlesFromAudio({autoCaptionSettings})` | Bool | Auto-generate subtitles |
| `DetectSceneCuts()` | Bool | Detect scene cuts |
| `ConvertTimelineToStereo()` | Bool | Convert to stereo |
| `GetNodeGraph()` | Graph | Timeline node graph |
| `AnalyzeDolbyVision([timelineItems], analysisType)` | Bool | Dolby Vision analysis |
| `GetMediaPoolItem()` | MediaPoolItem | Corresponding media pool item |
| `GetMarkInOut()` | {video: {in, out}, audio: {in, out}} | Mark in/out |
| `SetMarkInOut(in, out, type='all')` | Bool | Set mark in/out |
| `ClearMarkInOut(type='all')` | Bool | Clear mark in/out |
| `GetVoiceIsolationState(trackIndex)` | {isEnabled, amount} | Voice isolation state |
| `SetVoiceIsolationState(trackIndex, {isEnabled, amount})` | Bool | Set voice isolation |

---

## TimelineItem

| Method | Return | Description |
|--------|--------|-------------|
| `GetName()` | string | Item name |
| `SetName(name)` | bool | Set name |
| `GetDuration(subframe_precision)` | int/float | Duration |
| `GetEnd(subframe_precision)` | int/float | End position |
| `GetSourceEndFrame()` | int | Source end frame |
| `GetSourceEndTime()` | float | Source end time |
| `GetFusionCompCount()` | int | Fusion comp count |
| `GetFusionCompByIndex(compIndex)` | fusionComp | Get comp (1-based) |
| `GetFusionCompNameList()` | [names] | Comp names |
| `GetFusionCompByName(compName)` | fusionComp | Get comp by name |
| `GetLeftOffset(subframe_precision)` | int/float | Left extension |
| `GetRightOffset(subframe_precision)` | int/float | Right extension |
| `GetStart(subframe_precision)` | int/float | Start position |
| `GetSourceStartFrame()` | int | Source start frame |
| `GetSourceStartTime()` | float | Source start time |
| `SetProperty(propertyKey, propertyValue)` | Bool | Set property |
| `GetProperty(propertyKey)` | int/dict | Get property (all if no key) |
| `AddMarker(frameId, color, name, note, duration, customData)` | Bool | Add marker |
| `GetMarkers()` | {frameId: {info}} | All markers |
| `GetMarkerByCustomData(customData)` | {info} | Find marker |
| `UpdateMarkerCustomData(frameId, customData)` | Bool | Update marker |
| `GetMarkerCustomData(frameId)` | string | Get custom data |
| `DeleteMarkersByColor(color)` | Bool | Delete by color |
| `DeleteMarkerAtFrame(frameNum)` | Bool | Delete at frame |
| `DeleteMarkerByCustomData(customData)` | Bool | Delete by data |
| `AddFlag(color)` | Bool | Add flag |
| `GetFlagList()` | [colors] | Flag colors |
| `ClearFlags(color)` | Bool | Clear flags |
| `GetClipColor()` | string | Clip color |
| `SetClipColor(colorName)` | Bool | Set clip color |
| `ClearClipColor()` | Bool | Clear clip color |
| `AddFusionComp()` | fusionComp | Add Fusion comp |
| `ImportFusionComp(path)` | fusionComp | Import comp |
| `ExportFusionComp(path, compIndex)` | Bool | Export comp |
| `DeleteFusionCompByName(compName)` | Bool | Delete comp |
| `LoadFusionCompByName(compName)` | fusionComp | Load comp |
| `RenameFusionCompByName(oldName, newName)` | Bool | Rename comp |
| `AddVersion(versionName, versionType)` | Bool | Add color version (0=local, 1=remote) |
| `GetCurrentVersion()` | {versionName, versionType} | Current version |
| `DeleteVersionByName(versionName, versionType)` | Bool | Delete version |
| `LoadVersionByName(versionName, versionType)` | Bool | Load version |
| `RenameVersionByName(oldName, newName, versionType)` | Bool | Rename version |
| `GetVersionNameList(versionType)` | [names] | All version names |
| `GetMediaPoolItem()` | MediaPoolItem | Corresponding pool item |
| `GetStereoConvergenceValues()` | {offset: value} | Stereo convergence |
| `GetStereoLeftFloatingWindowParams()` | {offset: params} | Left eye params |
| `GetStereoRightFloatingWindowParams()` | {offset: params} | Right eye params |
| `SetCDL({CDL map})` | Bool | Set CDL: `NodeIndex`, `Slope`, `Offset`, `Power`, `Saturation` |
| `AddTake(mediaPoolItem, startFrame, endFrame)` | Bool | Add take |
| `GetSelectedTakeIndex()` | int | Selected take index |
| `GetTakesCount()` | int | Number of takes |
| `GetTakeByIndex(idx)` | {startFrame, endFrame, mediaPoolItem} | Take info |
| `DeleteTakeByIndex(idx)` | Bool | Delete take |
| `SelectTakeByIndex(idx)` | Bool | Select take |
| `FinalizeTake()` | Bool | Finalize take |
| `CopyGrades([tgtTimelineItems])` | Bool | Copy grades |
| `SetClipEnabled(Bool)` | Bool | Enable/disable clip |
| `GetClipEnabled()` | Bool | Clip enabled? |
| `UpdateSidecar()` | Bool | Update BRAW/R3D sidecar |
| `GetUniqueId()` | string | Unique ID |
| `LoadBurnInPreset(presetName)` | Bool | Load burn-in preset |
| `CreateMagicMask(mode)` | Bool | Create magic mask (F/B/BI) |
| `RegenerateMagicMask()` | Bool | Regenerate mask |
| `Stabilize()` | Bool | Stabilize clip |
| `SmartReframe()` | Bool | Smart reframe |
| `GetNodeGraph(layerIdx)` | Graph | Node graph (1-based layer) |
| `GetColorGroup()` | ColorGroup | Clip's color group |
| `AssignToColorGroup(ColorGroup)` | Bool | Assign to group |
| `RemoveFromColorGroup()` | Bool | Remove from group |
| `ExportLUT(exportType, path)` | Bool | Export LUT |
| `GetLinkedItems()` | [TimelineItem] | Linked items |
| `GetTrackTypeAndIndex()` | [trackType, trackIndex] | Track info |
| `GetSourceAudioChannelMapping()` | json string | Audio mapping |
| `GetIsColorOutputCacheEnabled()` | cache_value | Color cache state |
| `GetIsFusionOutputCacheEnabled()` | cache_value | Fusion cache state |
| `SetColorOutputCache(cache_value)` | Bool | Set color cache |
| `SetFusionOutputCache(cache_value)` | Bool | Set Fusion cache |
| `GetVoiceIsolationState()` | {isEnabled, amount} | Voice isolation |
| `SetVoiceIsolationState({isEnabled, amount})` | Bool | Set voice isolation |
| `ResetAllNodeColors()` | Bool | Reset node colors |

---

## Gallery

| Method | Return | Description |
|--------|--------|-------------|
| `GetAlbumName(galleryStillAlbum)` | string | Album name |
| `SetAlbumName(galleryStillAlbum, albumName)` | Bool | Set album name |
| `GetCurrentStillAlbum()` | GalleryStillAlbum | Current album |
| `SetCurrentStillAlbum(galleryStillAlbum)` | Bool | Set current album |
| `GetGalleryStillAlbums()` | [GalleryStillAlbum] | Still albums |
| `GetGalleryPowerGradeAlbums()` | [GalleryStillAlbum] | PowerGrade albums |
| `CreateGalleryStillAlbum()` | GalleryStillAlbum | Create still album |
| `CreateGalleryPowerGradeAlbum()` | GalleryStillAlbum | Create PowerGrade album |

---

## GalleryStillAlbum

| Method | Return | Description |
|--------|--------|-------------|
| `GetStills()` | [GalleryStill] | Stills in album |
| `GetLabel(galleryStill)` | string | Still label |
| `SetLabel(galleryStill, label)` | Bool | Set label |
| `ImportStills([filePaths])` | Bool | Import stills |
| `ExportStills([galleryStill], folderPath, filePrefix, format)` | Bool | Export stills (dpx/cin/tif/jpg/png/ppm/bmp/xpm/drx) |
| `DeleteStills([galleryStill])` | Bool | Delete stills |

---

## Graph

| Method | Return | Description |
|--------|--------|-------------|
| `GetNumNodes()` | int | Number of nodes |
| `SetLUT(nodeIndex, lutPath)` | Bool | Set LUT (1-based index) |
| `GetLUT(nodeIndex)` | String | Get relative LUT path |
| `SetNodeCacheMode(nodeIndex, cache_value)` | Bool | Set node cache |
| `GetNodeCacheMode(nodeIndex)` | cache_value | Get node cache |
| `GetNodeLabel(nodeIndex)` | string | Node label |
| `GetToolsInNode(nodeIndex)` | [tools] | Tools in node |
| `SetNodeEnabled(nodeIndex, isEnabled)` | Bool | Enable/disable node |
| `ApplyGradeFromDRX(path, gradeMode)` | Bool | Apply grade (0=No KF, 1=TC aligned, 2=Start aligned) |
| `ApplyArriCdlLut()` | Bool | Apply ARRI CDL+LUT |
| `ResetAllGrades()` | Bool | Reset all grades |

---

## ColorGroup

| Method | Return | Description |
|--------|--------|-------------|
| `GetName()` | String | Group name |
| `SetName(groupName)` | Bool | Set name |
| `GetClipsInTimeline(Timeline=CurrTimeline)` | [TimelineItem] | Clips in group |
| `GetPreClipNodeGraph()` | Graph | Pre-clip graph |
| `GetPostClipNodeGraph()` | Graph | Post-clip graph |

---

## Render Settings Keys

For `Project.SetRenderSettings({settings})`:

| Key | Type | Notes |
|-----|------|-------|
| `SelectAllFrames` | Bool | Ignores MarkIn/MarkOut when True |
| `MarkIn` | int | |
| `MarkOut` | int | |
| `TargetDir` | string | Output directory |
| `CustomName` | string | Output filename |
| `UniqueFilenameStyle` | int | 0=Prefix, 1=Suffix |
| `ExportVideo` | Bool | |
| `ExportAudio` | Bool | |
| `FormatWidth` | int | |
| `FormatHeight` | int | |
| `FrameRate` | float | e.g. 23.976, 24 |
| `PixelAspectRatio` | string | `16_9`, `4_3`, `square`, `cinemascope` |
| `VideoQuality` | int/string | 0=auto; 1-MAX=bitrate; or `Least`/`Low`/`Medium`/`High`/`Best` |
| `AudioCodec` | string | e.g. `aac` |
| `AudioBitDepth` | int | |
| `AudioSampleRate` | int | |
| `ColorSpaceTag` | string | e.g. "Same as Project" |
| `GammaTag` | string | e.g. "Same as Project" |
| `ExportAlpha` | Bool | |
| `EncodingProfile` | string | e.g. `Main10` (H.264/H.265 only) |
| `MultiPassEncode` | Bool | H.264 only |
| `AlphaMode` | int | 0=Premultiplied, 1=Straight |
| `NetworkOptimization` | Bool | QuickTime/MP4 only |
| `ClipStartFrame` | int | |
| `TimelineStartTimecode` | string | e.g. "01:00:00:00" |
| `ReplaceExistingFilesInPlace` | Bool | |
| `ExportSubtitle` | Bool | |
| `SubtitleFormat` | string | `BurnIn`/`EmbeddedCaptions`/`SeparateFile` |

---

## Timeline Export Constants

### exportType
| Constant | Format |
|----------|--------|
| `resolve.EXPORT_AAF` | AAF |
| `resolve.EXPORT_DRT` | DRT |
| `resolve.EXPORT_EDL` | EDL |
| `resolve.EXPORT_FCP_7_XML` | FCP 7 XML |
| `resolve.EXPORT_FCPXML_1_8` | FCPXML 1.8 |
| `resolve.EXPORT_FCPXML_1_9` | FCPXML 1.9 |
| `resolve.EXPORT_FCPXML_1_10` | FCPXML 1.10 |
| `resolve.EXPORT_HDR_10_PROFILE_A` | HDR10 Profile A |
| `resolve.EXPORT_HDR_10_PROFILE_B` | HDR10 Profile B |
| `resolve.EXPORT_TEXT_CSV` | Text CSV |
| `resolve.EXPORT_TEXT_TAB` | Text Tab |
| `resolve.EXPORT_DOLBY_VISION_VER_2_9` | Dolby Vision 2.9 |
| `resolve.EXPORT_DOLBY_VISION_VER_4_0` | Dolby Vision 4.0 |
| `resolve.EXPORT_DOLBY_VISION_VER_5_1` | Dolby Vision 5.1 |
| `resolve.EXPORT_OTIO` | OTIO |
| `resolve.EXPORT_ALE` | ALE |
| `resolve.EXPORT_ALE_CDL` | ALE CDL |

### exportSubtype
| Constant | Use with |
|----------|----------|
| `resolve.EXPORT_NONE` | Default for non-AAF/EDL |
| `resolve.EXPORT_AAF_NEW` | AAF |
| `resolve.EXPORT_AAF_EXISTING` | AAF |
| `resolve.EXPORT_CDL` | EDL |
| `resolve.EXPORT_SDL` | EDL |
| `resolve.EXPORT_MISSING_CLIPS` | EDL |

---

## Timeline Item Properties

### Transform
| Key | Range |
|-----|-------|
| `Pan` | -4.0*width to 4.0*width |
| `Tilt` | -4.0*height to 4.0*height |
| `ZoomX` | 0.0 to 100.0 |
| `ZoomY` | 0.0 to 100.0 |
| `ZoomGang` | boolean |
| `RotationAngle` | -360.0 to 360.0 |
| `AnchorPointX` | -4.0*width to 4.0*width |
| `AnchorPointY` | -4.0*height to 4.0*height |
| `Pitch` | -1.5 to 1.5 |
| `Yaw` | -1.5 to 1.5 |
| `FlipX` | boolean |
| `FlipY` | boolean |

### Crop
| Key | Range |
|-----|-------|
| `CropLeft` | 0.0 to width |
| `CropRight` | 0.0 to width |
| `CropTop` | 0.0 to height |
| `CropBottom` | 0.0 to height |
| `CropSoftness` | -100.0 to 100.0 |
| `CropRetain` | boolean |

### Compositing
| Key | Range |
|-----|-------|
| `Opacity` | 0.0 to 100.0 |
| `Distortion` | -1.0 to 1.0 |

### Composite Modes
| Constant | Value |
|----------|-------|
| `COMPOSITE_NORMAL` | 0 |
| `COMPOSITE_ADD` | 1 |
| `COMPOSITE_SUBTRACT` | 2 |
| `COMPOSITE_DIFF` | 3 |
| `COMPOSITE_MULTIPLY` | 4 |
| `COMPOSITE_SCREEN` | 5 |
| `COMPOSITE_OVERLAY` | 6 |
| `COMPOSITE_HARDLIGHT` | 7 |
| `COMPOSITE_SOFTLIGHT` | 8 |
| `COMPOSITE_DARKEN` | 9 |
| `COMPOSITE_LIGHTEN` | 10 |
| `COMPOSITE_COLOR_DODGE` | 11 |
| `COMPOSITE_COLOR_BURN` | 12 |
| `COMPOSITE_EXCLUSION` | 13 |
| `COMPOSITE_HUE` | 14 |
| `COMPOSITE_SATURATE` | 15 |
| `COMPOSITE_COLORIZE` | 16 |
| `COMPOSITE_LUMA_MASK` | 17 |
| `COMPOSITE_DIVIDE` | 18 |
| `COMPOSITE_LINEAR_DODGE` | 19 |
| `COMPOSITE_LINEAR_BURN` | 20 |
| `COMPOSITE_LINEAR_LIGHT` | 21 |
| `COMPOSITE_VIVID_LIGHT` | 22 |
| `COMPOSITE_PIN_LIGHT` | 23 |
| `COMPOSITE_HARD_MIX` | 24 |
| `COMPOSITE_LIGHTER_COLOR` | 25 |
| `COMPOSITE_DARKER_COLOR` | 26 |
| `COMPOSITE_FOREGROUND` | 27 |
| `COMPOSITE_ALPHA` | 28 |
| `COMPOSITE_INVERTED_ALPHA` | 29 |
| `COMPOSITE_LUM` | 30 |
| `COMPOSITE_INVERTED_LUM` | 31 |

### Retime & Scaling
| Constant | Value | Type |
|----------|-------|------|
| `RETIME_USE_PROJECT` | 0 | Retime |
| `RETIME_NEAREST` | 1 | Retime |
| `RETIME_FRAME_BLEND` | 2 | Retime |
| `RETIME_OPTICAL_FLOW` | 3 | Retime |
| `MOTION_EST_USE_PROJECT` | 0 | Motion |
| `MOTION_EST_STANDARD_FASTER` | 1 | Motion |
| `MOTION_EST_STANDARD_BETTER` | 2 | Motion |
| `MOTION_EST_ENHANCED_FASTER` | 3 | Motion |
| `MOTION_EST_ENHANCED_BETTER` | 4 | Motion |
| `MOTION_EST_SPEED_WARP_BETTER` | 5 | Motion |
| `MOTION_EST_SPEED_WARP_FASTER` | 6 | Motion |
| `SCALE_USE_PROJECT` | 0 | Scaling |
| `SCALE_CROP` | 1 | Scaling |
| `SCALE_FIT` | 2 | Scaling |
| `SCALE_FILL` | 3 | Scaling |
| `SCALE_STRETCH` | 4 | Scaling |

### Resize Filters
| Constant | Value |
|----------|-------|
| `RESIZE_FILTER_USE_PROJECT` | 0 |
| `RESIZE_FILTER_SHARPER` | 1 |
| `RESIZE_FILTER_SMOOTHER` | 2 |
| `RESIZE_FILTER_BICUBIC` | 3 |
| `RESIZE_FILTER_BILINEAR` | 4 |
| `RESIZE_FILTER_BESSEL` | 5 |
| `RESIZE_FILTER_BOX` | 6 |
| `RESIZE_FILTER_CATMULL_ROM` | 7 |
| `RESIZE_FILTER_CUBIC` | 8 |
| `RESIZE_FILTER_GAUSSIAN` | 9 |
| `RESIZE_FILTER_LANCZOS` | 10 |
| `RESIZE_FILTER_MITCHELL` | 11 |
| `RESIZE_FILTER_NEAREST_NEIGHBOR` | 12 |
| `RESIZE_FILTER_QUADRATIC` | 13 |
| `RESIZE_FILTER_SINC` | 14 |
| `RESIZE_FILTER_LINEAR` | 15 |

---

## ExportLUT Constants

| Constant | Description |
|----------|-------------|
| `resolve.EXPORT_LUT_17PTCUBE` | 17-point .cube |
| `resolve.EXPORT_LUT_33PTCUBE` | 33-point .cube |
| `resolve.EXPORT_LUT_65PTCUBE` | 65-point .cube |
| `resolve.EXPORT_LUT_PANASONICVLUT` | Panasonic VLUT |

---

## Auto Caption Settings

For `Timeline.CreateSubtitlesFromAudio({settings})`:

| Key | Type | Default |
|-----|------|---------|
| `resolve.SUBTITLE_LANGUAGE` | languageID | `resolve.AUTO_CAPTION_AUTO` |
| `resolve.SUBTITLE_CAPTION_PRESET` | presetType | `resolve.AUTO_CAPTION_SUBTITLE_DEFAULT` |
| `resolve.SUBTITLE_CHARS_PER_LINE` | int (1-60) | 42 |
| `resolve.SUBTITLE_LINE_BREAK` | lineBreakType | `resolve.AUTO_CAPTION_LINE_SINGLE` |
| `resolve.SUBTITLE_GAP` | int (0-10) | 0 |

Languages: `AUTO_CAPTION_AUTO`, `AUTO_CAPTION_ENGLISH`, `AUTO_CAPTION_FRENCH`, `AUTO_CAPTION_GERMAN`, `AUTO_CAPTION_SPANISH`, `AUTO_CAPTION_ITALIAN`, `AUTO_CAPTION_JAPANESE`, `AUTO_CAPTION_KOREAN`, `AUTO_CAPTION_MANDARIN_SIMPLIFIED`, `AUTO_CAPTION_MANDARIN_TRADITIONAL`, `AUTO_CAPTION_PORTUGUESE`, `AUTO_CAPTION_RUSSIAN`, `AUTO_CAPTION_SWEDISH`, `AUTO_CAPTION_DANISH`, `AUTO_CAPTION_DUTCH`, `AUTO_CAPTION_NORWEGIAN`

Presets: `AUTO_CAPTION_SUBTITLE_DEFAULT`, `AUTO_CAPTION_TELETEXT`, `AUTO_CAPTION_NETFLIX`

---

## Cloud Project Settings

| Key | Type | Default |
|-----|------|---------|
| `resolve.CLOUD_SETTING_PROJECT_NAME` | String | '' |
| `resolve.CLOUD_SETTING_PROJECT_MEDIA_PATH` | String | '' |
| `resolve.CLOUD_SETTING_IS_COLLAB` | Bool | False |
| `resolve.CLOUD_SETTING_SYNC_MODE` | syncMode | `CLOUD_SYNC_PROXY_ONLY` |
| `resolve.CLOUD_SETTING_IS_CAMERA_ACCESS` | Bool | False |

Sync modes: `CLOUD_SYNC_NONE`, `CLOUD_SYNC_PROXY_ONLY`, `CLOUD_SYNC_PROXY_AND_ORIG`

---

## Audio Sync Settings

For `MediaPool.AutoSyncAudio([items], {settings})`:

| Key | Type | Default |
|-----|------|---------|
| `resolve.AUDIO_SYNC_MODE` | audioSyncMode | `AUDIO_SYNC_TIMECODE` |
| `resolve.AUDIO_SYNC_CHANNEL_NUMBER` | int | 1 |
| `resolve.AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO` | Bool | False |
| `resolve.AUDIO_SYNC_RETAIN_VIDEO_METADATA` | Bool | False |

Modes: `AUDIO_SYNC_WAVEFORM`, `AUDIO_SYNC_TIMECODE`
Special channels: `AUDIO_SYNC_CHANNEL_AUTOMATIC` = -1, `AUDIO_SYNC_CHANNEL_MIX` = -2
