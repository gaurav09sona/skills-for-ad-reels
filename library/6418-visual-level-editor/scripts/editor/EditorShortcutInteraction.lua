local EditorChange = require("editor.EditorChange")

local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local input = context.input
    local UI = context.UI
    local undo = context.undo
    local pushUndoState = context.pushUndoState
    local rebuild = context.rebuild

    -- Ctrl+Z 撤销
    if input:GetKeyDown(KEY_CTRL) and input:GetKeyPress(KEY_Z) then
        undo()
        return true
    end

    -- Delete / Backspace 删除选中物件（TextField 正在编辑时不触发，优先退格）
    local focusedW = UI.GetFocus()
    local isTextEditing = focusedW and focusedW.OnTextInput and focusedW.state and focusedW.state.focused
    if (input:GetKeyPress(KEY_DELETE) or input:GetKeyPress(KEY_BACKSPACE)) and not isTextEditing then
        local key2 = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
        local objs = levelEditor.objects[key2] or {}
        if levelEditor.selectedObj and objs[levelEditor.selectedObj] then
            local delIdx = levelEditor.selectedObj
            local delObj = objs[delIdx]
            if delObj and delObj.objId then
                EditorChange.emit({ type = "obj_delete", objId = delObj.objId, name = delObj.name or "" })
            end
            rebuild()
            return true
        end
    end

    -- Ctrl+C 复制选中物件（深拷贝所有属性）
    if input:GetKeyDown(KEY_CTRL) and input:GetKeyPress(KEY_C) then
        local key2 = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
        local objs = levelEditor.objects[key2] or {}
        if levelEditor.selectedObj and objs[levelEditor.selectedObj] then
            local src = objs[levelEditor.selectedObj]
            local copy = { type = src.type, x = src.x + 1, y = src.y, w = src.w, h = src.h, name = (src.name or "") .. "_copy" }
            -- 颜色
            if src.color then
                copy.color = { src.color[1], src.color[2], src.color[3], src.color[4] }
            end
            -- 旧式单贴图（兼容）
            if src.texture then
                copy.texture = src.texture
                copy.textureName = src.textureName
                copy.texScaleW = src.texScaleW
                copy.texScaleH = src.texScaleH
            end
            -- 多贴图图层（深拷贝，含全部字段）
            if src.texLayers and #src.texLayers > 0 then
                copy.texLayers = {}
                for _, layer in ipairs(src.texLayers) do
                    local lCopy = {}
                    for k, v in pairs(layer) do
                        if type(v) == "table" then
                            local t = {}
                            for kk, vv in pairs(v) do t[kk] = vv end
                            lCopy[k] = t
                        else
                            lCopy[k] = v
                        end
                    end
                    table.insert(copy.texLayers, lCopy)
                end
                copy.selectedTexLayer = src.selectedTexLayer
            end
            -- 动态效果（深拷贝）
            if src.effects and #src.effects > 0 then
                copy.effects = {}
                for _, eff in ipairs(src.effects) do
                    -- 深拷贝 params 表
                    local paramsCopy = {}
                    if eff.params then
                        for k, v in pairs(eff.params) do paramsCopy[k] = v end
                    end
                    table.insert(copy.effects, { id = eff.id, params = paramsCopy })
                end
            end
            -- 触发器专有
            if src.type == "trigger" then
                copy.triggerMethod = src.triggerMethod
                copy.triggerMethodDesc = src.triggerMethodDesc
                if src.mappings then copy.mappings = {} end
                -- 深拷贝策略节点树
                if src.triggerStrategy and src.triggerStrategy.rootId then
                    local SN = require("StrategyNode")
                    copy.triggerStrategy = SN.Deserialize(SN.Serialize(src.triggerStrategy))
                end
            end
            -- 执行器专有
            if src.type == "executor" then
                copy.executorEffect = src.executorEffect
                copy.executorEffectDesc = src.executorEffectDesc
                copy.hasCollision = src.hasCollision
                -- 深拷贝策略节点树
                if src.executorStrategy and src.executorStrategy.rootId then
                    local SN = require("StrategyNode")
                    copy.executorStrategy = SN.Deserialize(SN.Serialize(src.executorStrategy))
                end
            end
            -- 分配稳定 objId
            local ObjIdUtil = require("editor.ObjIdUtil")
            if not levelEditor.nextObjId then levelEditor.nextObjId = {} end
            local idState = { nextObjId = levelEditor.nextObjId[key2] }
            ObjIdUtil.MigrateIfNeeded(objs, idState)
            ObjIdUtil.AssignId(copy, idState)
            levelEditor.nextObjId[key2] = idState.nextObjId or (#objs + 2)

            local function copyValueForLog(v)
                if type(v) ~= "table" then return v end
                local t = {}
                for k2, v2 in pairs(v) do t[k2] = copyValueForLog(v2) end
                return t
            end
            EditorChange.emit({
                type = "obj_add",
                objId = copy.objId,
                objType = copy.type,
                name = copy.name,
                x = copy.x, y = copy.y, w = copy.w, h = copy.h,
                data = copyValueForLog(copy),
            })
            rebuild()
            return true
        end
    end

    return false
end

return M
