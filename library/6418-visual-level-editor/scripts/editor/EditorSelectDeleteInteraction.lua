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
    local mx = context.mx
    local my = context.my
    local objects = context.objects
    local worldToCanvas = context.worldToCanvas
    local pushUndoState = context.pushUndoState
    local rebuild = context.rebuild

    -- 鼠标按下：检测是否点中了物件（select/delete 工具模式）
    if mousePressed and not mouseOverAISync and (levelEditor.currentTool == "select" or levelEditor.currentTool == "delete")
       and not levelEditor.camBoundsDragging then
        -- 检查点击是否在画布范围内
        if localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
            -- 从后往前遍历（上层物件优先），使用内容空间坐标
            local hitIdx = nil
            for i = #objects, 1, -1 do
                local obj = objects[i]
                local px, py, pw, ph = worldToCanvas(obj.x, obj.y, obj.w, obj.h)
                pw = math.max(pw, 8)
                ph = math.max(ph, 8)
                if contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
                    hitIdx = i
                    break
                end
            end
            if hitIdx then
                -- 删除工具：直接删除（先保存撤销状态）
                if levelEditor.currentTool == "delete" then
                    local delObj = objects[hitIdx]
                    if delObj and delObj.objId then
                        EditorChange.emit({ type = "obj_delete", objId = delObj.objId, name = delObj.name or "" })
                    end
                    rebuild()
                    return true
                end
                -- 选择工具：开始拖拽
                local obj = objects[hitIdx]
                if not obj.objId then
                    local chKey = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx
                    local ObjIdUtil = require("editor.ObjIdUtil")
                    local idState = { nextObjId = levelEditor.nextObjId and levelEditor.nextObjId[chKey] }
                    ObjIdUtil.MigrateIfNeeded(objects, idState)
                    if not levelEditor.nextObjId then levelEditor.nextObjId = {} end
                    levelEditor.nextObjId[chKey] = idState.nextObjId or (#objects + 1)
                end
                local px, py = worldToCanvas(obj.x, obj.y, obj.w, obj.h)
                levelEditor.dragging = true
                levelEditor.dragObjIdx = hitIdx
                levelEditor.dragOffsetX = contentX - px
                levelEditor.dragOffsetY = contentY - py
                levelEditor.dragStarted = false
                levelEditor.mouseDownX = mx
                levelEditor.mouseDownY = my
                levelEditor.selectedObj = hitIdx
                levelEditor.camBoundsSelected = false
            else
                -- 点击空白处 → 进入潜在画布平移状态（等超过阈值再确认是拖拽还是点击）
                levelEditor.canvasPanPotential = true
                levelEditor.canvasPanStartX = mx
                levelEditor.canvasPanStartY = my
                levelEditor.canvasPanStartPanX = levelEditor.canvasPanX
                levelEditor.canvasPanStartPanY = levelEditor.canvasPanY
            end
        end
    end

    return false
end

return M
