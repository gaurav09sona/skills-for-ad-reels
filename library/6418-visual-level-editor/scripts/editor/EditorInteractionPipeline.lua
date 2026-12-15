local ShortcutInteraction = require("editor.EditorShortcutInteraction")
local TextureToolInteraction = require("editor.EditorTextureToolInteraction")
local TextureToolObjectClickInteraction = require("editor.EditorTextureToolObjectClickInteraction")
local SelectDeletePrecheckInteraction = require("editor.EditorSelectDeletePrecheckInteraction")
local BgLayerHitInteraction = require("editor.EditorBgLayerHitInteraction")
local CamBoundsInteraction = require("editor.EditorCamBoundsInteraction")
local BgLayerDragInteraction = require("editor.EditorBgLayerDragInteraction")
local MappingClickInteraction = require("editor.EditorMappingClickInteraction")
local SelectDeleteInteraction = require("editor.EditorSelectDeleteInteraction")
local CanvasPanPotentialInteraction = require("editor.EditorCanvasPanPotentialInteraction")
local ObjectDragInteraction = require("editor.EditorObjectDragInteraction")
local CanvasPanDragInteraction = require("editor.EditorCanvasPanDragInteraction")
local MouseReleaseInteraction = require("editor.EditorMouseReleaseInteraction")

local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mouseOverAISync = context.mouseOverAISync
    local inputCtx = context.inputCtx
    local worldToCanvas = context.worldToCanvas
    local canvasToWorld = context.canvasToWorld
    local pushUndoState = context.pushUndoState
    local rebuild = context.rebuild

    -- 快捷键优先（Ctrl+Z / Delete / Ctrl+C）
    local UI = require("urhox-libs/UI")
    local EditorUndoAction = require("editor.EditorUndoAction")
    if ShortcutInteraction.Handle({
        levelEditor = levelEditor,
        input = input,
        UI = UI,
        undo = function()
            EditorUndoAction.UndoLevelEditor(levelEditor, rebuild or function() end)
        end,
        pushUndoState = pushUndoState or function() end,
        rebuild = rebuild or function() end,
    }) then
        return true
    end

    local objects = inputCtx.objects
    local gridSize = inputCtx.gridSize
    local canvasW = inputCtx.canvasW
    local canvasH = inputCtx.canvasH
    local mx = inputCtx.mx
    local my = inputCtx.my
    local localX = inputCtx.localX
    local localY = inputCtx.localY
    local contentX = inputCtx.contentX
    local contentY = inputCtx.contentY
    local mouseDown = inputCtx.mouseDown
    local mousePressed = inputCtx.mousePressed
    local mouseReleased = inputCtx.mouseReleased

    TextureToolInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseDown = mouseDown,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        mx = mx,
        my = my,
        objects = objects,
        worldToCanvas = worldToCanvas,
        pushUndoState = pushUndoState,
        rebuild = rebuild,
        textureToolObjectClickInteractionHandle = TextureToolObjectClickInteraction.Handle,
    })

    SelectDeletePrecheckInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        objects = objects,
        worldToCanvas = worldToCanvas,
    })

    BgLayerHitInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        mx = mx,
        my = my,
        worldToCanvas = worldToCanvas,
        pushUndoState = pushUndoState,
        rebuild = rebuild,
    })

    CamBoundsInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseDown = mouseDown,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        mx = mx,
        my = my,
        worldToCanvas = worldToCanvas,
        rebuild = rebuild,
    })

    BgLayerDragInteraction.Handle({
        levelEditor = levelEditor,
        mouseDown = mouseDown,
        mx = mx,
        my = my,
        canvasW = canvasW,
        canvasH = canvasH,
        rebuild = rebuild,
    })

    MappingClickInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        objects = objects,
        worldToCanvas = worldToCanvas,
        pushUndoState = pushUndoState,
        rebuild = rebuild,
    })

    if SelectDeleteInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        mx = mx,
        my = my,
        objects = objects,
        worldToCanvas = worldToCanvas,
        pushUndoState = pushUndoState,
        rebuild = rebuild,
    }) then
        return true
    end

    CanvasPanPotentialInteraction.Handle({
        levelEditor = levelEditor,
        mousePressed = mousePressed,
        mouseOverAISync = mouseOverAISync,
        localX = localX,
        localY = localY,
        canvasW = canvasW,
        canvasH = canvasH,
        contentX = contentX,
        contentY = contentY,
        mx = mx,
        my = my,
        objects = objects,
        worldToCanvas = worldToCanvas,
    })

    ObjectDragInteraction.Handle({
        levelEditor = levelEditor,
        mouseDown = mouseDown,
        mx = mx,
        my = my,
        contentX = contentX,
        contentY = contentY,
        gridSize = gridSize,
        objects = objects,
        canvasToWorld = canvasToWorld,
        pushUndoState = pushUndoState,
    })

    CanvasPanDragInteraction.Handle({
        levelEditor = levelEditor,
        mouseDown = mouseDown,
        mx = mx,
        my = my,
    })

    MouseReleaseInteraction.Handle({
        levelEditor = levelEditor,
        mouseReleased = mouseReleased,
        objects = objects,
        rebuild = rebuild,
    })

    return false
end

return M
