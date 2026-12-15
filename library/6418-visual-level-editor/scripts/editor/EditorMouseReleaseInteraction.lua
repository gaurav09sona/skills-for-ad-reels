local EditorChange = require("editor.EditorChange")

local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mouseReleased = context.mouseReleased
    local objects = context.objects
    local rebuild = context.rebuild

    -- 鼠标释放：结束拖拽或确认选中
    if mouseReleased then
        -- 结束画布平移拖拽
        if levelEditor.canvasPanning then
            levelEditor.canvasPanning = false
            levelEditor.canvasPanPotential = false
            levelEditor.justPanned = true  -- 标记本次是拖拽平移，抑制点击事件
            rebuild()  -- 重建UI确保所有元素位置与最终pan值一致
        elseif levelEditor.canvasPanPotential then
            -- 未超过阈值 = 纯点击（非拖拽）
            levelEditor.canvasPanPotential = false
            -- select/delete 模式：取消选中
            if levelEditor.currentTool == "select" or levelEditor.currentTool == "delete" then
                if levelEditor.selectedObj then
                    levelEditor.selectedObj = nil
                    rebuild()
                end
            end
            -- 放置模式的点击由 canvas_click_layer onClick 处理，不需要这里额外触发
        end
        if levelEditor.dragStarted then
            -- 物件拖拽结束：数据已在拖拽过程中直接修改，这里只追加 EventBus 日志
            local dragIdx = levelEditor.dragObjIdx
            if dragIdx and objects[dragIdx] then
                local obj = objects[dragIdx]
                if obj.x ~= levelEditor.dragOldX or obj.y ~= levelEditor.dragOldY then
                    EditorChange.record({
                        type = "obj_move",
                        objId = obj.objId,
                        oldX = levelEditor.dragOldX,
                        oldY = levelEditor.dragOldY,
                        x = obj.x,
                        y = obj.y,
                    })
                end
            end
            -- 重建UI刷新属性面板
            rebuild()
        elseif levelEditor.dragObjIdx then
            -- 没有移动 = 纯点击选中，重建UI显示选中状态
            rebuild()
        end
        levelEditor.dragging = false
        levelEditor.dragObjIdx = nil
        levelEditor.dragStarted = false
        levelEditor.dragOldX = nil
        levelEditor.dragOldY = nil
    end
end

return M
