local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mouseDown = context.mouseDown
    local mx = context.mx
    local my = context.my
    local contentX = context.contentX
    local contentY = context.contentY
    local gridSize = context.gridSize
    local objects = context.objects
    local canvasToWorld = context.canvasToWorld
    local pushUndoState = context.pushUndoState

    -- 拖拽中：更新物件位置
    if levelEditor.dragging and mouseDown then
        local dx = math.abs(mx - levelEditor.mouseDownX)
        local dy = math.abs(my - levelEditor.mouseDownY)
        -- 超过 4px 阈值才开始拖拽（区分点击和拖拽）
        if not levelEditor.dragStarted and (dx > 4 or dy > 4) then
            levelEditor.dragStarted = true
            local dragObj = levelEditor.dragObjIdx and objects[levelEditor.dragObjIdx]
            if dragObj then
                levelEditor.dragOldX = dragObj.x
                levelEditor.dragOldY = dragObj.y
            end
            pushUndoState()  -- 拖拽开始前保存撤销状态
        end
        if levelEditor.dragStarted and levelEditor.dragObjIdx then
            local obj = objects[levelEditor.dragObjIdx]
            if obj then
                -- 计算新的画布坐标（使用内容空间坐标，减去偏移）
                local newPx = contentX - levelEditor.dragOffsetX
                local newPy = contentY - levelEditor.dragOffsetY
                -- snap to grid
                newPx = math.floor(newPx / gridSize + 0.5) * gridSize
                newPy = math.floor(newPy / gridSize + 0.5) * gridSize
                -- 转为世界坐标
                local wx, wy = canvasToWorld(newPx, newPy, 0, 0)
                obj.x = wx
                obj.y = wy
                -- 实时更新 UI 显示（通过 SetStyle 修改 top/left）
                if levelEditor.uiRoot then
                    local objPanel = levelEditor.uiRoot:FindById("obj_" .. levelEditor.dragObjIdx)
                    if objPanel then
                        objPanel:SetStyle({ top = newPy, left = newPx })
                    end
                end
            end
        end
    end
end

return M
