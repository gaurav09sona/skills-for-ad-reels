local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local input = context.input
    local graphics = context.graphics

    -- 每帧更新鼠标世界坐标显示
    if levelEditor.uiRoot then
        local coordLabel = levelEditor.uiRoot:FindById("canvas_mouse_coord")
        if coordLabel then
            local dpr = graphics:GetDPR()
            local mx = input.mousePosition.x / dpr
            local my = input.mousePosition.y / dpr
            local margin = 8
            local toolbarH = 50
            local panX = levelEditor.canvasPanX or 0
            local panY = levelEditor.canvasPanY or 0
            local canvasMouseX = mx - margin - panX
            local canvasMouseY = my - (toolbarH + margin) - panY
            local zoom = levelEditor.canvasZoom or 1.0
            local gridSize = (levelEditor.gridSize or 40) * zoom
            local worldH = levelEditor.worldH or 17.5
            local wx = canvasMouseX / gridSize
            local wy = worldH - (canvasMouseY / gridSize)
            coordLabel:SetText(string.format("世界坐标: (%.2f, %.2f)", wx, wy))
        end
    end
end

return M
