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
    local worldToCanvas = context.worldToCanvas
    local pushUndoState = context.pushUndoState
    local rebuild = context.rebuild

    -- 背景图层：锚点拖拽检测（四角缩放 + 拖拽移动）— 独立于工具类型
    if mousePressed and not mouseOverAISync and not levelEditor.texDragging and not levelEditor.bgDragging
       and not levelEditor.camBoundsDragging and not levelEditor.dragging and not levelEditor.objHitThisFrame
       and localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
        local bgLayers = levelEditor.bgLayers or {}
        local edWH = levelEditor.worldH or 17.5
        local hitBg = false
        local function beginBgDrag(layer, dragType)
            levelEditor.bgDragging = true
            levelEditor.bgDragType = dragType
            levelEditor.bgDragStartMX = mx
            levelEditor.bgDragStartMY = my
            levelEditor.bgDragStartX = layer.x or 0
            levelEditor.bgDragStartY = layer.y or 0
            levelEditor.bgDragStartW = layer.w or 10
            levelEditor.bgDragStartH = layer.h or 6
            levelEditor.bgDragStartIndex = levelEditor.selectedBgLayer
            if pushUndoState then
                pushUndoState()
            end
        end
        -- 先检测选中图层的锚点
        local selBgIdx = levelEditor.selectedBgLayer
        if selBgIdx and bgLayers[selBgIdx] and not bgLayers[selBgIdx].locked then
            local layer = bgLayers[selBgIdx]
            -- layer.y 是 Y-up 世界坐标（底边），需转为 top-down 画布坐标
            local canvasTopY = edWH - (layer.y or 0) - (layer.h or 6)
            local px, py, pw, ph = worldToCanvas(layer.x or 0, canvasTopY, layer.w or 10, layer.h or 6)
            local anchorSize = 10
            local corners = {
                {px, py, "tl"},                 -- 左上
                {px + pw, py, "tr"},            -- 右上
                {px, py + ph, "bl"},            -- 左下
                {px + pw, py + ph, "br"},       -- 右下
            }
            for _, c in ipairs(corners) do
                if math.abs(contentX - c[1]) < anchorSize and math.abs(contentY - c[2]) < anchorSize then
                    beginBgDrag(layer, c[3])
                    hitBg = true
                    break
                end
            end
            -- 如果没有命中锚点，检测是否在图层区域内（拖拽移动）
            if not hitBg and contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
                beginBgDrag(layer, "move")
                hitBg = true
            end
        end
        -- 如果没有命中选中图层，检测其他图层（点击选中，使用内容空间坐标）
        if not hitBg then
            for li = #bgLayers, 1, -1 do
                local layer = bgLayers[li]
                if layer.visible ~= false then
                    local cTopY = edWH - (layer.y or 0) - (layer.h or 6)
                    local px, py, pw, ph = worldToCanvas(layer.x or 0, cTopY, layer.w or 10, layer.h or 6)
                    if contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
                        levelEditor.selectedBgLayer = li
                        rebuild()
                        hitBg = true
                        break
                    end
                end
            end
        end
    end
end

return M
