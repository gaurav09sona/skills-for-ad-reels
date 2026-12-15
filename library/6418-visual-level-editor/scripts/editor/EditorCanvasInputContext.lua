local M = {}

function M.Build(levelEditor, input, graphics)
    ---@type integer
    local ch = levelEditor.chapterIdx
    ---@type integer
    local lv = levelEditor.levelIdx
    local key = ch .. "_" .. lv
    local objects = levelEditor.objects[key] or {}
    ---@type number
    local gridSize = levelEditor.gridSize * (levelEditor.canvasZoom or 1.0)
    ---@type number
    local canvasOffX = levelEditor.margin
    ---@type number
    local canvasOffY = levelEditor.toolbarH + levelEditor.margin
    ---@type number
    local canvasW = levelEditor.canvasW
    ---@type number
    local canvasH = levelEditor.canvasH

    local dpr = graphics:GetDPR()
    local mx = input.mousePosition.x / dpr
    local my = input.mousePosition.y / dpr
    local localX = mx - canvasOffX
    local localY = my - canvasOffY
    -- 内容空间坐标：减去画布平移偏移，用于 hit detection 和物件拖拽
    ---@type number
    local curPanX = levelEditor.canvasPanX or 0
    ---@type number
    local curPanY = levelEditor.canvasPanY or 0
    local contentX = localX - curPanX
    local contentY = localY - curPanY
    local mouseDown = input:GetMouseButtonDown(MOUSEB_LEFT)
    local mousePressed = input:GetMouseButtonPress(MOUSEB_LEFT)
    local mouseReleased = not mouseDown and (levelEditor.dragging or levelEditor.canvasPanning or levelEditor.canvasPanPotential)

    return {
        objects = objects,
        gridSize = gridSize,
        canvasW = canvasW,
        canvasH = canvasH,
        mx = mx,
        my = my,
        localX = localX,
        localY = localY,
        contentX = contentX,
        contentY = contentY,
        mouseDown = mouseDown,
        mousePressed = mousePressed,
        mouseReleased = mouseReleased,
    }
end

return M
