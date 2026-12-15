-- ============================================================================
-- editor-host/EditorHostAdapterImpl.lua
-- TapMaker 默认宿主实现：转发至 TitleMenu Facade + LevelDataService + GameState
-- Bind 模块位于 editor-host/titlemenu/*；仅由 TitleMenu 启动时 Build + EditorHost.Install。
-- ============================================================================

local EditorState = require("editor.EditorState")
local PreviewServicesAdapter = require("editor-host.PreviewServicesAdapter")

local M = {}

---@class EditorHostBuildContext
---@field gameState table GameState 模块表
---@field levelSelect table TitleMenu.levelSelect_ 引用
---@field levelDataService table editor.LevelDataService 模块
---@field menuFlow table|nil menu.MenuFlow 模块（预留 MenuFlow 能力，M0 未直接使用）

---@param titleMenu table TitleMenu 模块表（Bind 完成后的 M）
---@param ctx EditorHostBuildContext
---@return table EditorHostImpl
function M.Build(titleMenu, ctx)
    local S = ctx.gameState
    local levelSelect_ = ctx.levelSelect
    local LevelDataService = ctx.levelDataService

    local function levelSelectUiRoot()
        return levelSelect_ and levelSelect_.uiRoot or nil
    end

    local function attachEditorRoot(editorRoot)
        local root = levelSelectUiRoot()
        if root then
            root:AddChild(editorRoot)
        elseif S.mainMenuUIRoot then
            S.mainMenuUIRoot:AddChild(editorRoot)
        end
    end

    return {
        -- ===== M0 必需 =====
        getLevelData = function()
            return LevelDataService.GetLevelData()
        end,

        saveLevelData = function(silent)
            if titleMenu.ExportLevelTerrainData then
                titleMenu.ExportLevelTerrainData(silent)
            end
        end,

        startPreview = function()
            titleMenu.StartPreview()
        end,

        stopPreview = function()
            titleMenu.StopPreview()
        end,

        showLevelSelect = function(chapterIdx)
            titleMenu.ShowLevelSelect(chapterIdx)
        end,

        pushUndoState = function()
            titleMenu.PushUndoState()
        end,

        getGameState = function()
            return S
        end,

        -- ===== M1+ 扩展（Impl 已就绪，EditorHost 静态 API 后续按需暴露） =====
        exitLevelEditor = function()
            titleMenu.ExitLevelEditor()
        end,

        rebuildEditorUi = function()
            titleMenu.BuildLevelEditorUI()
        end,

        refreshPreviewTerrain = function()
            titleMenu.RefreshPreviewTerrain()
        end,

        getLevelSelectState = function()
            return levelSelect_
        end,

        getLevelSelectUiRoot = levelSelectUiRoot,

        setLevelSelectVisible = function(visible)
            local root = levelSelectUiRoot()
            if root then
                root:SetVisible(visible)
            end
        end,

        getMainMenuUiRoot = function()
            return S.mainMenuUIRoot
        end,

        attachEditorUiRoot = attachEditorRoot,

        setUiRoot = function(root)
            local UI = require("urhox-libs/UI")
            UI.SetRoot(root)
        end,

        setEditorMode = function(active)
            S.editorMode = active
        end,

        worldToCanvas = function(x, y, w, h)
            return EditorState.WorldToCanvas(x, y, w, h)
        end,

        canvasToWorld = function(px, py, pw, ph)
            return EditorState.CanvasToWorld(px, py, pw, ph)
        end,

        getObjectColor = function(objType)
            return EditorState.GetObjectColor(objType)
        end,

        importTexture = function(path, name, cat)
            titleMenu.ImportTexture(path, name, cat)
        end,

        addBgLayer = function(path, name)
            titleMenu.AddBgLayer(path, name)
        end,

        removeBgLayer = function(index)
            titleMenu.RemoveBgLayer(index)
        end,

        moveBgLayer = function(index, direction)
            titleMenu.MoveBgLayer(index, direction)
        end,

        addObjTexLayer = function(objIndex, path, name)
            titleMenu.AddObjTexLayer(objIndex, path, name)
        end,

        removeObjTexLayer = function(objIndex, layerIndex)
            titleMenu.RemoveObjTexLayer(objIndex, layerIndex)
        end,

        moveObjTexLayer = function(objIndex, layerIndex, direction)
            titleMenu.MoveObjTexLayer(objIndex, layerIndex, direction)
        end,

        applyColorToObject = function(objIndex, r, g, b, a)
            titleMenu.ApplyColorToObject(objIndex, r, g, b, a)
        end,

        rgbToHex = function(r, g, b)
            return titleMenu.RGBtoHex(r, g, b)
        end,

        hexToRgb = function(hex)
            return titleMenu.HexToRGB(hex)
        end,

        exportLevelTerrainData = function(silent)
            titleMenu.ExportLevelTerrainData(silent)
        end,

        importLevelData = function(filePath)
            return titleMenu.ImportLevelData(filePath)
        end,

        exportAISyncLog = function()
            return titleMenu.ExportAISyncLog()
        end,

        exportAISyncDiffPreview = function()
            return titleMenu.ExportAISyncDiffPreview()
        end,

        exportAISyncDebugLog = function()
            return titleMenu.ExportAISyncDebugLog()
        end,

        previewAISyncBundle = function(json)
            return titleMenu.PreviewAISyncBundle(json)
        end,

        -- ===== M5 开源复用 Port =====
        getEditorConfig = function()
            return require("GameConfig")
        end,

        getPreviewServices = function()
            return PreviewServicesAdapter.Build()
        end,

        createBackButton = function(opts)
            local BackButton = require("menu.BackButton")
            return BackButton.Create(opts)
        end,
    }
end

return M
