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
    local objects = context.objects
    local worldToCanvas = context.worldToCanvas
    local pushUndoState = context.pushUndoState
    local rebuild = context.rebuild
    local textureToolObjectClickInteractionHandle = context.textureToolObjectClickInteractionHandle

    -- 贴图工具：四角锚点拖拽缩放（支持多图层）
    if levelEditor.currentTool == "texture" then
        -- 检测贴图四角锚点点击
        if mousePressed and not mouseOverAISync and localX >= 0 and localX < canvasW and localY >= 0 and localY < canvasH then
            local selIdx = levelEditor.selectedObj
            if selIdx and objects[selIdx] then
                local obj = objects[selIdx]
                local px, py, pw, ph = worldToCanvas(obj.x, obj.y, obj.w, obj.h)
                local handleSize = 10
                -- 优先检测多图层系统的选中层
                local tLayer = nil
                if obj.texLayers and #obj.texLayers > 0 and obj.selectedTexLayer then
                    tLayer = obj.texLayers[obj.selectedTexLayer]
                end
                if tLayer and tLayer.path and tLayer.path ~= "" then
                    local tScW = tLayer.scaleW or 1.0
                    local tScH = tLayer.scaleH or 1.0
                    local tW = pw * tScW
                    local tH = ph * tScH
                    local offL = (pw - tW) / 2
                    local offT = (ph - tH) / 2
                    -- 四角锚点坐标（左上、右上、左下、右下）
                    local corners = {
                        { x = px + offL,      y = py + offT,      type = "tl" },
                        { x = px + offL + tW, y = py + offT,      type = "tr" },
                        { x = px + offL,      y = py + offT + tH, type = "bl" },
                        { x = px + offL + tW, y = py + offT + tH, type = "br" },
                    }
                    for _, c in ipairs(corners) do
                        if math.abs(contentX - c.x) < handleSize and math.abs(contentY - c.y) < handleSize then
                            levelEditor.texDragging = true
                            levelEditor.texDragType = c.type
                            levelEditor.texDragStartX = mx
                            levelEditor.texDragStartY = my
                            levelEditor.texDragStartW = tScW
                            levelEditor.texDragStartH = tScH
                            levelEditor.texDragObjPW = pw
                            levelEditor.texDragObjPH = ph
                            levelEditor.texDragObjId = obj.objId
                            levelEditor.texDragLayerIndex = obj.selectedTexLayer
                            levelEditor.texDragStartOffX = tLayer.offsetX or 0
                            levelEditor.texDragStartOffY = tLayer.offsetY or 0
                            pushUndoState()
                            break
                        end
                    end
                    -- 未命中四角锚点 → 检测贴图内部区域拖拽移动（修改 offsetX/offsetY）
                    if not levelEditor.texDragging then
                        local offX = (tLayer.offsetX or 0) * pw
                        local offY = (tLayer.offsetY or 0) * ph
                        local layerCX = px + pw / 2 + offX - tW / 2
                        local layerCY = py + ph / 2 - offY - tH / 2
                        if contentX >= layerCX and contentX <= layerCX + tW
                           and contentY >= layerCY and contentY <= layerCY + tH then
                            levelEditor.texDragging = true
                            levelEditor.texDragType = "move"
                            levelEditor.texDragStartX = mx
                            levelEditor.texDragStartY = my
                            levelEditor.texDragStartOffX = tLayer.offsetX or 0
                            levelEditor.texDragStartOffY = tLayer.offsetY or 0
                            levelEditor.texDragObjPW = pw
                            levelEditor.texDragObjPH = ph
                            levelEditor.texDragObjId = obj.objId
                            levelEditor.texDragLayerIndex = obj.selectedTexLayer
                            levelEditor.texDragStartW = tScW
                            levelEditor.texDragStartH = tScH
                            pushUndoState()
                        end
                    end
                elseif obj.texture and obj.texture ~= "" then
                    -- 兼容旧单贴图模式（右下角缩放）
                    local tScW = obj.texScaleW or 1.0
                    local tScH = obj.texScaleH or 1.0
                    local anchorX = px + pw * tScW
                    local anchorY = py + ph * tScH
                    if math.abs(contentX - anchorX) < handleSize and math.abs(contentY - anchorY) < handleSize then
                        levelEditor.texDragging = true
                        levelEditor.texDragType = "scale"
                        levelEditor.texDragStartX = mx
                        levelEditor.texDragStartY = my
                        levelEditor.texDragStartW = tScW
                        levelEditor.texDragStartH = tScH
                        levelEditor.texDragObjPW = pw
                        levelEditor.texDragObjPH = ph
                        levelEditor.texDragObjId = obj.objId
                        levelEditor.texDragLayerIndex = nil
                        levelEditor.texDragStartOffX = obj.texOffsetX or 0
                        levelEditor.texDragStartOffY = obj.texOffsetY or 0
                        pushUndoState()
                    end
                end
            end
        end

        -- 拖拽更新（实时变化）
        if levelEditor.texDragging and mouseDown then
            local selIdx = levelEditor.selectedObj
            if selIdx and objects[selIdx] then
                local obj = objects[selIdx]
                local dx = mx - levelEditor.texDragStartX
                local dy = my - levelEditor.texDragStartY
                local pw = levelEditor.texDragObjPW or 40
                local ph = levelEditor.texDragObjPH or 40
                local dragType = levelEditor.texDragType
                -- 多图层拖拽
                local tLayer = nil
                if obj.texLayers and #obj.texLayers > 0 and obj.selectedTexLayer then
                    tLayer = obj.texLayers[obj.selectedTexLayer]
                end
                if tLayer and dragType == "move" then
                    -- 中心拖拽：更新 offsetX/offsetY（物件尺寸百分比，X右正 Y上正）
                    tLayer.offsetX = levelEditor.texDragStartOffX + dx / math.max(pw, 10)
                    tLayer.offsetY = levelEditor.texDragStartOffY - dy / math.max(ph, 10)
                elseif tLayer and dragType ~= "scale" then
                    -- 四角拖拽：根据角的方向计算缩放变化
                    local dw, dh = 0, 0
                    if dragType == "br" then
                        dw = dx / math.max(pw, 10)
                        dh = dy / math.max(ph, 10)
                    elseif dragType == "bl" then
                        dw = -dx / math.max(pw, 10)
                        dh = dy / math.max(ph, 10)
                    elseif dragType == "tr" then
                        dw = dx / math.max(pw, 10)
                        dh = -dy / math.max(ph, 10)
                    elseif dragType == "tl" then
                        dw = -dx / math.max(pw, 10)
                        dh = -dy / math.max(ph, 10)
                    end
                    tLayer.scaleW = math.max(0.1, levelEditor.texDragStartW + dw)
                    tLayer.scaleH = math.max(0.1, levelEditor.texDragStartH + dh)
                elseif dragType == "scale" then
                    -- 旧单贴图模式
                    local scaleFactorW = dx / math.max(pw, 10)
                    local scaleFactorH = dy / math.max(ph, 10)
                    obj.texScaleW = math.max(0.1, levelEditor.texDragStartW + scaleFactorW)
                    obj.texScaleH = math.max(0.1, levelEditor.texDragStartH + scaleFactorH)
                end
            end
        end

        -- 释放
        if levelEditor.texDragging and not mouseDown then
            local objId = levelEditor.texDragObjId
            local layerIndex = levelEditor.texDragLayerIndex
            local obj = nil
            if objId then
                for _, candidate in ipairs(objects) do
                    if candidate.objId == objId then
                        obj = candidate
                        break
                    end
                end
            end
            if obj and layerIndex and obj.texLayers and obj.texLayers[layerIndex] then
                local layer = obj.texLayers[layerIndex]
                local events = {}
                local function addIfChanged(field, oldValue, newValue)
                    if newValue ~= oldValue then
                        events[#events + 1] = {
                            type = "tex_layer_change",
                            objId = objId,
                            layerIndex = layerIndex,
                            field = field,
                            value = newValue,
                        }
                    end
                end
                addIfChanged("offsetX", levelEditor.texDragStartOffX, layer.offsetX or 0)
                addIfChanged("offsetY", levelEditor.texDragStartOffY, layer.offsetY or 0)
                addIfChanged("scaleW", levelEditor.texDragStartW, layer.scaleW)
                addIfChanged("scaleH", levelEditor.texDragStartH, layer.scaleH)
                for _, event in ipairs(events) do
                    EditorChange.record(event)
                end
            elseif obj then
                local events = {}
                local function addIfChanged(field, oldValue, newValue)
                    if newValue ~= oldValue then
                        events[#events + 1] = {
                            type = "obj_prop_change",
                            objId = objId,
                            field = field,
                            value = newValue,
                        }
                    end
                end
                addIfChanged("texScaleW", levelEditor.texDragStartW, obj.texScaleW)
                addIfChanged("texScaleH", levelEditor.texDragStartH, obj.texScaleH)
                addIfChanged("texOffsetX", levelEditor.texDragStartOffX, obj.texOffsetX)
                addIfChanged("texOffsetY", levelEditor.texDragStartOffY, obj.texOffsetY)
                for _, event in ipairs(events) do
                    EditorChange.record(event)
                end
            end
            levelEditor.texDragging = false
            levelEditor.texDragType = nil
            levelEditor.texDragObjPW = nil
            levelEditor.texDragObjPH = nil
            levelEditor.texDragObjId = nil
            levelEditor.texDragLayerIndex = nil
            rebuild()
        end

        textureToolObjectClickInteractionHandle({
            levelEditor = levelEditor,
            mousePressed = mousePressed,
            mouseOverAISync = mouseOverAISync,
            localX = localX,
            localY = localY,
            canvasW = canvasW,
            canvasH = canvasH,
            contentX = contentX,
            contentY = contentY,
            objects = objects,
            worldToCanvas = worldToCanvas,
            rebuild = rebuild,
        })
    end
end

return M
