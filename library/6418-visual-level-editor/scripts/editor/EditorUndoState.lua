local M = {}

function M.PushUndoState(levelEditor)
    local ch = levelEditor.chapterIdx
    local lv = levelEditor.levelIdx
    local key = ch .. "_" .. lv
    local objects = levelEditor.objects[key] or {}
    -- 深拷贝当前对象列表（完整复制所有属性，包括贴图/效果/触发器/执行器）
    local snapshot = {}
    for i, obj in ipairs(objects) do
        local copy = { type = obj.type, x = obj.x, y = obj.y, w = obj.w, h = obj.h, name = obj.name, objId = obj.objId }
        -- 颜色
        if obj.color then
            copy.color = { obj.color[1], obj.color[2], obj.color[3], obj.color[4] }
        end
        -- 旧式单贴图（兼容）
        if obj.texture then
            copy.texture = obj.texture
            copy.textureName = obj.textureName
            copy.texScaleW = obj.texScaleW
            copy.texScaleH = obj.texScaleH
        end
        -- 多贴图图层（深拷贝）
        if obj.texLayers and #obj.texLayers > 0 then
            copy.texLayers = {}
            for _, layer in ipairs(obj.texLayers) do
                local layerCopy = {
                    path = layer.path,
                    name = layer.name,
                    opacity = layer.opacity,
                    scaleW = layer.scaleW,
                    scaleH = layer.scaleH,
                    visible = layer.visible,
                    lockAspect = layer.lockAspect,
                    rotation = layer.rotation,
                    offsetX = layer.offsetX,
                    offsetY = layer.offsetY,
                }
                -- 图层独立动态效果（深拷贝）
                if layer.effects and #layer.effects > 0 then
                    layerCopy.effects = {}
                    for _, eff in ipairs(layer.effects) do
                        local paramsCopy = {}
                        if eff.params then
                            for k, v in pairs(eff.params) do paramsCopy[k] = v end
                        end
                        table.insert(layerCopy.effects, { id = eff.id, params = paramsCopy })
                    end
                end
                table.insert(copy.texLayers, layerCopy)
            end
            copy.selectedTexLayer = obj.selectedTexLayer
        end
        -- 动态效果（深拷贝）
        if obj.effects and #obj.effects > 0 then
            copy.effects = {}
            for _, eff in ipairs(obj.effects) do
                local paramsCopy = {}
                if eff.params then
                    for k, v in pairs(eff.params) do paramsCopy[k] = v end
                end
                table.insert(copy.effects, { id = eff.id, params = paramsCopy })
            end
        end
        -- mappings
        if obj.mappings then
            copy.mappings = {}
            for mi, v in ipairs(obj.mappings) do
                copy.mappings[mi] = v
            end
        end
        -- 触发器专有
        if obj.type == "trigger" then
            copy.triggerMethod = obj.triggerMethod
            copy.triggerMethodDesc = obj.triggerMethodDesc
            if obj.triggerStrategy then
                local SN = require("StrategyNode")
                copy.triggerStrategy = SN.Deserialize(SN.Serialize(obj.triggerStrategy))
            end
        end
        -- 执行器专有
        if obj.type == "executor" then
            copy.executorEffect = obj.executorEffect
            copy.executorEffectDesc = obj.executorEffectDesc
            copy.hasCollision = obj.hasCollision
            if obj.executorStrategy then
                local SN = require("StrategyNode")
                copy.executorStrategy = SN.Deserialize(SN.Serialize(obj.executorStrategy))
            end
        end
        snapshot[i] = copy
    end
    -- 深拷贝背景图层列表
    local bgSnapshot = {}
    if levelEditor.bgLayers then
        for _, bg in ipairs(levelEditor.bgLayers) do
            local bgCopy = {
                path = bg.path, name = bg.name, opacity = bg.opacity,
                x = bg.x, y = bg.y, w = bg.w, h = bg.h,
                depth = bg.depth, visible = bg.visible, lockAspect = bg.lockAspect,
                locked = bg.locked,
            }
            -- 背景图层动态效果
            if bg.effects and #bg.effects > 0 then
                bgCopy.effects = {}
                for _, eff in ipairs(bg.effects) do
                    local p = {}
                    if eff.params then for k, v in pairs(eff.params) do p[k] = v end end
                    table.insert(bgCopy.effects, { id = eff.id, params = p })
                end
            end
            table.insert(bgSnapshot, bgCopy)
        end
    end

    table.insert(levelEditor.undoStack, {
        key = key, objects = snapshot, selectedObj = levelEditor.selectedObj,
        bgLayers = bgSnapshot, selectedBgLayer = levelEditor.selectedBgLayer,
        playerStartX = levelEditor.playerStartX,
        playerStartY = levelEditor.playerStartY,
    })
    -- 限制栈大小
    if #levelEditor.undoStack > levelEditor.maxUndo then
        table.remove(levelEditor.undoStack, 1)
    end
    -- ★ 通知 EventBus：新 undo generation 开始
    local EventBus = require("editor.EventBus")
    EventBus.NotifyUndoPush()
end

return M
