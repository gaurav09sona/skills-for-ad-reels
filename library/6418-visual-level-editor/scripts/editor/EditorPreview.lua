-- ============================================================================
-- editor/EditorPreview.lua
-- 预览/仿真系统（从 TitleMenu.lua 提取，语义不变）
-- ============================================================================
local Host = require("editor-host.EditorHost")
local UI = require("urhox-libs/UI")
local EditorState = require("editor.EditorState")
require("effects.builtin")  -- 注册内置效果
local EffectRegistry = require("effects.EffectRegistry")
local DialogManager = require("dialog.DialogManager")
local PreviewLifecycle = require("editor.preview.PreviewLifecycle")
local PreviewContact = require("editor.preview.PreviewContact")
local PreviewUpdate = require("editor.preview.PreviewUpdate")
local PreviewStrategy = require("editor.preview.PreviewStrategy")
local PreviewRuntime = require("editor.preview.PreviewRuntime")
local PreviewRuntimeMotion = require("editor.preview.PreviewRuntimeMotion")
local PreviewRender = require("editor.preview.PreviewRender")

PreviewRuntime.Bind(Host.GetGameState())

local onPreviewWin_ = nil

local P = {}
local levelEditor_ = EditorState.state

-- ============================================================================
-- 缓动函数 & 路径求值工具
-- ============================================================================

local EASE_FNS = {
    linear    = function(t) return t end,
    easeIn    = function(t) return t * t end,
    easeOut   = function(t) return 1 - (1 - t) * (1 - t) end,
    easeInOut = function(t)
        if t < 0.5 then return 2 * t * t
        else return 1 - 2 * (1 - t) * (1 - t) end
    end,
}

--- 根据路径类型和 pathPoints 创建求值函数 f(t) -> worldX, worldY
--- pathPoints 中的 x/y 是绝对世界目标坐标（Y-up），不是偏移量
--- @param pathType string
--- @param pathPoints table
--- @param originX number 物件初始世界坐标 X
--- @param originY number 物件初始世界坐标 Y
--- @return function evaluator(t:0-1) -> x, y
local function createPathEvaluator(pathType, pathPoints, originX, originY)
    if pathType == "none" then
        -- 瞬移：直接返回目标位置
        local pt = pathPoints[1] or { x = originX, y = originY }
        local endX = pt.x or originX
        local endY = pt.y or originY
        return function(_) return endX, endY end
    elseif pathType == "linear" then
        -- pathPoints[1] = {x=目标X, y=目标Y}
        local pt = pathPoints[1] or { x = originX, y = originY }
        local endX = pt.x or originX
        local endY = pt.y or originY
        return function(t)
            return originX + (endX - originX) * t, originY + (endY - originY) * t
        end
    elseif pathType == "bezier" then
        -- pathPoints[1] = {x, y, cx, cy} (目标坐标 + 控制点坐标，均为绝对坐标)
        local pt = pathPoints[1] or { x = originX, y = originY, cx = originX, cy = originY }
        local endX = pt.x or originX
        local endY = pt.y or originY
        local ctrlX = pt.cx or originX
        local ctrlY = pt.cy or originY
        return function(t)
            -- 二次贝塞尔: B(t) = (1-t)^2*P0 + 2(1-t)t*P1 + t^2*P2
            local u = 1 - t
            local x = u * u * originX + 2 * u * t * ctrlX + t * t * endX
            local y = u * u * originY + 2 * u * t * ctrlY + t * t * endY
            return x, y
        end
    elseif pathType == "circle" then
        -- pathPoints[1] = {radius, startAngle(deg), endAngle(deg)} (圆弧保持相对方式)
        local pt = pathPoints[1] or { radius = 2, startAngle = 0, endAngle = 360 }
        local r = pt.radius or 2
        local sa = math.rad(pt.startAngle or 0)
        local ea = math.rad(pt.endAngle or 360)
        return function(t)
            local angle = sa + (ea - sa) * t
            return originX + math.cos(angle) * r, originY + math.sin(angle) * r
        end
    elseif pathType == "custom" then
        -- pathPoints = 多个途经点，绝对世界坐标
        if #pathPoints == 0 then
            return function(_) return originX, originY end
        end
        -- 构建世界坐标列表（含起始点）
        local pts = { { x = originX, y = originY } }
        for _, p in ipairs(pathPoints) do
            table.insert(pts, { x = p.x or originX, y = p.y or originY })
        end
        -- 计算各段长度
        local segLens = {}
        local totalLen = 0
        for i = 2, #pts do
            local dx = pts[i].x - pts[i-1].x
            local dy = pts[i].y - pts[i-1].y
            local len = math.sqrt(dx * dx + dy * dy)
            segLens[i-1] = len
            totalLen = totalLen + len
        end
        if totalLen == 0 then
            return function(_) return originX, originY end
        end
        return function(t)
            local dist = t * totalLen
            local accum = 0
            for i = 1, #segLens do
                if accum + segLens[i] >= dist then
                    local segT = (dist - accum) / segLens[i]
                    local ax, ay = pts[i].x, pts[i].y
                    local bx, by = pts[i+1].x, pts[i+1].y
                    return ax + (bx - ax) * segT, ay + (by - ay) * segT
                end
                accum = accum + segLens[i]
            end
            return pts[#pts].x, pts[#pts].y
        end
    end
    -- fallback
    return function(_) return originX, originY end
end

--- 粒子方向映射
local PARTICLE_DIR_MAP = {
    up    = { x = 0, y = 1 },
    down  = { x = 0, y = -1 },
    left  = { x = -1, y = 0 },
    right = { x = 1, y = 0 },
    radial= { x = 0, y = 0 },  -- 特殊：随机方向
}

--- 颜色名称映射
local FLASH_COLOR_MAP = {
    white  = { 255, 255, 255 },
    red    = { 255, 60, 60 },
    blue   = { 80, 140, 255 },
    green  = { 60, 255, 100 },
    yellow = { 255, 240, 60 },
}

-- ============================================================================
-- 碰撞形状工厂（OCP: 新增形状只需在此 table 加一行）
-- ============================================================================

local SHAPE_CREATORS = {
    box = function(node, obj)
        local shape = node:CreateComponent("CollisionBox2D")
        shape:SetSize(obj.w, obj.h)
        return shape
    end,

    circle = function(node, obj)
        local shape = node:CreateComponent("CollisionCircle2D")
        shape.radius = obj.circleRadius or (math.min(obj.w, obj.h) / 2)
        return shape
    end,

}

--- 根据 obj.collisionShape 创建碰撞体（替换硬编码 CollisionBox2D）
--- @param node any Urho2D node
--- @param obj table 物件数据
--- @return any|nil shape component
local function createCollisionShape(node, obj)
    local shapeType = obj.collisionShape or "box"
    local creator = SHAPE_CREATORS[shapeType]
    if not creator then
        print("[WARN] 未知碰撞形状: " .. tostring(shapeType) .. ", fallback to box")
        creator = SHAPE_CREATORS.box
    end
    local shape = creator(node, obj)
    if shape then
        shape.friction = obj.friction or 0.3
        shape.restitution = obj.restitution or 0.0
        shape.categoryBits = 1
    end
    return shape
end

-- ============================================================================
-- 滞空滑翔策略接口
-- 通过替换 P.hangGlideStrategy 可自定义触发条件
-- ============================================================================

--- 滞空滑翔是否启用（X键切换，默认禁用）
P.hangGlideEnabled = true

--- 滞空触发条件策略函数
--- @param ctx table {onGround, jumpHeld, isHanging, hangCooldown, velY, jumpWasCut}
--- @return boolean 是否允许进入滞空
P.hangGlideStrategy = function(ctx)
    -- 碎片数==3时才允许滞空滑翔
    local fragments = (levelEditor_.previewItems or {})["light_fragment"] or 0
    return P.hangGlideEnabled
        and fragments >= 3
        and not ctx.onGround
        and ctx.jumpHeld
        and not ctx.isHanging
        and ctx.hangCooldown <= 0
        and ctx.velY < 0
        and not ctx.jumpWasCut
end

--- 获取/缓存NanoVG贴图句柄（从 TitleMenu 复制，纯工具函数）
local function GetNvgTexture(vg, path)
    if not path or path == "" then return nil end
    if levelEditor_.nvgTextures[path] then
        return levelEditor_.nvgTextures[path]
    end
    local handle = nvgCreateImage(vg, path, 0)
    if handle and handle > 0 then
        levelEditor_.nvgTextures[path] = handle
        return handle
    end
    return nil
end

local function lifecycleContext()
    return {
        levelEditor = levelEditor_,
        UI = UI,
        DialogManager = DialogManager,
        createCollisionShape = createCollisionShape,
        stopPreview = function() P.StopPreview() end,
    }
end
PreviewStrategy.Bind(P, {
    levelEditor = levelEditor_,
    PARTICLE_DIR_MAP = PARTICLE_DIR_MAP,
    DialogManager = DialogManager,
    createPathEvaluator = createPathEvaluator,
    EASE_FNS = EASE_FNS,
    getOnPreviewWin = function() return onPreviewWin_ end,
})
PreviewRuntimeMotion.Bind(P, {
    levelEditor = levelEditor_,
})
PreviewRender.Bind(P, {
    levelEditor = levelEditor_,
    EffectRegistry = EffectRegistry,
    GetNvgTexture = GetNvgTexture,
    FLASH_COLOR_MAP = FLASH_COLOR_MAP,
})

function P.StartPreview()
    PreviewLifecycle.StartPreview(lifecycleContext())
end

--- 停止预览模式
function P.StopPreview()
    PreviewLifecycle.StopPreview(lifecycleContext())
end

--- 预览中打开/关闭编辑器
-- ToggleEditorInPreview 已移除（预览模式不再提供编辑器入口，防止多次叠加）

--- 预览模式中刷新地形（编辑器修改后重新生成）
function P.RefreshPreviewTerrain()
    PreviewLifecycle.RefreshPreviewTerrain(lifecycleContext())
end

--- 预览模式每帧更新（角色移动和相机）
function P.UpdatePreview(dt)
    PreviewUpdate.UpdatePreview({
        levelEditor = levelEditor_,
        DialogManager = DialogManager,
        api = P,
    }, dt)
end

--- 预览是否激活
function P.IsPreviewActive()
    return levelEditor_.previewActive
end

--- 预览刚退出（同帧标志，防止ESC连锁）
function P.JustStoppedPreview()
    return levelEditor_.justStoppedPreview == true
end

--- 预览物理碰撞处理（从main.lua的全局handler调用）
function P.HandlePreviewBeginContact(eventType, eventData)
    PreviewContact.HandlePreviewBeginContact({
        levelEditor = levelEditor_,
    }, eventType, eventData)
end
function P.HandlePreviewEndContact(eventType, eventData)
    PreviewContact.HandlePreviewEndContact({
        levelEditor = levelEditor_,
    }, eventType, eventData)
end

-- 渲染主逻辑已迁移到 preview/PreviewRender.lua

-- ============================================================================
-- 动作节点运行时更新
-- ============================================================================

-- runtime 运动/镜头/粒子逻辑已迁移到 preview/PreviewRuntimeMotion.lua
-- play_fx/策略执行已迁移到 preview/PreviewStrategy.lua

--- 预览过关回调（由 TitleMenu 注册，避免 preview → menu 硬依赖）
---@param fn function|nil fn(chapterIdx, levelIdx, winType)
function P.SetOnPreviewWin(fn)
    onPreviewWin_ = fn
end

return P
