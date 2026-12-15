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

    -- 非 select/delete 模式：点击画布空白处也进入潜在平移状态
    if mousePressed and not mouseOverAISync and not levelEditor.canvasPanPotential and not levelEditor.canvasPanning
       and not levelEditor.objHitThisFrame and not levelEditor.texDragging and not levelEditor.bgDragging
       and not levelEditor.camBoundsDragging then
        local tool = levelEditor.currentTool
        if tool ~= "select" and tool ~= "delete" then
            if localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
                -- 检测是否点中了已有物件（使用内容空间坐标）
                local hitObj = false
                for i = #objects, 1, -1 do
                    local obj = objects[i]
                    local px, py, pw, ph = worldToCanvas(obj.x, obj.y, obj.w, obj.h)
                    pw = math.max(pw, 8)
                    ph = math.max(ph, 8)
                    if contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
                        hitObj = true
                        break
                    end
                end
                if not hitObj then
                    levelEditor.canvasPanPotential = true
                    levelEditor.canvasPanStartX = mx
                    levelEditor.canvasPanStartY = my
                    levelEditor.canvasPanStartPanX = levelEditor.canvasPanX
                    levelEditor.canvasPanStartPanY = levelEditor.canvasPanY
                end
            end
        end
    end
end

return M
