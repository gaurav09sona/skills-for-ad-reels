#!/usr/bin/env python3
"""Generate a Resolve Lua timeline builder from a prepared media manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def lua_string(value: Any) -> str:
    text = "" if value is None else str(value)
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def lua_bool(value: Any) -> str:
    return "true" if bool(value) else "false"


def lua_item(item: dict[str, Any]) -> str:
    duration = item.get("duration_frames")
    duration_text = "nil" if duration is None else str(int(duration))
    return (
        "{ "
        f'name = {lua_string(item.get("name"))}, '
        f'path = {lua_string(item.get("path"))}, '
        f"recordFrame = {int(item.get('record_frame', 0))}, "
        f"durationFrames = {duration_text}, "
        f"track = {int(item.get('track', 1))}, "
        f'enabled = {lua_bool(item.get("enabled", True))}, '
        f'role = {lua_string(item.get("role", ""))} '
        "}"
    )


def lua_array(items: list[dict[str, Any]]) -> str:
    if not items:
        return "{}"
    return "{\n  " + ",\n  ".join(lua_item(item) for item in items) + "\n}"


def parse_indices(value: str | None) -> list[int]:
    if not value:
        return []
    indices = sorted({int(part.strip()) for part in value.split(",") if part.strip()})
    if any(index < 1 for index in indices):
        raise ValueError("Timeline item indices are 1-based and must be positive")
    return indices


def lua_index_set(indices: list[int]) -> str:
    if not indices:
        return "{}"
    return "{ " + ", ".join(f"[{index}] = true" for index in indices) + " }"


def marker_item(item: dict[str, Any], fps: float) -> str:
    frame = item.get("frame")
    if frame is None:
        frame = round(float(item.get("time", 0.0)) * fps)
    duration = item.get("duration_frames")
    if duration is None:
        duration = round(float(item.get("duration", 1.0)) * fps)
    return (
        "{ "
        f"frame = {int(frame)}, "
        f"duration = {max(1, int(duration))}, "
        f'color = {lua_string(item.get("color", "Yellow"))}, '
        f'name = {lua_string(item.get("name", "Marker"))}, '
        f'note = {lua_string(item.get("note", item.get("description", "")))} '
        "}"
    )


def marker_array(items: list[dict[str, Any]], fps: float) -> str:
    if not items:
        return "{}"
    return "{\n  " + ",\n  ".join(marker_item(item, fps) for item in items) + "\n}"


LUA_TEMPLATE = r'''
resolve = Resolve()
if resolve == nil then error("Could not connect to DaVinci Resolve") end

projectName = __PROJECT__
timelineBaseName = __TIMELINE__
width = __WIDTH__
height = __HEIGHT__
fps = __FPS__
durationFrames = __DURATION_FRAMES__
renderDir = __RENDER_DIR__
renderName = __RENDER_NAME__
backupDir = __BACKUP_DIR__
renderPreset = __RENDER_PRESET__
aiIntelliSearch = __AI_INTELLISEARCH__
smartReframeTargets = __SMART_REFRAME_TARGETS__
stabilizeTargets = __STABILIZE_TARGETS__

videoAssets = __VIDEO_ASSETS__
overlayAssets = __OVERLAY_ASSETS__
audioAssets = __AUDIO_ASSETS__
markers = __MARKERS__

function fileExists(path)
  local f = io.open(path, "rb")
  if f == nil then return false end
  f:close()
  return true
end

function importOne(resolveObj, mediaPoolObj, path)
  if not fileExists(path) then error("Missing media: " .. path) end
  local mediaStorage = resolveObj:GetMediaStorage()
  local items = mediaStorage:AddItemListToMediaPool(path)
  if items == nil or #items == 0 then
    items = mediaPoolObj:ImportMedia(path)
  end
  if items == nil or #items == 0 then error("Import failed: " .. path) end
  return items[1]
end

function clipInfo(item, durationFrames, recordFrame, mediaType, trackIndex)
  return {
    ["mediaPoolItem"] = item,
    ["startFrame"] = 0,
    ["endFrame"] = durationFrames,
    ["recordFrame"] = recordFrame,
    ["mediaType"] = mediaType,
    ["trackIndex"] = trackIndex
  }
end

function ensureTracks(timeline, trackType, count, audioType)
  local current = timeline:GetTrackCount(trackType) or 0
  while current < count do
    local ok
    if trackType == "audio" then
      ok = timeline:AddTrack("audio", audioType or "stereo")
    else
      ok = timeline:AddTrack(trackType)
    end
    if not ok then error("Could not add " .. trackType .. " track " .. tostring(current + 1)) end
    current = timeline:GetTrackCount(trackType) or current + 1
  end
end

function uniqueTimelineName(project, base)
  local existing = {}
  for i = 1, project:GetTimelineCount() do
    local timeline = project:GetTimelineByIndex(i)
    if timeline ~= nil then existing[timeline:GetName()] = true end
  end
  if not existing[base] then return base end
  return base .. " " .. os.date("%Y%m%d-%H%M%S")
end

function maxTrack(items)
  local maxValue = 0
  for i = 1, #items do
    if items[i].track > maxValue then maxValue = items[i].track end
  end
  return maxValue
end

function waitSeconds(seconds)
  if package.config:sub(1, 1) == "\\" then
    os.execute("ping -n " .. tostring(seconds + 1) .. " 127.0.0.1 > nul")
  else
    os.execute("sleep " .. tostring(seconds))
  end
end

pm = resolve:GetProjectManager()
if pm == nil then error("GetProjectManager returned nil") end
project = pm:LoadProject(projectName)
if project == nil then project = pm:CreateProject(projectName) end
if project == nil then error("Could not load or create project: " .. projectName) end

project:SetSetting("timelineResolutionWidth", tostring(width))
project:SetSetting("timelineResolutionHeight", tostring(height))
project:SetSetting("timelineFrameRate", tostring(fps))

if backupDir ~= "" then
  local backupPath = backupDir .. "\\" .. projectName:gsub("[^A-Za-z0-9_-]+", "_") .. "_backup_" .. os.date("%Y%m%d-%H%M%S") .. ".drp"
  print("Backup export: " .. tostring(pm:ExportProject(projectName, backupPath, true)) .. " -> " .. backupPath)
end

mediaPool = project:GetMediaPool()
root = mediaPool:GetRootFolder()
folder = mediaPool:AddSubFolder(root, "Resolve Master Assets " .. os.date("%Y%m%d-%H%M%S"))
if folder ~= nil then mediaPool:SetCurrentFolder(folder) end

timelineName = uniqueTimelineName(project, timelineBaseName)
timeline = mediaPool:CreateEmptyTimeline(timelineName)
if timeline == nil then error("Could not create timeline: " .. timelineName) end
if not project:SetCurrentTimeline(timeline) then error("SetCurrentTimeline failed") end
timeline:SetStartTimecode("00:00:00:00")

ensureTracks(timeline, "video", math.max(1, maxTrack(videoAssets), maxTrack(overlayAssets)))
ensureTracks(timeline, "audio", math.max(1, maxTrack(audioAssets)), "stereo")
timeline:SetTrackName("video", 1, "Edited picture")
if timeline:GetTrackCount("video") >= 2 then timeline:SetTrackName("video", 2, "Graphics and captions") end
for i = 1, timeline:GetTrackCount("audio") do
  timeline:SetTrackName("audio", i, "Audio " .. tostring(i))
end

videoItems = {}
videoClipInfos = {}
for i = 1, #videoAssets do
  local mediaItem = importOne(resolve, mediaPool, videoAssets[i].path)
  table.insert(videoItems, mediaItem)
  table.insert(videoClipInfos, clipInfo(mediaItem, videoAssets[i].durationFrames, videoAssets[i].recordFrame, 1, videoAssets[i].track))
end
if #videoClipInfos > 0 then
  appendedVideo = mediaPool:AppendToTimeline(videoClipInfos)
  if appendedVideo == nil or #appendedVideo ~= #videoClipInfos then error("Video append failed") end
  print("Appended video clips: " .. tostring(#appendedVideo))
end

overlayClipInfos = {}
for i = 1, #overlayAssets do
  local mediaItem = importOne(resolve, mediaPool, overlayAssets[i].path)
  table.insert(overlayClipInfos, clipInfo(mediaItem, overlayAssets[i].durationFrames, overlayAssets[i].recordFrame, 1, overlayAssets[i].track))
end
if #overlayClipInfos > 0 then
  appendedOverlays = mediaPool:AppendToTimeline(overlayClipInfos)
  if appendedOverlays == nil or #appendedOverlays ~= #overlayClipInfos then error("Overlay append failed") end
  print("Appended overlays: " .. tostring(#appendedOverlays))
end

for i = 1, #audioAssets do
  local mediaItem = importOne(resolve, mediaPool, audioAssets[i].path)
  local take = audioAssets[i].durationFrames
  if take == nil or take < 1 then take = durationFrames end
  local appendedAudio = mediaPool:AppendToTimeline({ clipInfo(mediaItem, take, audioAssets[i].recordFrame, 2, audioAssets[i].track) })
  if appendedAudio == nil then error("Audio append failed: " .. audioAssets[i].path) end
  timeline:SetTrackEnable("audio", audioAssets[i].track, audioAssets[i].enabled)
  timeline:SetTrackName("audio", audioAssets[i].track, audioAssets[i].name)
end
print("Placed audio assets: " .. tostring(#audioAssets))

if aiIntelliSearch then
  local intelliOk = 0
  local intelliFalse = 0
  for i = 1, #videoItems do
    if videoItems[i].AnalyzeForIntellisearch ~= nil then
      local ok = videoItems[i]:AnalyzeForIntellisearch(false, false)
      if ok then intelliOk = intelliOk + 1 else intelliFalse = intelliFalse + 1 end
    end
  end
  print("AI IntelliSearch media true=" .. tostring(intelliOk) .. " false=" .. tostring(intelliFalse))

end

local timelineVideo = timeline:GetItemListInTrack("video", 1) or {}
local smartOk = 0
local smartFalse = 0
local stabilizeOk = 0
local stabilizeFalse = 0
for i = 1, #timelineVideo do
  if smartReframeTargets[i] and timelineVideo[i].SmartReframe ~= nil then
    local ok = timelineVideo[i]:SmartReframe()
    if ok then smartOk = smartOk + 1 else smartFalse = smartFalse + 1 end
  end
  if stabilizeTargets[i] and timelineVideo[i].Stabilize ~= nil then
    local ok = timelineVideo[i]:Stabilize()
    if ok then stabilizeOk = stabilizeOk + 1 else stabilizeFalse = stabilizeFalse + 1 end
  end
end
print("AI SmartReframe true=" .. tostring(smartOk) .. " false=" .. tostring(smartFalse))
print("AI Stabilize true=" .. tostring(stabilizeOk) .. " false=" .. tostring(stabilizeFalse))

for i = 1, #markers do
  timeline:AddMarker(markers[i].frame, markers[i].color, markers[i].name, markers[i].note, markers[i].duration)
end
for i = 1, #videoAssets do
  if videoAssets[i].role ~= "" then
    timeline:AddMarker(videoAssets[i].recordFrame, "Yellow", videoAssets[i].name, videoAssets[i].role, math.max(1, videoAssets[i].durationFrames))
  end
end

if not pm:SaveProject() then error("SaveProject failed") end
print("Saved timeline: " .. timelineName)

if renderDir ~= "" then
  resolve:OpenPage("deliver")
  if renderPreset ~= "" and not project:LoadRenderPreset(renderPreset) then
    error("Could not load render preset: " .. renderPreset)
  end
  if not project:SetRenderSettings({
    ["SelectAllFrames"] = true,
    ["TargetDir"] = renderDir,
    ["CustomName"] = renderName
  }) then error("Could not set render settings") end
  jobId = project:AddRenderJob()
  if jobId == nil or jobId == "" then error("AddRenderJob failed") end
  print("Render job: " .. tostring(jobId))
  if not project:StartRendering(jobId) then error("StartRendering failed") end
  while project:IsRenderingInProgress() do
    local status = project:GetRenderJobStatus(jobId)
    if status ~= nil then print("Render status: " .. tostring(status["JobStatus"]) .. " " .. tostring(status["CompletionPercentage"]) .. "%") end
    waitSeconds(5)
  end
  local status = project:GetRenderJobStatus(jobId)
  if status ~= nil then print("Final render status: " .. tostring(status["JobStatus"]) .. " " .. tostring(status["CompletionPercentage"]) .. "%") end
  print("Render output base: " .. renderDir .. "\\" .. renderName)
end
'''


def build_lua(manifest: dict[str, Any], args: argparse.Namespace) -> str:
    fps = float(manifest.get("fps", 24))
    duration_frames = int(manifest.get("duration_frames") or 0)
    render_name = args.render_name or (str(manifest.get("timeline", "resolve_master")).replace(" ", "_"))
    ai = dict(manifest.get("ai") or {})
    smart_indices = parse_indices(args.smart_reframe_indices) or [int(value) for value in ai.get("smart_reframe_indices", [])]
    stabilize_indices = parse_indices(args.stabilize_indices) or [int(value) for value in ai.get("stabilize_indices", [])]
    intellisearch = bool(args.ai_intellisearch or args.test_ai or ai.get("intellisearch", False))
    replacements = {
        "__PROJECT__": lua_string(manifest.get("project", "Resolve Project")),
        "__TIMELINE__": lua_string(manifest.get("timeline", "Resolve Master")),
        "__WIDTH__": str(int(manifest.get("width", 1080))),
        "__HEIGHT__": str(int(manifest.get("height", 1920))),
        "__FPS__": str(fps),
        "__DURATION_FRAMES__": str(duration_frames),
        "__RENDER_DIR__": lua_string(args.render_dir or ""),
        "__RENDER_NAME__": lua_string(render_name),
        "__BACKUP_DIR__": lua_string(args.backup_dir or ""),
        "__RENDER_PRESET__": lua_string(args.render_preset),
        "__AI_INTELLISEARCH__": lua_bool(intellisearch),
        "__SMART_REFRAME_TARGETS__": lua_index_set(smart_indices),
        "__STABILIZE_TARGETS__": lua_index_set(stabilize_indices),
        "__VIDEO_ASSETS__": lua_array(list(manifest.get("video", []))),
        "__OVERLAY_ASSETS__": lua_array(list(manifest.get("overlays", []))),
        "__AUDIO_ASSETS__": lua_array(list(manifest.get("audio", []))),
        "__MARKERS__": marker_array(list(manifest.get("markers", [])), fps),
    }
    text = LUA_TEMPLATE
    for key, value in replacements.items():
        text = text.replace(key, value)
    return text.lstrip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Manifest from prepare_resolve_media_plan.py.")
    parser.add_argument("--output-lua", type=Path, required=True)
    parser.add_argument("--render-dir", help="Optional Resolve render target directory.")
    parser.add_argument("--render-name", help="Optional Resolve render custom name.")
    parser.add_argument("--backup-dir", help="Optional directory for a DRP backup before editing.")
    parser.add_argument("--render-preset", default="H.264 Master", help="Resolve render preset used when --render-dir is set.")
    parser.add_argument("--ai-intellisearch", action="store_true", help="Run IntelliSearch analysis on imported video media.")
    parser.add_argument("--smart-reframe-indices", help="Comma-separated 1-based V1 item indices for Smart Reframe.")
    parser.add_argument("--stabilize-indices", help="Comma-separated 1-based V1 item indices for stabilization.")
    parser.add_argument("--test-ai", action="store_true", help="Backward-compatible alias for --ai-intellisearch; does not mutate audio or captions.")
    parser.add_argument("--keep-auto-subtitles", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    output = args.output_lua.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_lua(manifest, args), encoding="utf-8")
    print(f"Wrote Resolve Lua builder: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
