local EditorChange = require("editor.EditorChange")

local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mousePressed = context.mousePressed
    local mouseOverAISync = context.mouseOverAISync
    local localX = context.localX
    local localY = context.localY
    local canvasW = context.canvasW
    local canvasH = context.canvasH
    local contentX = context.contentX
    local contentY = context.contentY
    local objects = context.objects
    local worldToCanvas = context.worldToCanvas
    local pushUndoState = context.pushUndoState
    local rebuild = context.rebuild

    -- 映射模式：点击画布上的执行器建立映射关系
    if mousePressed and not mouseOverAISync and levelEditor.mappingMode and levelEditor.mappingTriggerIdx then
        if localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
            -- 检测点击到了哪个物件（使用内容空间坐标）
            for i = #objects, 1, -1 do
                local obj = objects[i]
                local px, py, pw, ph = worldToCanvas(obj.x, obj.y, obj.w, obj.h)
                pw = math.max(pw, 8)
                ph = math.max(ph, 8)
                if contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
                    -- 只有执行器才能被映射
                    if obj.type == "executor" then
                        local trigger = objects[levelEditor.mappingTriggerIdx]
                        if trigger and trigger.mappings then
                            -- 检查是否已存在此映射
                            local exists = false
                            for _, exIdx in ipairs(trigger.mappings) do
                                if exIdx == i then exists = true; break end
                            end
                            if not exists then
                                local newMappings = {}
                                for _, exIdx in ipairs(trigger.mappings) do
                                    newMappings[#newMappings + 1] = exIdx
                                end
                                newMappings[#newMappings + 1] = i
                                EditorChange.emit({ type = "obj_prop_change", objId = trigger.objId, field = "mappings", value = newMappings })
                                rebuild()
                            end
                        end
                    end
                    break
                end
            end
            return
        end
    end
end

return M
