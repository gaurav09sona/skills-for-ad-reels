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
    local rebuild = context.rebuild

    -- texture 工具下也检测物件点击（选中物件，使用内容空间坐标）
    if mousePressed and not mouseOverAISync and not levelEditor.texDragging and localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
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
            levelEditor.selectedObj = hitIdx
            levelEditor.textureBrowseTarget = hitIdx
            levelEditor.objHitThisFrame = true  -- 防止同帧触发背景拖拽
            levelEditor.camBoundsSelected = false
            rebuild()
        end
    end
end

return M
