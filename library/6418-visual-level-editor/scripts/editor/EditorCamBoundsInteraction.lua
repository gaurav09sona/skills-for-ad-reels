local EditorChange = require("editor.EditorChange")

local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mousePressed = context.mousePressed
    local mouseDown = context.mouseDown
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
    local rebuild = context.rebuild

    -- ====== 镜头范围框：锚点拖拽检测 ======
    if mousePressed and not mouseOverAISync and levelEditor.cameraBoundsEnabled and levelEditor.cameraBounds
       and levelEditor.camBoundsSelected
       and not levelEditor.texDragging and not levelEditor.bgDragging
       and not levelEditor.camBoundsDragging and not levelEditor.dragging
       and localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
        local cb = levelEditor.cameraBounds
        local edWH = levelEditor.worldH or 17.5
        local cbTopY = edWH - cb.y - cb.h
        local px, py, pw, ph = worldToCanvas(cb.x, cbTopY, cb.w, cb.h)
        local anchorSize = 10
        local cbCorners = {
            {px, py, "tl"}, {px + pw, py, "tr"},
            {px, py + ph, "bl"}, {px + pw, py + ph, "br"},
        }
        local hitCB = false
        for _, c in ipairs(cbCorners) do
            if math.abs(contentX - c[1]) < anchorSize and math.abs(contentY - c[2]) < anchorSize then
                levelEditor.camBoundsDragging = true
                levelEditor.camBoundsDragType = c[3]
                levelEditor.camBoundsDragStartMX = mx
                levelEditor.camBoundsDragStartMY = my
                levelEditor.camBoundsDragStartX = cb.x
                levelEditor.camBoundsDragStartY = cb.y
                levelEditor.camBoundsDragStartW = cb.w
                levelEditor.camBoundsDragStartH = cb.h
                hitCB = true
                break
            end
        end
        -- 区域内拖拽移动
        if not hitCB and contentX >= px and contentX <= px + pw and contentY >= py and contentY <= py + ph then
            levelEditor.camBoundsDragging = true
            levelEditor.camBoundsDragType = "move"
            levelEditor.camBoundsDragStartMX = mx
            levelEditor.camBoundsDragStartMY = my
            levelEditor.camBoundsDragStartX = cb.x
            levelEditor.camBoundsDragStartY = cb.y
            levelEditor.camBoundsDragStartW = cb.w
            levelEditor.camBoundsDragStartH = cb.h
        end
    end

    -- 镜头范围框拖拽更新
    if levelEditor.camBoundsDragging and mouseDown then
        local cb = levelEditor.cameraBounds
        if cb then
            local worldW = levelEditor.worldW or 30
            local worldH = levelEditor.worldH or 17.5
            local dmx = (mx - levelEditor.camBoundsDragStartMX) / canvasW * worldW
            local dmy = -(my - levelEditor.camBoundsDragStartMY) / canvasH * worldH
            local dragType = levelEditor.camBoundsDragType

            if dragType == "move" then
                cb.x = levelEditor.camBoundsDragStartX + dmx
                cb.y = levelEditor.camBoundsDragStartY + dmy
            elseif dragType == "br" then
                cb.w = math.max(2, levelEditor.camBoundsDragStartW + dmx)
                local newH = math.max(2, levelEditor.camBoundsDragStartH - dmy)
                cb.y = levelEditor.camBoundsDragStartY - (newH - levelEditor.camBoundsDragStartH)
                cb.h = newH
            elseif dragType == "bl" then
                local newW = math.max(2, levelEditor.camBoundsDragStartW - dmx)
                cb.x = levelEditor.camBoundsDragStartX + (levelEditor.camBoundsDragStartW - newW)
                cb.w = newW
                local newH = math.max(2, levelEditor.camBoundsDragStartH - dmy)
                cb.y = levelEditor.camBoundsDragStartY - (newH - levelEditor.camBoundsDragStartH)
                cb.h = newH
            elseif dragType == "tr" then
                cb.w = math.max(2, levelEditor.camBoundsDragStartW + dmx)
                cb.h = math.max(2, levelEditor.camBoundsDragStartH + dmy)
            elseif dragType == "tl" then
                local newW = math.max(2, levelEditor.camBoundsDragStartW - dmx)
                cb.x = levelEditor.camBoundsDragStartX + (levelEditor.camBoundsDragStartW - newW)
                cb.w = newW
                cb.h = math.max(2, levelEditor.camBoundsDragStartH + dmy)
            end
            -- 实时更新镜头范围框 UI 位置
            if levelEditor.uiRoot then
                local edWH2 = levelEditor.worldH or 17.5
                local cbTopY2 = edWH2 - cb.y - cb.h
                local cpx, cpy, cpw, cph = worldToCanvas(cb.x, cbTopY2, cb.w, cb.h)
                local framePanel = levelEditor.uiRoot:FindById("cam_bounds_frame")
                if framePanel then
                    framePanel:SetStyle({ left = cpx, top = cpy, width = math.max(cpw, 4), height = math.max(cph, 4) })
                end
            end
        end
    elseif levelEditor.camBoundsDragging and not mouseDown then
        levelEditor.camBoundsDragging = false
        levelEditor.camBoundsDragType = nil
        -- 记录镜头范围框拖拽结果
        local cb = levelEditor.cameraBounds
        if cb then
            EditorChange.emit({ type = "meta_change", field = "cameraBounds", value = { x = cb.x, y = cb.y, w = cb.w, h = cb.h } })
        end
        rebuild()
    end
end

return M
