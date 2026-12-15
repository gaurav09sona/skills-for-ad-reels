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

    -- select/delete 工具预检：如果会命中物件则标记，防止同帧触发背景拖拽
    if mousePressed and not mouseOverAISync and not levelEditor.objHitThisFrame
       and (levelEditor.currentTool == "select" or levelEditor.currentTool == "delete")
       and localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
        for i = #objects, 1, -1 do
            local obj = objects[i]
            local px, py, pw, ph = worldToCanvas(obj.x, obj.y, obj.w, obj.h)
            pw = math.max(pw, 8)
            ph = math.max(ph, 8)
            if contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
                levelEditor.objHitThisFrame = true
                break
            end
        end
    end
end

return M
