local EditorChange = require("editor.EditorChange")

local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor
    local mouseDown = context.mouseDown
    local mx = context.mx
    local my = context.my
    local canvasW = context.canvasW
    local canvasH = context.canvasH
    local rebuild = context.rebuild

    -- 背景图层拖拽更新（每帧实时跟随鼠标）
    if levelEditor.bgDragging and mouseDown then
        local selBgIdx = levelEditor.selectedBgLayer
        local bgLayers = levelEditor.bgLayers or {}
        if selBgIdx and bgLayers[selBgIdx] then
            local layer = bgLayers[selBgIdx]
            -- 将鼠标位移转为世界坐标位移
            local worldW = levelEditor.worldW or 30
            local worldH = levelEditor.worldH or 17.5
            local dmx = (mx - levelEditor.bgDragStartMX) / canvasW * worldW
            -- layer.y 是 Y-up 世界坐标，鼠标 my 是 top-down，所以取反
            local dmy = -(my - levelEditor.bgDragStartMY) / canvasH * worldH
            local dragType = levelEditor.bgDragType

            if dragType == "move" then
                layer.x = levelEditor.bgDragStartX + dmx
                layer.y = levelEditor.bgDragStartY + dmy
            elseif dragType == "br" then
                -- 右下角：宽度增大，底边下移（y减小）高度增大
                local newW = math.max(1, levelEditor.bgDragStartW + dmx)
                local newH = math.max(1, levelEditor.bgDragStartH - dmy)
                if layer.lockAspect and levelEditor.bgDragStartW > 0.01 and levelEditor.bgDragStartH > 0.01 then
                    local aspect = levelEditor.bgDragStartW / levelEditor.bgDragStartH
                    newH = newW / aspect
                end
                layer.w = newW
                layer.h = newH
                layer.y = levelEditor.bgDragStartY - (newH - levelEditor.bgDragStartH)
            elseif dragType == "bl" then
                -- 左下角：x随动，宽度反向，底边下移高度增大
                local newW = math.max(1, levelEditor.bgDragStartW - dmx)
                local newH = math.max(1, levelEditor.bgDragStartH - dmy)
                if layer.lockAspect and levelEditor.bgDragStartW > 0.01 and levelEditor.bgDragStartH > 0.01 then
                    local aspect = levelEditor.bgDragStartW / levelEditor.bgDragStartH
                    newH = newW / aspect
                end
                layer.x = levelEditor.bgDragStartX + (levelEditor.bgDragStartW - newW)
                layer.w = newW
                layer.h = newH
                layer.y = levelEditor.bgDragStartY - (newH - levelEditor.bgDragStartH)
            elseif dragType == "tr" then
                -- 右上角：宽度增大，顶边上移（底边不变）高度增大
                local newW = math.max(1, levelEditor.bgDragStartW + dmx)
                local newH = math.max(1, levelEditor.bgDragStartH + dmy)
                if layer.lockAspect and levelEditor.bgDragStartW > 0.01 and levelEditor.bgDragStartH > 0.01 then
                    local aspect = levelEditor.bgDragStartW / levelEditor.bgDragStartH
                    newH = newW / aspect
                end
                layer.w = newW
                layer.h = newH
            elseif dragType == "tl" then
                -- 左上角：x随动，宽度反向，顶边上移高度增大
                local newW = math.max(1, levelEditor.bgDragStartW - dmx)
                local newH = math.max(1, levelEditor.bgDragStartH + dmy)
                if layer.lockAspect and levelEditor.bgDragStartW > 0.01 and levelEditor.bgDragStartH > 0.01 then
                    local aspect = levelEditor.bgDragStartW / levelEditor.bgDragStartH
                    newH = newW / aspect
                end
                layer.x = levelEditor.bgDragStartX + (levelEditor.bgDragStartW - newW)
                layer.w = newW
                layer.h = newH
            end
        end
    end

    -- 背景图层拖拽释放
    if levelEditor.bgDragging and not mouseDown then
        local idx = levelEditor.bgDragStartIndex or levelEditor.selectedBgLayer
        local bgLayers = levelEditor.bgLayers or {}
        local layer = idx and bgLayers[idx] or nil
        if layer then
            local events = {}
            local function addIfChanged(field, oldValue, newValue)
                if newValue ~= oldValue then
                    events[#events + 1] = {
                        type = "bg_prop_change",
                        index = idx,
                        field = field,
                        value = newValue,
                    }
                end
            end
            addIfChanged("x", levelEditor.bgDragStartX, layer.x)
            addIfChanged("y", levelEditor.bgDragStartY, layer.y)
            addIfChanged("w", levelEditor.bgDragStartW, layer.w)
            addIfChanged("h", levelEditor.bgDragStartH, layer.h)
            for _, event in ipairs(events) do
                EditorChange.record(event)
            end
        end
        levelEditor.bgDragging = false
        levelEditor.bgDragType = nil
        levelEditor.bgDragStartIndex = nil
        rebuild()
    end
end

return M
