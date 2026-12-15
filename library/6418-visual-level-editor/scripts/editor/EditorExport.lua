local M = {}

function M.ExportLevelTerrainData(context, silent)
    local levelEditor = context.levelEditor
    local CHAPTER_DATA = context.CHAPTER_DATA
    local levelData = context.levelData
    local UI = context.UI
    local cjson = context.cjson
    local fileSystem = context.fileSystem
    local File = context.File
    local ui = context.ui

    local ch = levelEditor.chapterIdx
    local lv = levelEditor.levelIdx
    local key = ch .. "_" .. lv
    local objects = levelEditor.objects[key] or {}
    local chapName = CHAPTER_DATA[ch] and CHAPTER_DATA[ch].name or ("第" .. ch .. "章")
    local chapterLevels = levelData and levelData[ch]
    local lvName = (chapterLevels and chapterLevels[lv] and chapterLevels[lv].name) or ("关卡" .. lv)

    -- 序列化单个物件
    local function serializeObject(obj)
        local o = {
            type = obj.type,
            x = obj.x,
            y = obj.y,
            w = obj.w,
            h = obj.h,
            name = obj.name or "",
            objId = obj.objId,  -- 稳定物件标识
        }
        -- 旋转角度（非零时才保存）
        if obj.rotation and obj.rotation ~= 0 then
            o.rotation = obj.rotation
        end
        -- 颜色
        if obj.color then
            o.color = obj.color  -- {r, g, b, a}
        end
        -- 贴图层
        if obj.texLayers and #obj.texLayers > 0 then
            o.texLayers = {}
            for _, layer in ipairs(obj.texLayers) do
                local layerData = {
                    path = layer.path,
                    name = layer.name,
                    opacity = layer.opacity,
                    scaleW = layer.scaleW,
                    scaleH = layer.scaleH,
                    rotation = layer.rotation or 0,
                    visible = layer.visible,
                    lockAspect = layer.lockAspect or false,
                    offsetX = layer.offsetX or 0,
                    offsetY = layer.offsetY or 0,
                }
                -- 图层独立动态效果
                if layer.effects and #layer.effects > 0 then
                    layerData.effects = {}
                    for _, eff in ipairs(layer.effects) do
                        local p = {}
                        if eff.params then for k, v in pairs(eff.params) do p[k] = v end end
                        table.insert(layerData.effects, { id = eff.id, params = p })
                    end
                end
                table.insert(o.texLayers, layerData)
            end
        end
        -- 触发器专有字段
        if obj.type == "trigger" then
            o.triggerMethod = obj.triggerMethod or "none"
            if o.triggerMethod == "other" and obj.triggerMethodDesc and obj.triggerMethodDesc ~= "" then
                o.triggerMethodDesc = obj.triggerMethodDesc
            end
            if obj.mappings and #obj.mappings > 0 then
                o.mappings = obj.mappings
            end
            if obj.triggerStrategy and obj.triggerStrategy.rootId then
                local SN = require("StrategyNode")
                o.triggerStrategy = SN.Serialize(obj.triggerStrategy)
            end
        end
        -- 执行器专有字段
        if obj.type == "executor" then
            o.hasCollision = true
            o.executorEffect = obj.executorEffect or "none"
            if o.executorEffect == "other" and obj.executorEffectDesc and obj.executorEffectDesc ~= "" then
                o.executorEffectDesc = obj.executorEffectDesc
            end
            if obj.executorStrategy and obj.executorStrategy.rootId then
                local SN = require("StrategyNode")
                o.executorStrategy = SN.Serialize(obj.executorStrategy)
            end
        end
        -- 动态效果（通用，所有物件类型均可配置）
        if obj.effects and #obj.effects > 0 then
            o.effects = {}
            for _, eff in ipairs(obj.effects) do
                table.insert(o.effects, { id = eff.id, params = eff.params })
            end
        end
        return o
    end

    -- 序列化物件列表
    local serializedObjects = {}
    for _, obj in ipairs(objects) do
        table.insert(serializedObjects, serializeObject(obj))
    end

    -- 序列化背景图层
    local serializedBgLayers = {}
    if levelEditor.bgLayers then
        for _, bg in ipairs(levelEditor.bgLayers) do
            local bgEntry = {
                path = bg.path,
                name = bg.name,
                opacity = bg.opacity,
                x = bg.x,
                y = bg.y,
                w = bg.w,
                h = bg.h,
                depth = bg.depth,
                visible = bg.visible,
                lockAspect = bg.lockAspect or false,
            }
            -- 序列化动态效果
            if bg.effects and #bg.effects > 0 then
                bgEntry.effects = {}
                for _, eff in ipairs(bg.effects) do
                    local p = {}
                    if eff.params then for k, v in pairs(eff.params) do p[k] = v end end
                    table.insert(bgEntry.effects, { id = eff.id, params = p })
                end
            end
            table.insert(serializedBgLayers, bgEntry)
        end
    end

    -- 序列化自定义贴图素材
    local serializedCustomTextures = {}
    if levelEditor.customTextures then
        for _, tex in ipairs(levelEditor.customTextures) do
            table.insert(serializedCustomTextures, {
                path = tex.path,
                name = tex.name,
                cat = tex.cat,
            })
        end
    end

    -- 序列化自定义预制体素材库
    local serializedCustomPrefabs = {}
    if levelEditor.customPrefabs then
        for _, prefab in ipairs(levelEditor.customPrefabs) do
            table.insert(serializedCustomPrefabs, prefab)
        end
    end

    -- 序列化关卡元数据（行为规则）
    local levelMeta = nil
    local chapterLevelData = levelData and levelData[ch]
    if chapterLevelData and chapterLevelData[lv] then
        local ld = chapterLevelData[lv]
        levelMeta = {
            name = ld.name,
            difficulty = ld.difficulty,
            enemies = ld.enemies,
            timeLimit = ld.timeLimit,
            reward = ld.reward,
            description = ld.description or "",
        }
    end

    -- 组装完整导出数据
    local LevelMigration = require("editor.LevelMigration")
    local exportData = {
        version = LevelMigration.CURRENT_VERSION,
        chapter = ch,
        level = lv,
        key = key,
        chapterName = chapName,
        levelName = lvName,
        -- 关卡行为元数据
        levelMeta = levelMeta,
        -- 世界尺寸参数
        worldW = levelEditor.worldW,
        worldH = levelEditor.worldH,
        -- 镜头范围
        cameraBounds = {
            enabled = levelEditor.cameraBoundsEnabled,
            x = levelEditor.cameraBounds.x,
            y = levelEditor.cameraBounds.y,
            w = levelEditor.cameraBounds.w,
            h = levelEditor.cameraBounds.h,
        },
        -- 角色渲染倍率
        playerRenderScale = levelEditor.playerRenderScale or 1.0,
        -- 角色垂直偏移
        playerOffsetY = levelEditor.playerOffsetY or 0.0,
        -- 玩家初始位置（nil时不写入，预览时自动计算）
        playerStartX = levelEditor.playerStartX,
        playerStartY = levelEditor.playerStartY,
        -- 物件稳定标识：下一个可分配 ID
        nextObjId = levelEditor.nextObjId and levelEditor.nextObjId[key] or (#objects + 1),
        -- 地形物件
        objects = serializedObjects,
        -- 背景图层
        bgLayers = serializedBgLayers,
        -- 自定义贴图素材库
        customTextures = serializedCustomTextures,
        -- 自定义预制体素材库
        customPrefabs = serializedCustomPrefabs,
    }

    -- 编码为 JSON
    local exportJson = cjson.encode(exportData)

    -- 写入文件（游戏虚拟FS，用于游戏内持久化）
    fileSystem:CreateDir("levels")
    local filePath = "levels/" .. key .. ".json"
    local file = File(filePath, FILE_WRITE)
    local writeOk = false
    if file:IsOpen() then
        file:WriteString(exportJson)
        file:Close()
        writeOk = true
        print("[LEVEL EXPORT] 已写入文件: " .. filePath)
    else
        print("[LEVEL EXPORT] 写入文件失败: " .. filePath)
    end

    -- 同步保存预制体库数据
    do
        local Prefab = require("editor.Prefab")
        local allPrefabs = {}
        if levelEditor.customPrefabs and #levelEditor.customPrefabs > 0 then
            for _, prefabData in ipairs(levelEditor.customPrefabs) do
                allPrefabs[#allPrefabs + 1] = prefabData
            end
        else
            local prefabList = Prefab.ListPrefabs()
            for _, pInfo in ipairs(prefabList) do
                local data = Prefab.LoadPrefab(pInfo.filePath)
                if data then
                    allPrefabs[#allPrefabs + 1] = data
                end
            end
        end
        if #allPrefabs > 0 then
            local prefabJson = cjson.encode({ version = 1, prefabs = allPrefabs })
            fileSystem:CreateDir("levels")
            local pfPath = "levels/prefabs_library.json"
            local pfFile = File(pfPath, FILE_WRITE)
            if pfFile:IsOpen() then
                pfFile:WriteString(prefabJson)
                pfFile:Close()
                print("[LEVEL EXPORT] 预制体库已同步保存: " .. pfPath .. " (" .. #allPrefabs .. " 个)")
            end
        end
    end

    -- 打印到控制台（带明确标记，便于AI检索）
    print("===LEVEL_EXPORT_START===")
    print(exportJson)
    print("===LEVEL_EXPORT_END===")

    -- 静默模式时不显示UI（从 CloseEditorToGame 调用时使用）
    if silent then return end

    -- 显示导出面板
    local statusText = writeOk
        and ("已导出到 " .. filePath)
        or "导出失败（文件写入错误）"
    local exportOverlay = UI.Panel {
        id = "terrain_export_overlay",
        position = "absolute", top = "8%", left = "20%",
        width = "60%",
        backgroundColor = {0, 0, 0, 245},
        borderRadius = 12, borderWidth = 1, borderColor = {100, 180, 255, 150},
        paddingTop = 20, paddingBottom = 20,
        paddingLeft = 20, paddingRight = 20,
        flexDirection = "column", gap = 12,
        children = {
            UI.Label {
                text = "关卡数据导出（JSON）",
                fontSize = 15, fontColor = {180, 220, 255, 255},
            },
            UI.Label {
                text = statusText,
                fontSize = 12, fontColor = writeOk and {120, 255, 120, 255} or {255, 120, 120, 255},
            },
            UI.Panel {
                width = "100%", maxHeight = 350,
                backgroundColor = {20, 20, 40, 255},
                borderRadius = 6,
                paddingTop = 12, paddingBottom = 12,
                paddingLeft = 12, paddingRight = 12,
                overflow = "scroll",
                children = {
                    UI.Label {
                        text = exportJson, fontSize = 11,
                        fontColor = {180, 255, 180, 255},
                    },
                },
            },
            UI.Panel {
                flexDirection = "row", gap = 12,
                children = {
                    UI.Button {
                        id = "export_copy_btn",
                        text = "复制JSON", fontSize = 13,
                        width = 100, height = 32,
                        backgroundColor = {50, 120, 180, 220}, borderRadius = 6,
                        justifyContent = "center", alignItems = "center",
                        fontColor = {255,255,255,255},
                        onClick = function()
                            ui.useSystemClipboard = true
                            ui.clipboardText = exportJson
                            local btn = levelEditor.uiRoot:FindById("export_copy_btn")
                            if btn then btn:SetText("已复制!") end
                        end,
                    },
                    UI.Button {
                        text = "关闭", fontSize = 13,
                        width = 100, height = 32,
                        backgroundColor = {100, 60, 60, 220}, borderRadius = 6,
                        justifyContent = "center", alignItems = "center",
                        fontColor = {255,255,255,255},
                        onClick = function()
                            local overlay = levelEditor.uiRoot:FindById("terrain_export_overlay")
                            if overlay then overlay:Destroy() end
                        end,
                    },
                },
            },
        },
    }
    levelEditor.uiRoot:AddChild(exportOverlay)
end

return M
