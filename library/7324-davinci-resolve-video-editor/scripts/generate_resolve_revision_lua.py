#!/usr/bin/env python3
"""Generate a non-destructive Resolve timeline revision from a JSON plan."""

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


def lua_rows(rows: list[str]) -> str:
    return "{}" if not rows else "{\n  " + ",\n  ".join(rows) + "\n}"


def asset_row(item: dict[str, Any]) -> str:
    duration = item.get("duration_frames")
    duration_text = "nil" if duration is None else str(int(duration))
    return (
        "{ "
        f"kind = {lua_string(item.get('kind', 'video'))}, "
        f"name = {lua_string(item.get('name', Path(item['path']).stem))}, "
        f"path = {lua_string(str(Path(item['path']).expanduser().resolve()))}, "
        f"recordFrame = {int(item.get('record_frame', 0))}, "
        f"durationFrames = {duration_text}, "
        f"track = {int(item.get('track', 1))}, "
        f"enabled = {lua_bool(item.get('enabled', True))}, "
        f"poolOnly = {lua_bool(item.get('pool_only', False))} "
        "}"
    )


def clear_row(item: dict[str, Any]) -> str:
    return f"{{ trackType = {lua_string(item['type'])}, track = {int(item['track'])} }}"


def track_name_row(item: dict[str, Any]) -> str:
    return f"{{ trackType = {lua_string(item['type'])}, track = {int(item['track'])}, name = {lua_string(item['name'])} }}"


def marker_row(item: dict[str, Any]) -> str:
    return (
        "{ "
        f"frame = {int(item.get('frame', 0))}, "
        f"color = {lua_string(item.get('color', 'Yellow'))}, "
        f"name = {lua_string(item.get('name', 'Marker'))}, "
        f"note = {lua_string(item.get('note', ''))}, "
        f"duration = {max(1, int(item.get('duration_frames', 1)))} "
        "}"
    )


LUA_TEMPLATE = r'''
resolve = Resolve()
if resolve == nil then error("Could not connect to DaVinci Resolve") end
pm = resolve:GetProjectManager()
project = pm:GetCurrentProject() or pm:LoadProject(__PROJECT__)
if project == nil then error("Could not load project: " .. __PROJECT__) end

sourceTimelineName = __SOURCE_TIMELINE__
timelineBaseName = __TIMELINE__
backupDir = __BACKUP_DIR__
clearTracks = __CLEAR_TRACKS__
assets = __ASSETS__
trackNames = __TRACK_NAMES__
markers = __MARKERS__
renderDir = __RENDER_DIR__
renderName = __RENDER_NAME__
renderPreset = __RENDER_PRESET__

function fileExists(path)
  local file = io.open(path, "rb")
  if file == nil then return false end
  file:close()
  return true
end

function importOne(path)
  if not fileExists(path) then error("Missing media: " .. path) end
  local items = resolve:GetMediaStorage():AddItemListToMediaPool(path)
  if items == nil or #items == 0 then items = project:GetMediaPool():ImportMedia(path) end
  if items == nil or #items == 0 then error("Import failed: " .. path) end
  return items[1]
end

function uniqueTimelineName(base)
  local names = {}
  for i = 1, project:GetTimelineCount() do
    local item = project:GetTimelineByIndex(i)
    if item ~= nil then names[item:GetName()] = true end
  end
  if not names[base] then return base end
  return base .. " " .. os.date("%Y%m%d-%H%M%S")
end

function ensureTrack(timeline, trackType, target)
  while (timeline:GetTrackCount(trackType) or 0) < target do
    local ok
    if trackType == "audio" then ok = timeline:AddTrack("audio", "stereo") else ok = timeline:AddTrack(trackType) end
    if not ok then error("Could not add " .. trackType .. " track " .. tostring(target)) end
  end
end

function waitSeconds(seconds)
  if package.config:sub(1, 1) == "\\" then
    os.execute("ping -n " .. tostring(seconds + 1) .. " 127.0.0.1 > nul")
  else
    os.execute("sleep " .. tostring(seconds))
  end
end

sourceTimeline = nil
for i = 1, project:GetTimelineCount() do
  local candidate = project:GetTimelineByIndex(i)
  if candidate ~= nil and candidate:GetName() == sourceTimelineName then sourceTimeline = candidate end
end
if sourceTimeline == nil then error("Could not find source timeline: " .. sourceTimelineName) end
project:SetCurrentTimeline(sourceTimeline)

if backupDir ~= "" then
  local backupPath = backupDir .. "\\" .. project:GetName():gsub("[^A-Za-z0-9_-]+", "_") .. "_revision_backup_" .. os.date("%Y%m%d-%H%M%S") .. ".drp"
  print("Backup export: " .. tostring(pm:ExportProject(project:GetName(), backupPath, true)) .. " -> " .. backupPath)
end

timeline = sourceTimeline:DuplicateTimeline(uniqueTimelineName(timelineBaseName))
if timeline == nil then error("Could not duplicate source timeline") end
if not project:SetCurrentTimeline(timeline) then error("Could not select revised timeline") end

for i = 1, #clearTracks do
  local items = timeline:GetItemListInTrack(clearTracks[i].trackType, clearTracks[i].track) or {}
  if #items > 0 and not timeline:DeleteClips(items, false) then error("Could not clear requested track") end
end

for i = 1, #trackNames do ensureTrack(timeline, trackNames[i].trackType, trackNames[i].track) end
for i = 1, #assets do
  local trackType = assets[i].kind == "audio" and "audio" or "video"
  ensureTrack(timeline, trackType, assets[i].track)
  local mediaItem = importOne(assets[i].path)
  if not assets[i].poolOnly then
    local take = assets[i].durationFrames
    if take == nil or take < 1 then error("duration_frames is required for timeline assets") end
    local mediaType = assets[i].kind == "audio" and 2 or 1
    local appended = project:GetMediaPool():AppendToTimeline({{
      ["mediaPoolItem"] = mediaItem,
      ["startFrame"] = 0,
      ["endFrame"] = take,
      ["recordFrame"] = assets[i].recordFrame,
      ["mediaType"] = mediaType,
      ["trackIndex"] = assets[i].track
    }})
    if appended == nil or #appended == 0 then error("Could not append asset: " .. assets[i].path) end
    if assets[i].kind == "audio" then timeline:SetTrackEnable("audio", assets[i].track, assets[i].enabled) end
  end
end

for i = 1, #trackNames do timeline:SetTrackName(trackNames[i].trackType, trackNames[i].track, trackNames[i].name) end
for i = 1, #markers do timeline:AddMarker(markers[i].frame, markers[i].color, markers[i].name, markers[i].note, markers[i].duration) end

if not pm:SaveProject() then error("SaveProject failed") end
print("Saved revised timeline: " .. timeline:GetName())

if renderDir ~= "" then
  resolve:OpenPage("deliver")
  if renderPreset ~= "" and not project:LoadRenderPreset(renderPreset) then error("Could not load render preset: " .. renderPreset) end
  if not project:SetRenderSettings({ ["SelectAllFrames"] = true, ["TargetDir"] = renderDir, ["CustomName"] = renderName }) then
    error("Could not set render settings")
  end
  local jobId = project:AddRenderJob()
  if jobId == nil or jobId == "" then error("Could not add render job") end
  if not project:StartRendering(jobId) then error("Could not start render") end
  while project:IsRenderingInProgress() do waitSeconds(3) end
  local status = project:GetRenderJobStatus(jobId)
  if status ~= nil then print("Final render: " .. tostring(status["JobStatus"]) .. " " .. tostring(status["CompletionPercentage"]) .. "%") end
  resolve:OpenPage("edit")
end
'''


def validate(plan: dict[str, Any]) -> None:
    for key in ("project", "source_timeline", "timeline"):
        if not plan.get(key):
            raise ValueError(f"Missing required plan field: {key}")
    for item in plan.get("assets", []):
        path = Path(item["path"]).expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(path)
        if not item.get("pool_only", False) and not item.get("duration_frames"):
            raise ValueError(f"duration_frames is required for {path}")
        if item.get("kind", "video") not in {"video", "overlay", "audio"}:
            raise ValueError(f"Unsupported asset kind: {item.get('kind')}")


def build(plan: dict[str, Any]) -> str:
    render = dict(plan.get("render") or {})
    replacements = {
        "__PROJECT__": lua_string(plan["project"]),
        "__SOURCE_TIMELINE__": lua_string(plan["source_timeline"]),
        "__TIMELINE__": lua_string(plan["timeline"]),
        "__BACKUP_DIR__": lua_string(plan.get("backup_dir", "")),
        "__CLEAR_TRACKS__": lua_rows([clear_row(item) for item in plan.get("clear_tracks", [])]),
        "__ASSETS__": lua_rows([asset_row(item) for item in plan.get("assets", [])]),
        "__TRACK_NAMES__": lua_rows([track_name_row(item) for item in plan.get("track_names", [])]),
        "__MARKERS__": lua_rows([marker_row(item) for item in plan.get("markers", [])]),
        "__RENDER_DIR__": lua_string(render.get("target_dir", "")),
        "__RENDER_NAME__": lua_string(render.get("custom_name", plan["timeline"].replace(" ", "_"))),
        "__RENDER_PRESET__": lua_string(render.get("preset", "H.264 Master")),
    }
    text = LUA_TEMPLATE
    for key, value in replacements.items():
        text = text.replace(key, value)
    return text.lstrip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output-lua", type=Path, required=True)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    validate(plan)
    if args.validate_only:
        print("Revision plan is valid")
        return 0
    args.output_lua.parent.mkdir(parents=True, exist_ok=True)
    args.output_lua.write_text(build(plan), encoding="utf-8")
    print(f"Wrote Resolve revision Lua: {args.output_lua.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
