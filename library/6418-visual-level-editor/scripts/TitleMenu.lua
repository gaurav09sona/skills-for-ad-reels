-- ============================================================================
-- TitleMenu.lua
-- 关卡选择 + 关卡编辑器核心控制器（CRUD/Undo/Update）
-- 菜单/过场/章节/图层编辑 → menu/MenuFlow.lua
-- 编辑器UI构建 → editor/LevelEditorUI.lua
-- 预览系统 → editor/EditorPreview.lua
-- 画布渲染 → editor/EditorRenderer.lua
-- 全局状态 → editor/EditorState.lua
-- ============================================================================
local S = require("GameState")
local UI = require("urhox-libs/UI")
local NodeCanvas = require("NodeCanvas")
local EditorState = require("editor.EditorState")
local CanvasNavigationInteraction = require("editor.EditorCanvasNavigationInteraction")
local MouseCoordLabelUpdate = require("editor.EditorMouseCoordLabelUpdate")
local ShortcutInteraction = require("editor.EditorShortcutInteraction")
local CanvasInputContext = require("editor.EditorCanvasInputContext")
local UpdateGateInteraction = require("editor.EditorUpdateGateInteraction")
local ScrollAndOverlayGateInteraction = require("editor.EditorScrollAndOverlayGateInteraction")
local InteractionPipeline = require("editor.EditorInteractionPipeline")
local EditorEnterFlow = require("editor.EditorEnterFlow")
local EditorUndoState = require("editor.EditorUndoState")
local EditorUndoAction = require("editor.EditorUndoAction")
local EditorExport = require("editor.EditorExport")
local EditorImport = require("editor.EditorImport")
local EditorAISyncActions = require("editor-host.titlemenu.EditorAISyncActions")
local EditorLevelFlow = require("editor-host.titlemenu.EditorLevelFlow")
local EditorAssetActions = require("editor-host.titlemenu.EditorAssetActions")
local EditorLoopActions = require("editor-host.titlemenu.EditorLoopActions")
local EditorPersistenceActions = require("editor-host.titlemenu.EditorPersistenceActions")
local EditorCoreBridge = require("editor-host.titlemenu.EditorCoreBridge")
local ChapterBg = require("menu.ChapterBg")
local LevelDataService = require("editor.LevelDataService")
local EventBus = require("editor.EventBus")

local M = {}
local MenuFlow = require("menu.MenuFlow")
local levelEditor_ = EditorState.state

local CHAPTER_DATA = LevelDataService.GetChapterData()

local function getLevelDataRef()
    return LevelDataService.GetLevelData()
end

local function setLevelDataRef(data)
    LevelDataService.SetLevelData(data)
    MenuFlow.levelData_ = LevelDataService.GetLevelData()
end

-- ============================================================================
-- 关卡选择状态
-- ============================================================================
local levelSelect_ = {
    active = false,
    uiRoot = nil,
    chapterIndex = 1,   -- 当前章节索引
    editorActive = false,
    editorPanel = nil,
    editorLevelIdx = nil,  -- 正在编辑的关卡索引
}

-- ============================================================================
-- 菜单/过场/章节/图层编辑（已提取到 menu/MenuFlow.lua）
-- ============================================================================
M.ShowTransition = MenuFlow.ShowTransition
M.UpdateTransition = MenuFlow.UpdateTransition
M.IsTransitionActive = MenuFlow.IsTransitionActive
M.ShowTitleScreen = MenuFlow.ShowTitleScreen
M.DismissTitleScreen = MenuFlow.DismissTitleScreen
M.ShowMainMenu = MenuFlow.ShowMainMenu
M.ShowMenuPanel = MenuFlow.ShowMenuPanel
M.CloseMenuPanel = MenuFlow.CloseMenuPanel
M.IsMenuPanelOpen = MenuFlow.IsMenuPanelOpen
M.ShowChapterSelect = MenuFlow.ShowChapterSelect
M.CloseChapterSelect = MenuFlow.CloseChapterSelect
M.IsChapterSelectOpen = MenuFlow.IsChapterSelectOpen
M.ChapterNavigate = MenuFlow.ChapterNavigate
M.LayoutChapterCards = MenuFlow.LayoutChapterCards
M.UpdateChapterSelect = MenuFlow.UpdateChapterSelect
M.EnterGameFromMenu = MenuFlow.EnterGameFromMenu
M.EnterGameWorld = MenuFlow.EnterGameWorld
M.ReturnToChapterSelect = MenuFlow.ReturnToChapterSelect
M.UpdateMainMenuAnimation = MenuFlow.UpdateMainMenuAnimation
M.BuildLayerEditor = MenuFlow.BuildLayerEditor
M.RefreshLayerEditor = MenuFlow.RefreshLayerEditor
M.CreateBgLayerRow = MenuFlow.CreateBgLayerRow
M.CreateUILayerRow = MenuFlow.CreateUILayerRow
M.ApplyBgLayerPos = MenuFlow.ApplyBgLayerPos
M.ApplyUILayerPos = MenuFlow.ApplyUILayerPos
M.MoveUILayer = MenuFlow.MoveUILayer
M.RebuildUILayerContainer = MenuFlow.RebuildUILayerContainer
M.ShowLayerEditorExport = MenuFlow.ShowLayerEditorExport
-- ============================================================================
-- 关卡选择页面
-- ============================================================================
-- [Flow]
EditorLevelFlow.Bind(M, {
    levelSelect = levelSelect_,
    levelEditor = levelEditor_,
    CHAPTER_DATA = CHAPTER_DATA,
    getLevelData = getLevelDataRef,
    ChapterBg = ChapterBg,
    UI = UI,
    S = S,
})

-- ============================================================================
-- 关卡内编辑器（地形/平台/障碍/机关）
-- ============================================================================

-- 编辑器 UI 构建（已提取到 editor/LevelEditorUI.lua）
local LevelEditorUI = require("editor.LevelEditorUI")
M.BuildLevelEditorUI = LevelEditorUI.BuildLevelEditorUI
---@diagnostic disable-next-line: assign-type-mismatch
M.BuildPropsPanel = LevelEditorUI.BuildPropsPanel

--- 世界坐标转画布像素（含平移偏移）
-- 坐标转换（转发到 EditorState）
M.WorldToCanvas = EditorState.WorldToCanvas
M.CanvasToWorld = EditorState.CanvasToWorld
M.GetObjectColor = EditorState.GetObjectColor

-- [Asset]
EditorAssetActions.Bind(M, {
    levelEditor = levelEditor_,
})

-- [Loop]
EditorLoopActions.Bind(M, {
    levelEditor = levelEditor_,
    NodeCanvas = NodeCanvas,
    UpdateGateInteraction = UpdateGateInteraction,
    ScrollAndOverlayGateInteraction = ScrollAndOverlayGateInteraction,
    CanvasNavigationInteraction = CanvasNavigationInteraction,
    MouseCoordLabelUpdate = MouseCoordLabelUpdate,
    ShortcutInteraction = ShortcutInteraction,
    CanvasInputContext = CanvasInputContext,
    InteractionPipeline = InteractionPipeline,
    input = input,
    graphics = graphics,
    UI = UI,
    EditorUndoState = EditorUndoState,
    EditorUndoAction = EditorUndoAction,
})

-- [Sync]
EditorAISyncActions.Bind(M, {
    levelEditor = levelEditor_,
    rebuild = M.BuildLevelEditorUI,
})

-- [Persistence]
EditorPersistenceActions.Bind(M, {
    levelEditor = levelEditor_,
    CHAPTER_DATA = CHAPTER_DATA,
    levelData = LevelDataService.GetLevelData(),
    UI = UI,
    cjson = cjson,
    fileSystem = fileSystem,
    File = File,
    ui = ui,
    cache = cache,
    EditorExport = EditorExport,
    EditorImport = EditorImport,
})

-- [Bridge]
EditorCoreBridge.Bind(M, {
    levelEditor = levelEditor_,
    EditorEnterFlow = EditorEnterFlow,
    getLevelDataRef = getLevelDataRef,
    setLevelDataRef = setLevelDataRef,
})

-- M0/M1: EditorHost 须在 EditorPreview require 之前 Install
M.levelSelect_ = levelSelect_

local EditorHost = require("editor-host.EditorHost")
local EditorHostAdapterImpl = require("editor-host.EditorHostAdapterImpl")
---@type EditorHostImpl
local editorHostImpl = EditorHostAdapterImpl.Build(M, {
    gameState = S,
    levelSelect = levelSelect_,
    levelDataService = LevelDataService,
    menuFlow = MenuFlow,
})
EditorHost.Install(editorHostImpl)

-- [Preview]
-- ============================================================================
-- 预览模式（已提取到 editor/EditorPreview.lua）
-- ============================================================================
local EditorPreview = require("editor.EditorPreview")
M.StartPreview = EditorPreview.StartPreview
M.StopPreview = EditorPreview.StopPreview
M.RefreshPreviewTerrain = EditorPreview.RefreshPreviewTerrain
M.UpdatePreview = EditorPreview.UpdatePreview
M.IsPreviewActive = EditorPreview.IsPreviewActive
M.JustStoppedPreview = EditorPreview.JustStoppedPreview
M.HandlePreviewBeginContact = EditorPreview.HandlePreviewBeginContact
M.HandlePreviewEndContact = EditorPreview.HandlePreviewEndContact
M.DrawPreview = EditorPreview.DrawPreview
M._executeStrategy = EditorPreview._executeStrategy

-- 编辑器画布渲染（已提取到 editor/EditorRenderer.lua）
local EditorRenderer = require("editor.EditorRenderer")
M.DrawEditorCanvasTextures = EditorRenderer.DrawEditorCanvasTextures

-- P0: EventBus Undo 回调注入（打破 EventBus → TitleMenu 环）
EventBus.SetPushUndoCallback(function()
    M.PushUndoState()
end)

-- P0: 预览过关流程回调（PreviewStrategy 不直接 import 菜单）
EditorPreview.SetOnPreviewWin(function(chIdx, lvIdx)
    if MenuFlow.MarkLevelCleared then
        MenuFlow.MarkLevelCleared(chIdx, lvIdx)
    end
    M.ShowTransition(function()
        EditorPreview.StopPreview()
        M.ShowLevelSelect(chIdx)
    end)
end)

local OverlayBridge = require("render.OverlayBridge")
OverlayBridge.Register({
    isPreviewActive = M.IsPreviewActive,
    isLevelEditorOpen = M.IsLevelEditorOpen,
    drawPreview = M.DrawPreview,
    drawEditorCanvas = M.DrawEditorCanvasTextures,
})

return M
