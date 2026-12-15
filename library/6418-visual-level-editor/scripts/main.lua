-- ============================================================================
-- 2D 横板平台跳跃 - 可视化关卡编辑器（skill 直接复用版）
-- 使用 EditorHost Port/Adapter 模式集成 @normi_visual-level-editor
-- ============================================================================

require "LuaScripts/Utilities/Sample"
local UI = require("urhox-libs/UI")
local S = require("GameState")
local C = require("GameConfig")
local EditorHost = require("editor-host.EditorHost")
local EditorState = require("editor.EditorState")

-- 注意：以下模块依赖 EditorHost 已安装，延迟到 Start() 中 require
local LevelEditorUI
local EditorPreview
local EditorRenderer
local EditorInteractionPipeline
local PreviewRender

-- ============================================================================
-- EditorHost 适配器（白盒项目实现）
-- ============================================================================
local function buildHostAdapter()
    local levelEditor = EditorState.state
    return {
        -- === 必需接口 ===
        getLevelData = function()
            local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
            return levelEditor.objects[key] or {}
        end,

        saveLevelData = function(silent)
            -- 导出 JSON
            local EditorExport = require("editor.EditorExport")
            EditorExport.ExportLevelTerrainData({ levelEditor = levelEditor, silent = silent, cjson = cjson, fileSystem = fileSystem, File = File, UI = UI, ui = ui })
        end,

        startPreview = function()
            EditorPreview.StartPreview()
        end,

        stopPreview = function()
            EditorPreview.StopPreview()
        end,

        showLevelSelect = function(chapterIdx)
            -- 单关卡项目，空实现
        end,

        pushUndoState = function()
            local EditorUndoState = require("editor.EditorUndoState")
            EditorUndoState.PushUndoState(levelEditor)
        end,

        getGameState = function()
            return S
        end,

        -- === 扩展接口 ===
        exitLevelEditor = function()
            levelEditor.active = false
        end,

        rebuildEditorUi = function()
            LevelEditorUI.BuildLevelEditorUI()
        end,

        refreshPreviewTerrain = function()
            EditorPreview.RefreshPreviewTerrain()
        end,

        getLevelSelectState = function() return nil end,
        getLevelSelectUiRoot = function() return nil end,
        setLevelSelectVisible = function(v) end,
        getMainMenuUiRoot = function() return S.mainMenuUIRoot end,

        attachEditorUiRoot = function(root)
            -- 编辑器 UI 直接设为 root
            UI.SetRoot(root)
        end,

        setUiRoot = function(root)
            UI.SetRoot(root)
        end,

        setEditorMode = function(active)
            S.editorMode = active
            levelEditor.active = active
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

        -- 贴图操作
        importTexture = function(path, name, cat)
            if not levelEditor.customTextures then levelEditor.customTextures = {} end
            -- 避免重复
            for _, t in ipairs(levelEditor.customTextures) do
                if t.path == path then return end
            end
            table.insert(levelEditor.customTextures, { path = path, name = name or path, cat = cat or "other" })
        end,
        addBgLayer = function(path, name)
            local EditorChange = require("editor.EditorChange")
            EditorChange.emit({
                type = "bg_add",
                data = {
                    path = path,
                    name = name or "背景",
                    x = 0,
                    y = 0,
                    w = levelEditor.worldW or 30,
                    h = levelEditor.worldH or 17,
                    opacity = 1.0,
                    depth = 0,
                    visible = true,
                    lockAspect = false,
                },
            })
            LevelEditorUI.BuildLevelEditorUI()
        end,
        removeBgLayer = function(idx)
            if levelEditor.bgLayers and levelEditor.bgLayers[idx] then
                local EditorChange = require("editor.EditorChange")
                EditorChange.emit({ type = "bg_remove", index = idx, name = levelEditor.bgLayers[idx].name or "" })
                LevelEditorUI.BuildLevelEditorUI()
            end
        end,
        moveBgLayer = function(idx, dir)
            if not levelEditor.bgLayers then return end
            local newIdx = idx + dir
            if newIdx < 1 or newIdx > #levelEditor.bgLayers then return end
            local EditorChange = require("editor.EditorChange")
            EditorChange.emit({ type = "bg_layer_move", fromIndex = idx, toIndex = newIdx })
            LevelEditorUI.BuildLevelEditorUI()
        end,
        addObjTexLayer = function(objIndex, path, name)
            local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
            local objects = levelEditor.objects[key]
            if not objects or not objects[objIndex] then return end
            local obj = objects[objIndex]
            local EditorChange = require("editor.EditorChange")
            EditorChange.emit({
                type = "tex_layer_add",
                objId = obj.objId,
                data = {
                    path = path,
                    name = name or "贴图",
                    visible = true,
                    opacity = 1.0,
                    scaleW = 1.0,
                    scaleH = 1.0,
                    offsetX = 0,
                    offsetY = 0,
                    rotation = 0,
                    lockAspect = false,
                },
            })
            LevelEditorUI.BuildLevelEditorUI()
        end,
        removeObjTexLayer = function(objIndex, layerIndex)
            local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
            local objects = levelEditor.objects[key]
            if not objects or not objects[objIndex] then return end
            local obj = objects[objIndex]
            if obj.texLayers and obj.texLayers[layerIndex] then
                local EditorChange = require("editor.EditorChange")
                EditorChange.emit({
                    type = "tex_layer_remove",
                    objId = obj.objId,
                    layerIndex = layerIndex,
                    name = obj.texLayers[layerIndex].name or "",
                })
                LevelEditorUI.BuildLevelEditorUI()
            end
        end,
        moveObjTexLayer = function(objIndex, layerIndex, dir)
            local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
            local objects = levelEditor.objects[key]
            if not objects or not objects[objIndex] then return end
            local obj = objects[objIndex]
            if not obj.texLayers then return end
            local newIdx = layerIndex + dir
            if newIdx < 1 or newIdx > #obj.texLayers then return end
            local EditorChange = require("editor.EditorChange")
            EditorChange.emit({ type = "tex_layer_move", objId = obj.objId, fromIndex = layerIndex, toIndex = newIdx })
            LevelEditorUI.BuildLevelEditorUI()
        end,
        applyColorToObject = function(objIndex, r, g, b, a)
            local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
            local objects = levelEditor.objects[key]
            if not objects or not objects[objIndex] then return end
            objects[objIndex].color = { r, g, b, a or 255 }
        end,
        rgbToHex = function(r, g, b)
            return string.format("#%02X%02X%02X", r, g, b)
        end,
        hexToRgb = function(hex)
            local r = tonumber(hex:sub(2,3), 16) or 0
            local g = tonumber(hex:sub(4,5), 16) or 0
            local b = tonumber(hex:sub(6,7), 16) or 0
            return r, g, b
        end,

        -- 持久化
        exportLevelTerrainData = function(silent)
            local EditorExport = require("editor.EditorExport")
            EditorExport.ExportLevelTerrainData({
                levelEditor = levelEditor,
                CHAPTER_DATA = { { name = "第1章" } },
                menuFlowLevelData = nil,
                silent = silent,
                cjson = cjson,
                fileSystem = fileSystem,
                File = File,
                UI = UI,
                ui = ui,
            })
        end,
        importLevelData = function(filePath)
            local EditorImport = require("editor.EditorImport")
            return EditorImport.ImportLevelData({
                levelEditor = levelEditor,
                cjson = cjson,
                fileSystem = fileSystem,
                File = File,
                cache = cache,
                filePath = filePath,
            })
        end,
        exportAISyncLog = function()
            local EventBus = require("editor.EventBus")
            local patches = EventBus.GetActivePatches()
            if #patches == 0 then return "{}" end
            local events = {}
            for _, entry in ipairs(patches) do
                if entry.event then events[#events + 1] = entry.event end
            end
            local output = { version = 4, kind = "ai_sync", format = "grouped", levelKey = "1_1", events = events }
            local ok, json = pcall(cjson.encode, output)
            if ok then
                EventBus.MarkSynced("1_1")
                return json
            end
            return "{}"
        end,
        exportAISyncDiffPreview = function()
            local EventBus = require("editor.EventBus")
            local patches = EventBus.GetActivePatches()
            if #patches == 0 then return "" end
            local lines = { "=== 操作摘要 ===" }
            for _, entry in ipairs(patches) do
                local ev = entry.event
                if ev then
                    lines[#lines + 1] = (ev.type or "?") .. " objId=" .. tostring(ev.objId or "")
                end
            end
            return table.concat(lines, "\n")
        end,
        exportAISyncDebugLog = function()
            local EventBus = require("editor.EventBus")
            local log = EventBus.GetLog(50)
            if #log == 0 then return "(空日志)" end
            local lines = { "[EventBus Debug Log] 最近 " .. #log .. " 条:" }
            for i, entry in ipairs(log) do
                local ev = entry.event or {}
                local state = entry.state or "?"
                local t = string.format("%.2f", entry.time or 0)
                lines[#lines + 1] = string.format("#%d [%s] t=%s %s objId=%s %s",
                    entry.patchId or i, state, t,
                    ev.type or "?", tostring(ev.objId or ""),
                    ev.field and ("." .. ev.field .. "=" .. tostring(ev.value)) or "")
            end
            return table.concat(lines, "\n")
        end,
        previewAISyncBundle = function(json)
            if not json or json == "" then
                return { ok = false, errors = { "输入为空" } }
            end
            local parseOk, data = pcall(cjson.decode, json)
            if not parseOk or type(data) ~= "table" then
                return { ok = false, errors = { "JSON 解析失败" } }
            end
            -- 生成 changes 列表供面板展示
            local changes = {}
            local events = data.events or {}
            local objects = data.objects or {}
            -- 从 grouped v4 格式解析
            for _, obj in ipairs(objects) do
                local ops = obj.ops or {}
                for _, op in ipairs(ops) do
                    local summary = ""
                    if op.t == "createObj" then
                        summary = "[+] 创建 " .. (op.objType or "对象") .. string.format(" (%.1f, %.1f)", op.x or 0, op.y or 0)
                    elseif op.t == "deleteObj" then
                        summary = "[-] 删除对象 #" .. tostring(obj.id)
                    elseif op.t == "transform" then
                        summary = "[→] 移动 #" .. tostring(obj.id) .. string.format(" → (%.1f, %.1f)", op.x or 0, op.y or 0)
                    elseif op.t == "resize" then
                        summary = "[↔] 缩放 #" .. tostring(obj.id) .. string.format(" → %.1f×%.1f", op.w or 0, op.h or 0)
                    elseif op.t == "setProp" then
                        summary = "[✏] #" .. tostring(obj.id) .. "." .. (op.field or "?") .. " = " .. tostring(op.value)
                    else
                        summary = "[" .. (op.t or "?") .. "] #" .. tostring(obj.id)
                    end
                    changes[#changes + 1] = { summary = summary }
                end
            end
            -- 从 flat events 格式解析
            for _, ev in ipairs(events) do
                local summary = (ev.type or "?") .. " objId=" .. tostring(ev.objId or "")
                changes[#changes + 1] = { summary = summary }
            end
            local result = {
                ok = true,
                changeCount = #changes,
                opCount = #changes,
                changes = changes,
                previewId = os.clock(),
            }
            -- 设置到 levelEditor 供面板展示
            levelEditor.pendingPatchPreview = { preview = result, previewId = result.previewId }
            return result
        end,

        -- M5 Port
        getEditorConfig = function()
            return C
        end,
        getPreviewServices = function()
            return require("editor-host.NullPreviewServices")
        end,
        createBackButton = function(opts)
            return UI.Button {
                text = "返回", fontSize = 14,
                position = "absolute", top = opts.top or 10, left = opts.left or 10,
                paddingLeft = 12, paddingRight = 12, paddingTop = 6, paddingBottom = 6,
                backgroundColor = {80, 50, 50, 220}, borderRadius = 6,
                fontColor = {255, 255, 255, 255},
                onClick = opts.onClick,
            }
        end,
    }
end

-- ============================================================================
-- Start
-- ============================================================================
function Start()
    SampleStart()

    -- NanoVG
    S.nvg = nvgCreate(1)
    if not S.nvg then
        print("ERROR: nvgCreate failed")
        return
    end
    nvgCreateFont(S.nvg, "sans", "Fonts/MiSans-Regular.ttf")

    -- 空场景
    S.scene = Scene()
    S.scene:CreateComponent("Octree")
    S.cameraNode = S.scene:CreateChild("Camera")
    local cam = S.cameraNode:CreateComponent("Camera")
    cam.orthographic = true
    cam.orthoSize = 10
    S.cameraNode.position = Vector3(0, 0, -10)
    renderer:SetViewport(0, Viewport:new(S.scene, cam))

    -- UI
    UI.Init({
        fonts = { { family = "sans", weights = { normal = "Fonts/MiSans-Regular.ttf" } } },
        scale = UI.Scale.DEFAULT,
    })

    -- 安装 EditorHost 适配器（必须在 require 编辑器模块之前）
    EditorHost.Install(buildHostAdapter())

    -- 现在安全 require 依赖 EditorHost 的模块
    LevelEditorUI = require("editor.LevelEditorUI")
    EditorPreview = require("editor.EditorPreview")
    EditorRenderer = require("editor.EditorRenderer")
    EditorInteractionPipeline = require("editor.EditorInteractionPipeline")
    PreviewRender = require("editor.preview.PreviewRender")

    -- 修复 #1: 设置 EventBus undo 回调（Emit 链路自动创建 undo 快照）
    local EventBus = require("editor.EventBus")
    EventBus.SetPushUndoCallback(function()
        EditorHost.PushUndoState()
    end)

    -- 初始化编辑器状态
    local levelEditor = EditorState.state
    levelEditor.active = true
    levelEditor.chapterIdx = 1
    levelEditor.levelIdx = 1
    levelEditor.toolbarH = levelEditor.toolbarH or 50
    levelEditor.margin = levelEditor.margin or 8
    local key = "1_1"

    -- 优先从已保存的关卡文件加载（沙箱 > 资源缓存）
    local imported = false
    local EditorImport = require("editor.EditorImport")
    local importOk = pcall(function()
        imported = EditorImport.ImportLevelData({
            levelEditor = levelEditor,
            cjson = cjson,
            fileSystem = fileSystem,
            File = File,
            cache = cache,
            filePath = "levels/" .. key .. ".json",
        })
    end)
    if not importOk then imported = false end

    -- 无存档时使用默认关卡
    if not imported or not levelEditor.objects[key] or #levelEditor.objects[key] == 0 then
        levelEditor.objects[key] = {
            { type = "ground", x = 0, y = 16, w = 30, h = 1, name = "地面" },
            { type = "platform", x = 4, y = 13, w = 3, h = 0.5, name = "平台1" },
            { type = "platform", x = 10, y = 11, w = 2.5, h = 0.5, name = "平台2" },
            { type = "platform", x = 16, y = 9, w = 3, h = 0.5, name = "平台3" },
            { type = "platform", x = 22, y = 7, w = 2, h = 0.5, name = "高台" },
        }
        levelEditor.playerStartX = 2
        levelEditor.playerStartY = 14.5
    end
    -- 导入素材到贴图库
    if not levelEditor.customTextures then levelEditor.customTextures = {} end
    table.insert(levelEditor.customTextures, {
        path = "image/5373a7b31e5012967a90af43bae92375.png",
        name = "导入素材",
        cat = "prop",
    })

    -- 确保所有物件有 objId（PatchCompiler/LevelPatch 按 objId 定位物件）
    local ObjIdUtil = require("editor.ObjIdUtil")
    if not levelEditor.nextObjId then levelEditor.nextObjId = {} end
    local idState = { nextObjId = levelEditor.nextObjId[key] or (#levelEditor.objects[key] + 1) }
    ObjIdUtil.MigrateIfNeeded(levelEditor.objects[key], idState)
    levelEditor.nextObjId[key] = idState.nextObjId

    -- 构建编辑器 UI
    LevelEditorUI.BuildLevelEditorUI()

    -- 事件
    SubscribeToEvent("Update", "HandleUpdate")
    SubscribeToEvent(S.nvg, "NanoVGRender", "HandleRender")
    SubscribeToEvent("PhysicsBeginContact2D", "HandlePhysicsBeginContact")
    SubscribeToEvent("PhysicsEndContact2D", "HandlePhysicsEndContact")

    print("=== 可视化关卡编辑器（skill 直接复用版）===")
end

function Stop()
    UI.Shutdown()
    if S.nvg then nvgDelete(S.nvg) end
end

-- ============================================================================
-- Update
-- ============================================================================
local EditorCanvasInputContext = require("editor.EditorCanvasInputContext")
local EditorCanvasNavigation = require("editor.EditorCanvasNavigationInteraction")
local NodeCanvas = require("NodeCanvas")

function HandleUpdate(eventType, eventData)
    local dt = eventData["TimeStep"]:GetFloat()
    local levelEditor = EditorState.state

    if levelEditor.previewActive then
        EditorPreview.UpdatePreview(dt)
    elseif levelEditor.active then
        -- NodeCanvas 激活时：仅处理其输入，跳过编辑器交互
        if NodeCanvas.IsActive() then
            NodeCanvas.HandleInput(dt)
            return
        end
        -- 画布导航（WASD + 滚轮缩放）
        local mouseOverAISync = EditorCanvasNavigation.Handle({
            dt = dt,
            levelEditor = levelEditor,
            input = input,
            graphics = graphics,
            UI = UI,
            rebuild = function() LevelEditorUI.BuildLevelEditorUI() end,
        })

        -- 构建输入上下文
        local inputCtx = EditorCanvasInputContext.Build(levelEditor, input, graphics)

        -- 交互管线
        EditorInteractionPipeline.Handle({
            levelEditor = levelEditor,
            mouseOverAISync = mouseOverAISync,
            inputCtx = inputCtx,
            worldToCanvas = function(x, y, w, h)
                return EditorState.WorldToCanvas(x, y, w, h)
            end,
            canvasToWorld = function(px, py, pw, ph)
                return EditorState.CanvasToWorld(px, py, pw, ph)
            end,
            pushUndoState = function()
                EditorHost.PushUndoState()
            end,
            rebuild = function()
                LevelEditorUI.BuildLevelEditorUI()
            end,
        })
    end
end

-- ============================================================================
-- Render
-- ============================================================================
function HandleRender(eventType, eventData)
    if not S.nvg then return end
    local vg = S.nvg
    local physW = graphics:GetWidth()
    local physH = graphics:GetHeight()
    local levelEditor = EditorState.state

    if levelEditor.previewActive then
        -- 预览渲染
        nvgBeginFrame(vg, physW, physH, 1.0)
        PreviewRender.DrawPreview(vg, physW, physH)
        nvgEndFrame(vg)
    else
        -- 编辑器画布渲染
        nvgBeginFrame(vg, physW, physH, 1.0)
        EditorRenderer.DrawEditorCanvasTextures(vg, physW, physH)
        nvgEndFrame(vg)
    end
end

-- ============================================================================
-- Physics
-- ============================================================================
function HandlePhysicsBeginContact(eventType, eventData)
    EditorPreview.HandlePreviewBeginContact(eventType, eventData)
end

function HandlePhysicsEndContact(eventType, eventData)
    EditorPreview.HandlePreviewEndContact(eventType, eventData)
end
