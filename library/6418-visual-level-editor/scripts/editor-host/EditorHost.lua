-- ============================================================================
-- editor-host/EditorHost.lua
-- 编辑器宿主 Port（editor/* 唯一允许的宿主入口）
--
-- 依赖方向：editor/* → EditorHost → EditorHostAdapterImpl → TitleMenu/MenuFlow/GameState
-- ============================================================================

local NullPreviewServices = require("editor-host.NullPreviewServices")

local M = {}

---@class EditorHostImpl
---@field getLevelData fun(): table
---@field saveLevelData fun(silent: boolean|nil)
---@field startPreview fun()
---@field stopPreview fun()
---@field showLevelSelect fun(chapterIdx: number)
---@field pushUndoState fun()
---@field getGameState fun(): table
---@field exitLevelEditor fun()|nil
---@field rebuildEditorUi fun()|nil
---@field refreshPreviewTerrain fun()|nil
---@field getLevelSelectState fun(): table|nil
---@field getLevelSelectUiRoot fun(): userdata|nil
---@field setLevelSelectVisible fun(visible: boolean)|nil
---@field getMainMenuUiRoot fun(): userdata|nil
---@field attachEditorUiRoot fun(editorRoot: userdata)|nil
---@field setUiRoot fun(root: userdata|nil)|nil
---@field setEditorMode fun(active: boolean)|nil
---@field worldToCanvas fun(x: number, y: number, w: number|nil, h: number|nil): number, number, number, number|nil
---@field canvasToWorld fun(px: number, py: number, pw: number|nil, ph: number|nil): number, number, number, number|nil
---@field getObjectColor fun(objType: string): number, number, number, number|nil
---@field importTexture fun(path: string, name: string, cat: string|nil)|nil
---@field addBgLayer fun(path: string, name: string|nil)|nil
---@field removeBgLayer fun(index: number)|nil
---@field moveBgLayer fun(index: number, direction: number)|nil
---@field addObjTexLayer fun(objIndex: number, path: string, name: string|nil)|nil
---@field removeObjTexLayer fun(objIndex: number, layerIndex: number)|nil
---@field moveObjTexLayer fun(objIndex: number, layerIndex: number, direction: number)|nil
---@field applyColorToObject fun(objIndex: number, r: number, g: number, b: number, a: number|nil)|nil
---@field rgbToHex fun(r: number, g: number, b: number): string|nil
---@field hexToRgb fun(hex: string): number, number, number|nil
---@field exportLevelTerrainData fun(silent: boolean|nil)|nil
---@field importLevelData fun(filePath: string|nil): boolean|nil
---@field exportAISyncLog fun(): string|nil
---@field exportAISyncDiffPreview fun(): string|nil
---@field exportAISyncDebugLog fun(): string|nil
---@field previewAISyncBundle fun(json: string): table|nil
---@field getEditorConfig fun(): table|nil
---@field getPreviewServices fun(): table|nil
---@field createBackButton fun(opts: table): userdata|nil

---@type EditorHostImpl|nil
local impl_ = nil

local REQUIRED = {
    "getLevelData",
    "saveLevelData",
    "startPreview",
    "stopPreview",
    "showLevelSelect",
    "pushUndoState",
    "getGameState",
}

local function requireImpl()
    if not impl_ then
        error("[EditorHost] not installed — TitleMenu must call EditorHost.Install at startup", 3)
    end
    return impl_
end

local function callImpl(key, ...)
    local impl = requireImpl()
    local fn = impl[key]
    if type(fn) ~= "function" then
        error("[EditorHost] impl missing '" .. key .. "'", 3)
    end
    return fn(...)
end

local function callImplOptional(key, ...)
    local impl = requireImpl()
    local fn = impl[key]
    if type(fn) == "function" then
        return fn(...)
    end
    return nil
end

---@param impl EditorHostImpl
function M.Install(impl)
    assert(type(impl) == "table", "[EditorHost] Install: impl must be a table")
    for _, key in ipairs(REQUIRED) do
        assert(type(impl[key]) == "function", "[EditorHost] Install: missing required '" .. key .. "'")
    end
    if impl_ then
        print("[EditorHost] WARN: Install called again — replacing previous impl")
    end
    impl_ = impl
end

---@return boolean
function M.IsInstalled()
    return impl_ ~= nil
end

--- 仅供 editor-host / 宿主测试；editor/* 禁止调用
---@return EditorHostImpl
function M._GetImpl()
    return requireImpl()
end

-- ---------------------------------------------------------------------------
-- 关卡 / 流程
-- ---------------------------------------------------------------------------

---@return table
function M.GetLevelData()
    return callImpl("getLevelData")
end

---@param silent boolean|nil
function M.SaveLevelData(silent)
    callImpl("saveLevelData", silent)
end

function M.StartPreview()
    callImpl("startPreview")
end

function M.StopPreview()
    callImpl("stopPreview")
end

---@param chapterIdx number
function M.ShowLevelSelect(chapterIdx)
    callImpl("showLevelSelect", chapterIdx)
end

function M.PushUndoState()
    callImpl("pushUndoState")
end

---@return table
function M.GetGameState()
    return callImpl("getGameState")
end

function M.ExitLevelEditor()
    callImpl("exitLevelEditor")
end

function M.RebuildEditorUi()
    callImpl("rebuildEditorUi")
end

function M.RefreshPreviewTerrain()
    callImpl("refreshPreviewTerrain")
end

---@return table|nil
function M.GetLevelSelectState()
    return callImpl("getLevelSelectState")
end

---@return userdata|nil
function M.GetLevelSelectUiRoot()
    return callImpl("getLevelSelectUiRoot")
end

---@param visible boolean
function M.SetLevelSelectVisible(visible)
    callImpl("setLevelSelectVisible", visible)
end

---@return userdata|nil
function M.GetMainMenuUiRoot()
    return callImpl("getMainMenuUiRoot")
end

---@param editorRoot userdata
function M.AttachEditorUiRoot(editorRoot)
    callImpl("attachEditorUiRoot", editorRoot)
end

---@param root userdata|nil
function M.SetUiRoot(root)
    callImpl("setUiRoot", root)
end

---@param active boolean
function M.SetEditorMode(active)
    callImpl("setEditorMode", active)
end

-- ---------------------------------------------------------------------------
-- 画布 / 素材 / 颜色
-- ---------------------------------------------------------------------------

function M.WorldToCanvas(x, y, w, h)
    return callImpl("worldToCanvas", x, y, w, h)
end

function M.CanvasToWorld(px, py, pw, ph)
    return callImpl("canvasToWorld", px, py, pw, ph)
end

function M.GetObjectColor(objType)
    return callImpl("getObjectColor", objType)
end

function M.ImportTexture(path, name, cat)
    callImpl("importTexture", path, name, cat)
end

function M.AddBgLayer(path, name)
    callImpl("addBgLayer", path, name)
end

function M.RemoveBgLayer(index)
    callImpl("removeBgLayer", index)
end

function M.MoveBgLayer(index, direction)
    callImpl("moveBgLayer", index, direction)
end

function M.AddObjTexLayer(objIndex, path, name)
    callImpl("addObjTexLayer", objIndex, path, name)
end

function M.RemoveObjTexLayer(objIndex, layerIndex)
    callImpl("removeObjTexLayer", objIndex, layerIndex)
end

function M.MoveObjTexLayer(objIndex, layerIndex, direction)
    callImpl("moveObjTexLayer", objIndex, layerIndex, direction)
end

function M.ApplyColorToObject(objIndex, r, g, b, a)
    callImpl("applyColorToObject", objIndex, r, g, b, a)
end

function M.RGBtoHex(r, g, b)
    return callImpl("rgbToHex", r, g, b)
end

function M.HexToRGB(hex)
    return callImpl("hexToRgb", hex)
end

-- ---------------------------------------------------------------------------
-- 持久化 / AI Sync
-- ---------------------------------------------------------------------------

function M.ExportLevelTerrainData(silent)
    callImpl("exportLevelTerrainData", silent)
end

---@return boolean
function M.ImportLevelData(filePath)
    return callImpl("importLevelData", filePath)
end

function M.ExportAISyncLog()
    return callImpl("exportAISyncLog")
end

function M.ExportAISyncDiffPreview()
    return callImpl("exportAISyncDiffPreview")
end

function M.ExportAISyncDebugLog()
    return callImpl("exportAISyncDebugLog")
end

function M.PreviewAISyncBundle(json)
    return callImpl("previewAISyncBundle", json)
end

-- ---------------------------------------------------------------------------
-- M5 开源复用 Port：EditorConfig / PreviewServices / BackButton
-- ---------------------------------------------------------------------------

---@return table EditorConfig（当前项目为 GameConfig 表）
function M.GetEditorConfig()
    local cfg = callImplOptional("getEditorConfig")
    if cfg then
        return cfg
    end
    error("[EditorHost] getEditorConfig not provided by host adapter", 2)
end

---@return table PreviewServices { animation, combat, target }
function M.GetPreviewServices()
    local services = callImplOptional("getPreviewServices")
    if services then
        return services
    end
    return NullPreviewServices
end

---@param opts table { onClick:function, top:number?, left:number? }
---@return userdata|nil
function M.CreateBackButton(opts)
    local btn = callImplOptional("createBackButton", opts)
    if btn then
        return btn
    end
    local UI = require("urhox-libs/UI")
    opts = opts or {}
    return UI.Button {
        text = "返回",
        fontSize = 14,
        position = "absolute",
        top = opts.top or 10,
        left = opts.left or 10,
        onClick = opts.onClick,
    }
end

return M
