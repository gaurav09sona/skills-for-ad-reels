-- ============================================================================
-- Renderer.lua - NanoVG 渲染入口（薄门面）
-- HandleRender / CalcLetterbox 保留于此；游戏绘制委托 GameRenderer
-- ============================================================================

local C = require("GameConfig")
local S = require("GameState")
local WorldMap = require("WorldMap")
local Enemy = require("Enemy")
local BatEnemy = require("BatEnemy")
local CastleEnemies = require("CastleEnemies")
local GameRenderer = require("render.GameRenderer")
local OverlayBridge = require("render.OverlayBridge")

local M = {}

-- ============================================================================
-- 16:9 Letterbox 计算（SHOW_ALL 策略）
-- 返回: offsetX, offsetY, viewW, viewH（安全区域在物理屏幕中的位置和尺寸）
-- ============================================================================
local TARGET_ASPECT = 16 / 9

function M.CalcLetterbox(physW, physH)
    local screenAspect = physW / physH
    local viewW, viewH, offsetX, offsetY
    if screenAspect > TARGET_ASPECT then
        viewH = physH
        viewW = physH * TARGET_ASPECT
        offsetX = (physW - viewW) / 2
        offsetY = 0
    else
        viewW = physW
        viewH = physW / TARGET_ASPECT
        offsetX = 0
        offsetY = (physH - viewH) / 2
    end
    return offsetX, offsetY, viewW, viewH
end

-- ============================================================================
-- 主渲染入口（NanoVGRender 事件调用）
-- ============================================================================
function M.HandleRender(eventType, eventData)
    if S.nvg == nil then return end

    local physW = graphics:GetWidth()
    local physH = graphics:GetHeight()

    nvgBeginFrame(S.nvg, physW, physH, 1.0)

    local ox, oy, viewW, viewH = M.CalcLetterbox(physW, physH)

    nvgBeginPath(S.nvg)
    nvgRect(S.nvg, 0, 0, physW, physH)
    nvgFillColor(S.nvg, nvgRGBA(0, 0, 0, 255))
    nvgFill(S.nvg)

    nvgSave(S.nvg)
    nvgTranslate(S.nvg, ox, oy)

    if S.showTitleScreen or S.showMainMenu then
        OverlayBridge.Draw(S.nvg, viewW, viewH)
        nvgRestore(S.nvg)
        nvgEndFrame(S.nvg)
        return
    end

    local width = viewW
    local height = viewH

    if WorldMap.IsOnMap() then
        WorldMap.DrawMap(width, height)
        nvgRestore(S.nvg)
        nvgEndFrame(S.nvg)
        return
    end

    local camPos = S.cameraNode and S.cameraNode.worldPosition or Vector3(0, 0, -10)
    local camX, camY = camPos.x, camPos.y

    GameRenderer.DrawBackground(width, height, camX, camY)
    GameRenderer.DrawPlatforms(width, height, camX, camY)
    GameRenderer.DrawProjectiles(width, height, camX, camY)

    if S.isCharging then
        if S.currentCharacter == 2 then
            GameRenderer.DrawChargeEffectChar2(width, height, camX, camY)
        else
            GameRenderer.DrawChargeEffect(width, height, camX, camY)
        end
    end

    if S.isHealing then
        GameRenderer.DrawHealEffect(width, height, camX, camY)
    end

    Enemy.Draw(width, height, camX, camY, C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.PIXELS_PER_UNIT)
    BatEnemy.Draw(width, height, camX, camY, C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.PIXELS_PER_UNIT)
    CastleEnemies.Draw(width, height, camX, camY, C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.PIXELS_PER_UNIT)

    GameRenderer.DrawPlayer(width, height, camX, camY)
    GameRenderer.DrawIceCrystals(width, height, camX, camY)
    GameRenderer.DrawHPMPBars(width, height)

    if not S.editorMode and S.debugDraw then
        GameRenderer.DrawDebugInfo(width, height)
    end

    Enemy.DrawHealthBars(width, height, camX, camY, C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.PIXELS_PER_UNIT)
    BatEnemy.DrawHealthBars(width, height, camX, camY, C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.PIXELS_PER_UNIT)
    CastleEnemies.DrawHealthBars(width, height, camX, camY, C.SCREEN_WIDTH, C.SCREEN_HEIGHT, C.PIXELS_PER_UNIT)

    local GMConsole = require("GMConsole")
    GMConsole.Draw(width, height)

    if S.editorMode then
        local SpriteEditor = require("SpriteEditor")
        SpriteEditor.DrawPreview(width, height)
    end

    nvgRestore(S.nvg)
    nvgEndFrame(S.nvg)
end

-- ============================================================================
-- 转发 GameRenderer 公开绘制 API（无外部调用方，保留兼容）
-- ============================================================================
function M.PhysicsToScreen(physX, physY, camX, camY)
    return GameRenderer.PhysicsToScreen(physX, physY, camX, camY)
end

function M.DrawBackground(width, height, camX, camY)
    return GameRenderer.DrawBackground(width, height, camX, camY)
end

function M.DrawPlatforms(width, height, camX, camY)
    return GameRenderer.DrawPlatforms(width, height, camX, camY)
end

function M.DrawProjectiles(width, height, camX, camY)
    return GameRenderer.DrawProjectiles(width, height, camX, camY)
end

function M.DrawChargeEffect(width, height, camX, camY)
    return GameRenderer.DrawChargeEffect(width, height, camX, camY)
end

function M.DrawChargeEffectChar2(width, height, camX, camY)
    return GameRenderer.DrawChargeEffectChar2(width, height, camX, camY)
end

function M.DrawHealEffect(width, height, camX, camY)
    return GameRenderer.DrawHealEffect(width, height, camX, camY)
end

function M.DrawIceCrystals(width, height, camX, camY)
    return GameRenderer.DrawIceCrystals(width, height, camX, camY)
end

function M.DrawPlayer(width, height, camX, camY)
    return GameRenderer.DrawPlayer(width, height, camX, camY)
end

function M.DrawWingsEffect(cx, cy, playerSize)
    return GameRenderer.DrawWingsEffect(cx, cy, playerSize)
end

function M.DrawSpriteFrame(img, frame, cx, cy, size, flipH)
    return GameRenderer.DrawSpriteFrame(img, frame, cx, cy, size, flipH)
end

function M.DrawHPMPBars(width, height)
    return GameRenderer.DrawHPMPBars(width, height)
end

function M.DrawDebugInfo(width, height)
    return GameRenderer.DrawDebugInfo(width, height)
end

return M
