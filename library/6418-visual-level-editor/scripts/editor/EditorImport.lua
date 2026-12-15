local M = {}

--- 从 JSON 文件导入关卡完整数据，还原编辑器状态
--- @param context table
--- @param filePath string|nil 文件路径（默认 "levels/{ch}_{lv}.json"）
--- @return boolean success 是否成功
function M.ImportLevelData(context, filePath)
    local levelEditor = context.levelEditor
    local levelData = context.levelData
    local cjson = context.cjson
    local fileSystem = context.fileSystem
    local File = context.File
    local cache = context.cache
    local rebuild = context.rebuild

    local ch = levelEditor.chapterIdx
    local lv = levelEditor.levelIdx
    local key = ch .. "_" .. lv
    filePath = filePath or ("levels/" .. key .. ".json")

    -- 优先从可写沙箱目录读取（ExportLevelTerrainData 写入的位置）
    -- 这样用户编辑保存后再次进入能读到最新数据，不会被 assets/ 中的旧文件覆盖
    local jsonStr = nil
    if fileSystem:FileExists(filePath) then
        local sandboxFile = File(filePath, FILE_READ)
        if sandboxFile and sandboxFile:IsOpen() then
            jsonStr = sandboxFile:ReadString()
            sandboxFile:Close()
            print("[LEVEL IMPORT] 从沙箱读取: " .. filePath)
        end
    end
    if not jsonStr then
        -- Fallback: 从资源缓存读取（assets/ 打包资源）
        if not cache:Exists(filePath) then
            return false
        end
        local cacheFile = cache:GetFile(filePath)
        if not cacheFile or not cacheFile:IsOpen() then
            return false
        end
        jsonStr = cacheFile:ReadString()
        cacheFile:Close()
        print("[LEVEL IMPORT] 从资源缓存读取: " .. filePath)
    end

    -- 解析 JSON
    local ok, data = pcall(cjson.decode, jsonStr)
    if not ok or type(data) ~= "table" then
        print("[LEVEL IMPORT] JSON 解析失败: " .. filePath)
        return false
    end

    local LevelMigration = require("editor.LevelMigration")
    local migratedData, migrated, migrateErr = LevelMigration.Migrate(data)
    if not migratedData then
        print("[LEVEL IMPORT] 迁移失败: " .. tostring(migrateErr))
        return false
    end
    if migrated then
        print("[LEVEL IMPORT] 已迁移 " .. filePath .. " 到 version=" .. tostring(migratedData.version))
    end
    data = migratedData

    print("[LEVEL IMPORT] 开始导入 " .. filePath .. " (version=" .. tostring(data.version) .. ")")

    -- 还原世界尺寸
    if data.worldW then levelEditor.worldW = data.worldW end
    if data.worldH then levelEditor.worldH = data.worldH end

    -- 还原镜头范围
    if data.cameraBounds then
        levelEditor.cameraBoundsEnabled = data.cameraBounds.enabled ~= false
        levelEditor.cameraBounds.x = data.cameraBounds.x or 2
        levelEditor.cameraBounds.y = data.cameraBounds.y or 1
        levelEditor.cameraBounds.w = data.cameraBounds.w or 26
        levelEditor.cameraBounds.h = data.cameraBounds.h or 15.5
    end

    -- 还原角色渲染倍率
    if data.playerRenderScale then
        levelEditor.playerRenderScale = data.playerRenderScale
    end

    -- 还原角色垂直偏移
    if data.playerOffsetY then
        levelEditor.playerOffsetY = data.playerOffsetY
    end

    -- 还原玩家初始位置
    levelEditor.playerStartX = data.playerStartX  -- nil表示自动
    levelEditor.playerStartY = data.playerStartY

    -- 还原物件列表
    if data.objects then
        local objects = {}
        for _, o in ipairs(data.objects) do
            local obj = {
                type = o.type or "platform",
                x = o.x or 0,
                y = o.y or 0,
                w = o.w or 1,
                h = o.h or 1,
                name = o.name or "",
                objId = o.objId,  -- 稳定物件标识（旧关卡无此字段 → nil，由 MigrateIfNeeded 补充）
            }
            -- 旋转角度
            if o.rotation and o.rotation ~= 0 then
                obj.rotation = o.rotation
            end
            -- 颜色
            if o.color then
                obj.color = o.color
            end
            -- 贴图层
            if o.texLayers and #o.texLayers > 0 then
                obj.texLayers = {}
                for _, tl in ipairs(o.texLayers) do
                    local layerObj = {
                        path = tl.path,
                        name = tl.name,
                        opacity = tl.opacity or 1.0,
                        scaleW = tl.scaleW or 1.0,
                        scaleH = tl.scaleH or 1.0,
                        rotation = tl.rotation or 0,
                        visible = tl.visible ~= false,
                        lockAspect = tl.lockAspect or false,
                        offsetX = tl.offsetX or 0,
                        offsetY = tl.offsetY or 0,
                    }
                    -- 图层独立动态效果
                    if tl.effects and #tl.effects > 0 then
                        layerObj.effects = {}
                        for _, eff in ipairs(tl.effects) do
                            table.insert(layerObj.effects, { id = eff.id, params = eff.params or {} })
                        end
                    end
                    table.insert(obj.texLayers, layerObj)
                end
            end
            -- 触发器字段
            if obj.type == "trigger" then
                obj.triggerMethod = o.triggerMethod or "none"
                obj.triggerMethodDesc = o.triggerMethodDesc or ""
                obj.mappings = o.mappings or {}
                if o.triggerStrategy then
                    local SN = require("StrategyNode")
                    obj.triggerStrategy = SN.Deserialize(o.triggerStrategy)
                end
            end
            -- 执行器字段
            if obj.type == "executor" then
                obj.executorEffect = o.executorEffect or "none"
                obj.executorEffectDesc = o.executorEffectDesc or ""
                if o.executorStrategy then
                    local SN = require("StrategyNode")
                    obj.executorStrategy = SN.Deserialize(o.executorStrategy)
                end
            end
            -- 动态效果（通用）
            if o.effects and #o.effects > 0 then
                obj.effects = {}
                for _, eff in ipairs(o.effects) do
                    table.insert(obj.effects, { id = eff.id, params = eff.params or {} })
                end
            end
            table.insert(objects, obj)
        end
        levelEditor.objects[key] = objects
        -- 保存 nextObjId 到关卡元数据
        if not levelEditor.nextObjId then levelEditor.nextObjId = {} end
        levelEditor.nextObjId[key] = data.nextObjId or (#objects + 1)
    end

    -- 还原背景图层
    if data.bgLayers then
        levelEditor.bgLayers = {}
        for _, bg in ipairs(data.bgLayers) do
            local entry = {
                path = bg.path,
                name = bg.name,
                opacity = bg.opacity or 1.0,
                x = bg.x or 0,
                y = bg.y or 0,
                w = bg.w or 10,
                h = bg.h or 10,
                depth = bg.depth or 0,
                visible = bg.visible ~= false,
                lockAspect = bg.lockAspect or false,
                locked = true,  -- 重新进入编辑器时默认锁定，防止误操作
            }
            -- 还原动态效果
            if bg.effects and #bg.effects > 0 then
                entry.effects = {}
                for _, eff in ipairs(bg.effects) do
                    local p = {}
                    if eff.params then for k, v in pairs(eff.params) do p[k] = v end end
                    table.insert(entry.effects, { id = eff.id, params = p })
                end
            end
            table.insert(levelEditor.bgLayers, entry)
        end
        levelEditor.selectedBgLayer = nil
    end

    -- 还原自定义贴图素材库
    if data.customTextures then
        levelEditor.customTextures = {}
        for _, tex in ipairs(data.customTextures) do
            table.insert(levelEditor.customTextures, {
                path = tex.path,
                name = tex.name,
                cat = tex.cat or "misc",
            })
        end
    end

    -- 还原自定义预制体素材库
    levelEditor.customPrefabs = {}
    if data.customPrefabs then
        for _, prefabData in ipairs(data.customPrefabs) do
            table.insert(levelEditor.customPrefabs, prefabData)
        end
    end

    -- 还原关卡元数据
    if data.levelMeta then
        local chapterLevels = levelData and levelData[ch]
        if chapterLevels and chapterLevels[lv] then
            local ld = chapterLevels[lv]
            if data.levelMeta.name then ld.name = data.levelMeta.name end
            if data.levelMeta.difficulty then ld.difficulty = data.levelMeta.difficulty end
            if data.levelMeta.enemies then ld.enemies = data.levelMeta.enemies end
            if data.levelMeta.timeLimit then ld.timeLimit = data.levelMeta.timeLimit end
            if data.levelMeta.reward then ld.reward = data.levelMeta.reward end
            if data.levelMeta.description then ld.description = data.levelMeta.description end
        end
    end

    -- 还原预制体库数据（从 prefabs_library.json 恢复到虚拟FS）
    do
        local Prefab = require("editor.Prefab")
        local pfPath = "levels/prefabs_library.json"
        local pfJson = nil
        if fileSystem:FileExists(pfPath) then
            local pfFile = File(pfPath, FILE_READ)
            if pfFile and pfFile:IsOpen() then
                pfJson = pfFile:ReadString()
                pfFile:Close()
            end
        end
        if not pfJson and cache:Exists(pfPath) then
            local pfFile = cache:GetFile(pfPath)
            if pfFile and pfFile:IsOpen() then
                pfJson = pfFile:ReadString()
                pfFile:Close()
            end
        end
        if pfJson then
            local pOk, pData = pcall(cjson.decode, pfJson)
            if pOk and pData and pData.prefabs then
                fileSystem:CreateDir(Prefab.PREFAB_DIR)
                local count = 0
                for _, prefabData in ipairs(pData.prefabs) do
                    local name = prefabData.name or ("prefab_" .. count)
                    prefabData.name = name
                    local exists = false
                    for _, existing in ipairs(levelEditor.customPrefabs or {}) do
                        if existing.name == name then
                            exists = true
                            break
                        end
                    end
                    if not exists then
                        if not levelEditor.customPrefabs then levelEditor.customPrefabs = {} end
                        table.insert(levelEditor.customPrefabs, prefabData)
                    end
                    local pfFilePath = Prefab.PREFAB_DIR .. "/" .. name .. ".prefab.json"
                    local wf = File(pfFilePath, FILE_WRITE)
                    if wf:IsOpen() then
                        wf:WriteString(cjson.encode(prefabData))
                        wf:Close()
                        count = count + 1
                    end
                end
                if count > 0 then
                    print("[LEVEL IMPORT] 预制体库已恢复: " .. count .. " 个")
                end
            end
        end
    end

    -- 重置 UI 瞬态
    levelEditor.selectedObj = nil
    levelEditor.selectedBgLayer = nil

    -- 刷新编辑器 UI
    if levelEditor.active and levelEditor.uiRoot then
        rebuild()
    end

    print("[LEVEL IMPORT] 导入完成: " .. key .. " (" .. #(levelEditor.objects[key] or {}) .. " objects, "
        .. #(levelEditor.bgLayers or {}) .. " bgLayers)")
    return true
end

return M
