local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mouseDown = context.mouseDown
    local mx = context.mx
    local my = context.my

    -- 画布潜在平移 → 超过阈值确认为拖拽平移
    if levelEditor.canvasPanPotential and mouseDown and not levelEditor.canvasPanning then
        local dx = math.abs(mx - levelEditor.canvasPanStartX)
        local dy = math.abs(my - levelEditor.canvasPanStartY)
        if dx > 4 or dy > 4 then
            -- 超过阈值，确认为画布平移拖拽
            levelEditor.canvasPanPotential = false
            levelEditor.canvasPanning = true
        end
    end

    -- 画布平移拖拽中：实时更新偏移跟随鼠标（只需移动内容容器）
    if levelEditor.canvasPanning and mouseDown then
        local dx = mx - levelEditor.canvasPanStartX
        local dy = my - levelEditor.canvasPanStartY
        levelEditor.canvasPanX = levelEditor.canvasPanStartPanX + dx
        levelEditor.canvasPanY = levelEditor.canvasPanStartPanY + dy
        -- 实时移动 canvas_content 容器（网格+背景+物件一起动）
        if levelEditor.uiRoot then
            local contentPanel = levelEditor.uiRoot:FindById("canvas_content")
            if contentPanel then
                contentPanel:SetStyle({ left = levelEditor.canvasPanX, top = levelEditor.canvasPanY })
            end
        end
    end
end

return M
