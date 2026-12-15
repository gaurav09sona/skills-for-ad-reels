resolve = Resolve()
if resolve == nil then error("Could not connect to DaVinci Resolve") end

pm = resolve:GetProjectManager()
project = pm:GetCurrentProject()
if project == nil then error("No current project") end

timeline = project:GetCurrentTimeline()
if timeline == nil then error("No current timeline") end

projectName = project:GetName() or "Resolve Project"
timelineName = timeline:GetName() or "Timeline"

local lutReal = "C:\\ProgramData\\Blackmagic Design\\DaVinci Resolve\\Support\\LUT\\Film Looks\\Rec709 Kodak 2383 D65.cube"
local lutAi = "C:\\ProgramData\\Blackmagic Design\\DaVinci Resolve\\Support\\LUT\\Film Looks\\Rec709 Fujifilm 3513DI D65.cube"

function safeCall(obj, methodName, ...)
  if obj == nil then return nil end
  local method = obj[methodName]
  if method == nil then return nil end
  local ok, result = pcall(method, obj, ...)
  if ok then return result end
  return nil
end

function hasPattern(text, pattern)
  if text == nil then return false end
  return text:find(pattern) ~= nil
end

function chooseLut(name)
  local lower = string.lower(name or "")
  if hasPattern(lower, "ai_") or hasPattern(lower, "_ai_") then
    return lutAi
  end
  if hasPattern(lower, "hook") or hasPattern(lower, "return") or hasPattern(lower, "location") or hasPattern(lower, "food") or hasPattern(lower, "cta") or hasPattern(lower, "portal") then
    return lutReal
  end
  return nil
end

function ensureDir(path)
  if path == nil or path == "" then return true end
  local f = io.open(path .. "\\.probe", "wb")
  if f ~= nil then
    f:close()
    os.remove(path .. "\\.probe")
    return true
  end
  return false
end

backupDir = "C:\\Users\\aless\\Documents\\Codex\\2026-07-06\\new-chat\\work\\backups"
if ensureDir(backupDir) then
  local backupPath = backupDir .. "\\" .. projectName:gsub("[^A-Za-z0-9_-]+", "_") .. "_" .. os.date("%Y%m%d-%H%M%S") .. ".drp"
  local ok = pm:ExportProject(projectName, backupPath, true)
  print("Backup export: " .. tostring(ok) .. " -> " .. backupPath)
else
  print("Backup dir not writable, skipping export")
end

local refreshOk = project:RefreshLUTList()
print("RefreshLUTList: " .. tostring(refreshOk))

local items = timeline:GetItemListInTrack("video", 1) or {}
local applied = 0
local skipped = 0

for i = 1, #items do
  local item = items[i]
  local name = safeCall(item, "GetName") or ""
  local mpi = safeCall(item, "GetMediaPoolItem")
  local nodeGraph = safeCall(item, "GetNodeGraph")
  local lut = chooseLut(name)

  if mpi == nil then
    skipped = skipped + 1
    print("SKIP " .. tostring(name) .. " (no media pool item)")
  elseif lut == nil then
    skipped = skipped + 1
    print("SKIP " .. tostring(name) .. " (no LUT rule)")
  elseif nodeGraph == nil or nodeGraph.SetLUT == nil then
    skipped = skipped + 1
    print("SKIP " .. tostring(name) .. " (no node graph)")
  else
    local before = ""
    if nodeGraph.GetLUT ~= nil then
      local okBefore, resBefore = pcall(function() return nodeGraph:GetLUT(1) end)
      if okBefore and resBefore ~= nil then before = tostring(resBefore) end
    end
    local okSet = nodeGraph:SetLUT(1, lut)
    local after = ""
    if nodeGraph.GetLUT ~= nil then
      local okAfter, resAfter = pcall(function() return nodeGraph:GetLUT(1) end)
      if okAfter and resAfter ~= nil then after = tostring(resAfter) end
    end
    applied = applied + 1
    print(string.format("APPLY %s | ok=%s | %s -> %s", tostring(name), tostring(okSet), tostring(before), tostring(after)))
  end
end

if not pm:SaveProject() then error("SaveProject failed") end

print("SUMMARY applied=" .. tostring(applied) .. " skipped=" .. tostring(skipped))
