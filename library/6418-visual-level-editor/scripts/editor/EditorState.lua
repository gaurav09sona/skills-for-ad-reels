-- ============================================================================
-- editor/EditorState.lua
-- 编辑器全局状态 + 工具常量 + 坐标转换
-- state 默认值分区见 editor/state/*
-- ============================================================================
local M = {}

local function mergeDefaults(into, defaults)
    for k, v in pairs(defaults) do
        into[k] = v
    end
end

-- ============================================================================
-- 编辑器状态（扁平表，兼容 levelEditor_.field 访问）
-- ============================================================================
M.state = {}
mergeDefaults(M.state, require("editor.state.CoreState"))
mergeDefaults(M.state, require("editor.state.CanvasState"))
mergeDefaults(M.state, require("editor.state.SelectionState"))
mergeDefaults(M.state, require("editor.state.PreviewState"))
mergeDefaults(M.state, require("editor.state.TextureLibState"))
mergeDefaults(M.state, require("editor.state.MetaState"))

-- ============================================================================
-- 工具配置常量
-- ============================================================================
M.TOOLS = {
    { id = "select",    name = "选择", color = {200, 200, 200, 200} },
    { id = "platform",  name = "平台", color = {80, 180, 80, 255} },
    { id = "obstacle",  name = "障碍", color = {200, 60, 60, 255} },
    { id = "trigger",   name = "触发器", color = {220, 180, 50, 255} },
    { id = "executor",  name = "执行器", color = {50, 160, 220, 255} },
    { id = "ground",    name = "地面", color = {140, 100, 60, 255} },
    { id = "guideline", name = "提示线", color = {120, 220, 255, 200} },
    { id = "texture",   name = "贴图", color = {180, 100, 200, 255} },
    { id = "prefab",    name = "预制体", color = {100, 200, 180, 255} },
    { id = "delete",    name = "删除", color = {180, 40, 40, 200} },
}

-- ============================================================================
-- 坐标转换
-- ============================================================================

--- 世界坐标转画布像素（纯缩放，pan 偏移由容器层处理）
function M.WorldToCanvas(wx, wy, ww, wh)
    local cW = M.state.canvasW or 0
    local cH = M.state.canvasH or 0
    local worldW = M.state.worldW or 30
    local worldH = M.state.worldH or 17.5
    if worldW <= 0 then worldW = 30 end
    if worldH <= 0 then worldH = 17.5 end
    local zoom = M.state.canvasZoom or 1.0
    local scaleX = cW / worldW * zoom
    local scaleY = cH / worldH * zoom
    local px = wx * scaleX
    local py = wy * scaleY
    local pw = ww * scaleX
    local ph = wh * scaleY
    return px, py, pw, ph
end

--- 画布像素转世界坐标（纯缩放，pan 偏移由容器层处理）
function M.CanvasToWorld(cx, cy, cw, ch)
    local canvasW = M.state.canvasW
    local canvasH = M.state.canvasH
    local worldW = M.state.worldW
    local worldH = M.state.worldH
    local zoom = M.state.canvasZoom or 1.0
    local wx = cx / (canvasW * zoom) * worldW
    local wy = cy / (canvasH * zoom) * worldH
    local ww = cw / (canvasW * zoom) * worldW
    local wh = ch / (canvasH * zoom) * worldH
    return wx, wy, ww, wh
end

--- 获取物件类型对应颜色
function M.GetObjectColor(objType)
    if objType == "platform" then return {60, 160, 60, 220}
    elseif objType == "obstacle" then return {200, 50, 50, 220}
    elseif objType == "trigger" then return {220, 180, 50, 220}
    elseif objType == "executor" then return {50, 160, 220, 220}
    elseif objType == "ground" then return {130, 95, 50, 220}
    elseif objType == "guideline" then return {120, 220, 255, 150}
    else return {100, 100, 100, 200}
    end
end

return M
