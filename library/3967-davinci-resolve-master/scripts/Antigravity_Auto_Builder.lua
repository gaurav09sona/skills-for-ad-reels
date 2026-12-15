-- Antigravity_Auto_Builder.lua
-- Native DaVinci Resolve 21 Free Lua Script (Workspace > Scripts > Antigravity_Auto_Builder)

local resolve = app and app:GetResolve() or Resolve()
if not resolve then
    print("[Antigravity] Error: Could not acquire Resolve instance.")
    return
end

local pm = resolve:GetProjectManager()
local project = pm:GetCurrentProject()
if not project then
    print("[Antigravity] Error: No active project open.")
    return
end

local mediaPool = project:GetMediaPool()
local rootFolder = mediaPool:GetRootFolder()

-- 1. Import all real Ritu Solanki assets into Media Pool
local assetDir = "/Users/pavankumars/Ritu_Solanki_Edit/assets/"
local files = {
    assetDir .. "Sword.png",
    assetDir .. "sand_clock_png.png",
    assetDir .. "peoples.png",
    assetDir .. "Men.png",
    assetDir .. "Texture_01.jpg",
    assetDir .. "image.jpg"
}

local imported = mediaPool:ImportMedia(files)
print(string.format("[Antigravity] Project: %s | Imported %d assets into Media Pool.", project:GetName(), imported and #imported or 0))

-- 2. Verify active timeline and V1 clips
local timeline = project:GetCurrentTimeline()
if timeline then
    local v1Clips = timeline:GetItemListInTrack("video", 1)
    print(string.format("[Antigravity] Active Timeline: %s | V1 Clips: %d", timeline:GetName(), v1Clips and #v1Clips or 0))
end
