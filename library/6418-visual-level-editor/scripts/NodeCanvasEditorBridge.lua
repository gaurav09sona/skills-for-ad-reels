-- NodeCanvasEditorBridge.lua - EventBus logging & DialogEditor isolation
local SN = require("StrategyNode")
local EditorChange = require("editor.EditorChange")

local M = {}

local state
local coreApi

function M.Bind(api, ctx)
    coreApi = api
    state = ctx.state
end

local function copyValue(v)
    if type(v) ~= "table" then return v end
    local t = {}
    for k, child in pairs(v) do
        t[k] = copyValue(child)
    end
    return t
end

function M.logNodeChange(nodeId, field, value)
    if not state.ownerObjId or not nodeId or not field then return end
    EditorChange.emit({
        type = "strategy_node_change",
        objId = state.ownerObjId,
        nodeId = nodeId,
        field = field,
        value = copyValue(value),
    })
end

function M.logNodeAdd(node)
    if not state.ownerObjId or not node then return end
    EditorChange.emit({
        type = "strategy_node_add",
        objId = state.ownerObjId,
        nodeId = node.id,
        nodeType = node.type,
        data = copyValue(node),
    })
end

function M.logNodeRemove(nodeId)
    if not state.ownerObjId or not nodeId then return end
    EditorChange.emit({
        type = "strategy_node_remove",
        objId = state.ownerObjId,
        nodeId = nodeId,
    })
end

--- Inspector field change: assign + log + refresh inspector
function M.applyFieldChange(nodeRef, key, value)
    local oldVal = nodeRef[key]
    if oldVal == value then return end
    if type(oldVal) == "table" and type(value) == "table" then
        local same = true
        for k, v in pairs(oldVal) do if value[k] ~= v then same = false; break end end
        if same then for k, _ in pairs(value) do if oldVal[k] == nil then same = false; break end end end
        if same then return end
    end
    -- 直接赋值（确保即使 Patch 链路失败值也能生效）
    nodeRef[key] = value
    M.logNodeChange(nodeRef.id, key, copyValue(value))
    state.inspectorNodeId = nil
    coreApi._buildInspector(nodeRef.id)
end

function M.handleDialogEditorInput()
    local DialogEditor = require("dialog.DialogEditor")
    if not DialogEditor.active then return false end
    if input:GetKeyPress(KEY_ESCAPE) then
        DialogEditor.Close(true)
        state.justClosed = true
        return true
    end
    DialogEditor.HandleInput()
    return true
end

function M.closeDialogEditorIfOpen()
    local DialogEditor = require("dialog.DialogEditor")
    if DialogEditor.active then
        DialogEditor.Close(true)
    end
end

function M.drawDialogEditorPreview(vg, physW, physH)
    local DialogEditor = require("dialog.DialogEditor")
    if DialogEditor.active then
        DialogEditor.DrawPreview(vg, physW, physH)
    end
end

function M.openDialogEditor(tree, nodeId, onClose, ownerObjId)
    local DialogEditor = require("dialog.DialogEditor")
    DialogEditor.Open(tree, nodeId, onClose, ownerObjId)
end

--- Inspector field widgets (editor.* reads isolated here)
function M.createFieldEditor(node, field)
    local UI = require("urhox-libs/UI")
    local nodeRef = node

    local function applyField(key, value)
        M.applyFieldChange(nodeRef, key, value)
    end

    if field.type == "float" or field.type == "int" then
        local currentVal = node[field.key]
        if currentVal == nil then currentVal = field.default or 0 end
        if field.type == "int" then currentVal = math.floor(currentVal + 0.5) end

        return UI.Panel {
            flexDirection = "row", alignItems = "center", width = "100%", gap = 4,
            children = {
                UI.Button {
                    text = "−", fontSize = 14, width = 28, height = 28,
                    backgroundColor = {60, 60, 80, 220}, borderRadius = 4,
                    fontColor = {150, 200, 255, 255}, justifyContent = "center", alignItems = "center",
                    onClick = function()
                        local step = field.step or 1
                        local val = (nodeRef[field.key] or field.default or 0) - step
                        val = math.max(field.min or -9999, val)
                        if field.type == "int" then val = math.floor(val + 0.5) end
                        applyField(field.key, val)
                    end,
                },
                UI.TextField {
                    value = field.type == "int" and tostring(math.floor(currentVal + 0.5)) or string.format("%.1f", currentVal),
                    fontSize = 11, height = 28, flexGrow = 1,
                    backgroundColor = {45, 45, 60, 255}, fontColor = {220, 230, 255, 255},
                    borderRadius = 4, borderWidth = 1, borderColor = {80, 80, 100, 150},
                    paddingHorizontal = 6, textAlign = "center",
                    onSubmit = function(self, txt)
                        local val = tonumber(txt)
                        if val then
                            val = math.max(field.min or -9999, math.min(field.max or 9999, val))
                            if field.type == "int" then val = math.floor(val + 0.5) end
                            applyField(field.key, val)
                        end
                    end,
                },
                UI.Button {
                    text = "+", fontSize = 14, width = 28, height = 28,
                    backgroundColor = {60, 60, 80, 220}, borderRadius = 4,
                    fontColor = {150, 200, 255, 255}, justifyContent = "center", alignItems = "center",
                    onClick = function()
                        local step = field.step or 1
                        local val = (nodeRef[field.key] or field.default or 0) + step
                        val = math.min(field.max or 9999, val)
                        if field.type == "int" then val = math.floor(val + 0.5) end
                        applyField(field.key, val)
                    end,
                },
            },
        }

    elseif field.type == "text" then
        local currentVal = node[field.key]
        if currentVal == nil then currentVal = field.default or "" end
        return UI.TextField {
            value = tostring(currentVal),
            fontSize = 11, height = 28, width = "100%",
            backgroundColor = {45, 45, 60, 255}, fontColor = {220, 220, 240, 255},
            borderRadius = 4, borderWidth = 1, borderColor = {80, 80, 100, 150},
            paddingHorizontal = 8,
            placeholder = field.label,
            onSubmit = function(self, txt)
                applyField(field.key, txt or "")
            end,
        }

    elseif field.type == "select" then
        local options = field.options
        if type(options) == "string" then options = SN[options] end
        if not options then return nil end

        local currentVal = node[field.key]
        if currentVal == nil then currentVal = field.default end

        local optChildren = {}
        for _, opt in ipairs(options) do
            local isActive = (opt.id == currentVal)
            table.insert(optChildren, UI.Button {
                text = opt.label,
                fontSize = 10, height = 24, width = "100%",
                backgroundColor = isActive and {80, 100, 160, 220} or {50, 50, 65, 180},
                borderRadius = 3,
                fontColor = isActive and {255, 240, 150, 255} or {200, 200, 210, 220},
                paddingLeft = 8, justifyContent = "center",
                onClick = function()
                    applyField(field.key, opt.id)
                end,
            })
        end

        return UI.Panel {
            width = "100%", flexDirection = "column", gap = 2,
            maxHeight = 130, overflow = "scroll",
            children = optChildren,
        }

    elseif field.type == "bool" then
        local currentVal = node[field.key]
        if currentVal == nil then currentVal = field.default or false end
        return UI.Button {
            text = currentVal and "✓ 是" or "✗ 否",
            fontSize = 11, height = 28, width = "100%",
            backgroundColor = currentVal and {50, 100, 50, 220} or {80, 50, 50, 220},
            borderRadius = 4,
            fontColor = currentVal and {150, 255, 150, 255} or {255, 150, 150, 255},
            justifyContent = "center", alignItems = "center",
            onClick = function()
                applyField(field.key, not nodeRef[field.key])
            end,
        }

    elseif field.type == "obj_select" then
        local EditorState = require("editor.EditorState")
        local edState = EditorState.state
        local chKey = edState.chapterIdx .. "_" .. edState.levelIdx
        local objects = edState.objects[chKey] or {}
        local currentIdx = node[field.key] or 0

        local optChildren = {}
        table.insert(optChildren, UI.Button {
            text = "（无）",
            fontSize = 10, height = 22, width = "100%",
            backgroundColor = (currentIdx == 0) and {80, 100, 160, 220} or {50, 50, 65, 180},
            borderRadius = 3,
            fontColor = (currentIdx == 0) and {255, 240, 150, 255} or {200, 200, 210, 220},
            paddingLeft = 6, justifyContent = "center",
            onClick = function() applyField(field.key, 0) end,
        })
        for i, obj in ipairs(objects) do
            local oid = obj.objId or i
            local objLabel = string.format("#%d %s", oid, obj.name or obj.type or "物件")
            local isActive = (oid == currentIdx)
            table.insert(optChildren, UI.Button {
                text = objLabel,
                fontSize = 10, height = 22, width = "100%",
                backgroundColor = isActive and {80, 100, 160, 220} or {50, 50, 65, 180},
                borderRadius = 3,
                fontColor = isActive and {255, 240, 150, 255} or {180, 200, 210, 220},
                paddingLeft = 6, justifyContent = "center",
                onClick = function() applyField(field.key, oid) end,
            })
        end
        return UI.Panel {
            width = "100%", flexDirection = "column", gap = 2,
            maxHeight = 150, overflow = "scroll",
            backgroundColor = {38, 38, 50, 200}, borderRadius = 4,
            paddingVertical = 4, paddingHorizontal = 2,
            children = optChildren,
        }

    elseif field.type == "tex_select" then
        local EditorState = require("editor.EditorState")
        local edState = EditorState.state
        local texList = edState.customTextures or {}
        local catFilter = field.cat_filter
        if catFilter then
            local filtered = {}
            for _, ta in ipairs(texList) do
                if ta.cat == catFilter then table.insert(filtered, ta) end
            end
            texList = filtered
        end
        local currentVal = node[field.key] or ""
        local optChildren = {}
        local noneActive = (currentVal == "" or currentVal == nil)
        table.insert(optChildren, UI.Button {
            text = "（无）",
            fontSize = 10, height = 22, width = "100%",
            backgroundColor = noneActive and {80, 100, 160, 220} or {50, 50, 65, 180},
            borderRadius = 3,
            fontColor = noneActive and {255, 240, 150, 255} or {200, 200, 210, 220},
            paddingLeft = 6, justifyContent = "center",
            onClick = function() applyField(field.key, "") end,
        })
        for _, texAsset in ipairs(texList) do
            local isActive = (texAsset.path == currentVal)
            table.insert(optChildren, UI.Button {
                text = texAsset.name or texAsset.path:match("[^/]+$") or texAsset.path,
                fontSize = 10, height = 22, width = "100%",
                backgroundColor = isActive and {80, 100, 160, 220} or {50, 50, 65, 180},
                borderRadius = 3,
                fontColor = isActive and {255, 240, 150, 255} or {180, 200, 210, 220},
                paddingLeft = 6, justifyContent = "center",
                onClick = function() applyField(field.key, texAsset.path) end,
            })
        end
        return UI.Panel {
            width = "100%", flexDirection = "column", gap = 2,
            maxHeight = 150, overflow = "scroll",
            backgroundColor = {38, 38, 50, 200}, borderRadius = 4,
            paddingVertical = 4, paddingHorizontal = 2,
            children = optChildren,
        }

    elseif field.type == "action_button" then
        return UI.Button {
            text = field.label or "操作", fontSize = 12,
            width = "100%", height = 32, marginTop = 4,
            backgroundColor = {60, 100, 180, 220}, borderRadius = 4,
            fontColor = {255, 255, 255, 255},
            justifyContent = "center", alignItems = "center",
            onClick = function()
                if field.action == "open_dialog_editor" then
                    M.openDialogEditor(state.tree, nodeRef.id, function()
                        state.inspectorNodeId = nil
                        coreApi._buildInspector(nodeRef.id)
                    end, state.ownerObjId)
                end
            end,
        }

    elseif field.type == "path_editor" then
        local points = node[field.key]
        if type(points) ~= "table" then points = {}; node[field.key] = points end
        local pathType = node.pathType or "linear"
        local pointChildren = {}

        local function makeField(labelText, value, onApply, width)
            return UI.Panel {
                flexDirection = "row", alignItems = "center", gap = 2, flexGrow = width and 0 or 1,
                width = width,
                children = {
                    UI.Label { text = labelText, fontSize = 9, fontColor = {140,170,200,200}, width = 18 },
                    UI.TextField {
                        value = string.format("%.1f", value or 0),
                        fontSize = 10, height = 22, flexGrow = 1,
                        backgroundColor = {45, 45, 60, 255}, fontColor = {200, 230, 255, 255},
                        borderRadius = 3, paddingHorizontal = 4, textAlign = "center",
                        onSubmit = function(self, txt)
                            local v = tonumber(txt)
                            if v then onApply(v) end
                        end,
                    },
                },
            }
        end

        local yUpHint = UI.Label { text = "绝对世界坐标 (Y+ = 向上)", fontSize = 9, fontColor = {120,180,140,180}, marginBottom = 4 }

        if pathType == "linear" then
            if #points == 0 then table.insert(points, { x = 10, y = 5 }) end
            local pt = points[1]
            table.insert(pointChildren, yUpHint)
            table.insert(pointChildren, UI.Label { text = "目标坐标", fontSize = 10, fontColor = {160,200,160,220}, marginBottom = 2 })
            table.insert(pointChildren, UI.Panel {
                flexDirection = "row", alignItems = "center", width = "100%", gap = 4,
                children = {
                    makeField("X", pt.x, function(v) pt.x = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                    makeField("Y", pt.y, function(v) pt.y = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                },
            })
        elseif pathType == "bezier" then
            if #points == 0 then table.insert(points, { x = 10, y = 5, cx = 5, cy = 8 }) end
            local pt = points[1]
            if pt.cx == nil then pt.cx = (pt.x or 0) / 2 end
            if pt.cy == nil then pt.cy = (pt.y or 0) + 2 end
            table.insert(pointChildren, yUpHint)
            table.insert(pointChildren, UI.Label { text = "目标坐标", fontSize = 10, fontColor = {160,200,160,220}, marginBottom = 2 })
            table.insert(pointChildren, UI.Panel {
                flexDirection = "row", alignItems = "center", width = "100%", gap = 4,
                children = {
                    makeField("X", pt.x, function(v) pt.x = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                    makeField("Y", pt.y, function(v) pt.y = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                },
            })
            table.insert(pointChildren, UI.Label { text = "控制点坐标", fontSize = 10, fontColor = {200,180,140,220}, marginTop = 4, marginBottom = 2 })
            table.insert(pointChildren, UI.Panel {
                flexDirection = "row", alignItems = "center", width = "100%", gap = 4,
                children = {
                    makeField("cX", pt.cx, function(v) pt.cx = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                    makeField("cY", pt.cy, function(v) pt.cy = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                },
            })
        elseif pathType == "circle" then
            if #points == 0 then table.insert(points, { radius = 2, startAngle = 0, endAngle = 360 }) end
            local pt = points[1]
            if pt.radius == nil then pt.radius = 2 end
            if pt.startAngle == nil then pt.startAngle = 0 end
            if pt.endAngle == nil then pt.endAngle = 360 end
            table.insert(pointChildren, UI.Label { text = "圆弧参数", fontSize = 10, fontColor = {160,200,160,220}, marginBottom = 2 })
            table.insert(pointChildren, UI.Panel {
                flexDirection = "row", alignItems = "center", width = "100%", gap = 4,
                children = {
                    makeField("R", pt.radius, function(v) pt.radius = math.max(0.1, v); M.logNodeChange(nodeRef.id, field.key, points) end),
                },
            })
            table.insert(pointChildren, UI.Panel {
                flexDirection = "row", alignItems = "center", width = "100%", gap = 4, marginTop = 4,
                children = {
                    makeField("起", pt.startAngle, function(v) pt.startAngle = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                    makeField("止", pt.endAngle, function(v) pt.endAngle = v; M.logNodeChange(nodeRef.id, field.key, points) end),
                },
            })
            table.insert(pointChildren, UI.Label { text = "角度(°) 0=右 逆时针", fontSize = 9, fontColor = {120,130,150,180}, marginTop = 2 })
        elseif pathType == "custom" then
            table.insert(pointChildren, UI.Label { text = "途经点(绝对坐标)", fontSize = 10, fontColor = {160,200,160,220}, marginBottom = 2 })
            table.insert(pointChildren, yUpHint)
            for i, pt in ipairs(points) do
                table.insert(pointChildren, UI.Panel {
                    flexDirection = "row", alignItems = "center", width = "100%", gap = 2, height = 26,
                    children = {
                        UI.Label { text = string.format("#%d", i), fontSize = 9, fontColor = {140,160,180,200}, width = 22 },
                        UI.TextField {
                            value = string.format("%.1f", pt.x or 0),
                            fontSize = 10, height = 22, flexGrow = 1,
                            backgroundColor = {45, 45, 60, 255}, fontColor = {200, 230, 255, 255},
                            borderRadius = 3, paddingHorizontal = 4, textAlign = "center",
                            onSubmit = function(self, txt)
                                local v = tonumber(txt)
                                if v then points[i].x = v; M.logNodeChange(nodeRef.id, field.key, points) end
                            end,
                        },
                        UI.TextField {
                            value = string.format("%.1f", pt.y or 0),
                            fontSize = 10, height = 22, flexGrow = 1,
                            backgroundColor = {45, 45, 60, 255}, fontColor = {200, 230, 255, 255},
                            borderRadius = 3, paddingHorizontal = 4, textAlign = "center",
                            onSubmit = function(self, txt)
                                local v = tonumber(txt)
                                if v then points[i].y = v; M.logNodeChange(nodeRef.id, field.key, points) end
                            end,
                        },
                        UI.Button {
                            text = "×", fontSize = 12, width = 22, height = 22,
                            backgroundColor = {100, 40, 40, 200}, borderRadius = 3,
                            fontColor = {255, 180, 180, 255}, justifyContent = "center", alignItems = "center",
                            onClick = function()
                                table.remove(points, i)
                                M.logNodeChange(nodeRef.id, field.key, points)
                                state.inspectorNodeId = nil
                                coreApi._buildInspector(nodeRef.id)
                            end,
                        },
                    },
                })
            end
            table.insert(pointChildren, UI.Button {
                text = "+ 添加路径点", fontSize = 10, height = 24, width = "100%",
                backgroundColor = {50, 80, 60, 220}, borderRadius = 3,
                fontColor = {150, 255, 180, 255}, justifyContent = "center", alignItems = "center",
                marginTop = 2,
                onClick = function()
                    local lastPt = points[#points]
                    local nx = lastPt and (lastPt.x + 2) or 10
                    local ny = lastPt and lastPt.y or 5
                    table.insert(points, { x = nx, y = ny })
                    M.logNodeChange(nodeRef.id, field.key, points)
                    state.inspectorNodeId = nil
                    coreApi._buildInspector(nodeRef.id)
                end,
            })
        end

        return UI.Panel {
            width = "100%", flexDirection = "column", gap = 2,
            maxHeight = 200, overflow = "scroll",
            backgroundColor = {35, 38, 48, 200}, borderRadius = 4,
            paddingVertical = 4, paddingHorizontal = 4,
            children = pointChildren,
        }

    elseif field.type == "audio_select" then
        local EditorState = require("editor.EditorState")
        local edState = EditorState.state
        local audioList = edState.importedAudio or {}
        local currentFile = node[field.key] or ""
        local optChildren = {}
        table.insert(optChildren, UI.Button {
            text = currentFile == "" and "▸ 未选择音效" or "▸ " .. currentFile,
            fontSize = 10, height = 24, width = "100%",
            backgroundColor = {45, 50, 65, 220}, borderRadius = 3,
            fontColor = currentFile == "" and {150, 150, 170, 200} or {180, 220, 255, 255},
            paddingLeft = 6, justifyContent = "center",
            onClick = function()
                if currentFile ~= "" then applyField(field.key, "") end
            end,
        })
        if #audioList > 0 then
            for i, audio in ipairs(audioList) do
                local audioName = audio.name or audio.path or ("音效" .. i)
                local isActive = (currentFile == (audio.path or audio.name or ""))
                table.insert(optChildren, UI.Button {
                    text = audioName,
                    fontSize = 10, height = 22, width = "100%",
                    backgroundColor = isActive and {60, 90, 140, 220} or {50, 50, 65, 180},
                    borderRadius = 3,
                    fontColor = isActive and {255, 240, 150, 255} or {180, 200, 220, 220},
                    paddingLeft = 8, justifyContent = "center",
                    onClick = function() applyField(field.key, audio.path or audio.name or "") end,
                })
            end
        else
            table.insert(optChildren, UI.Label {
                text = "暂无音效，请上传", fontSize = 9, fontColor = {120, 120, 140, 160},
                paddingLeft = 6, marginTop = 2,
            })
        end
        return UI.Panel {
            width = "100%", flexDirection = "column", gap = 2,
            maxHeight = 130, overflow = "scroll",
            backgroundColor = {38, 38, 50, 200}, borderRadius = 4,
            paddingVertical = 4, paddingHorizontal = 2,
            children = optChildren,
        }

    elseif field.type == "layer_opacity_list" then
        local EditorState = require("editor.EditorState")
        local edState = EditorState.state
        local chKey = edState.chapterIdx .. "_" .. edState.levelIdx
        local objects = edState.objects[chKey] or {}
        local targetIdx = node.targetObjIdx or 0
        local ObjIdUtil = require("editor.ObjIdUtil")
        local targetObj = ObjIdUtil.FindByObjId(objects, targetIdx)
        local layerTargets = node[field.key]
        if type(layerTargets) ~= "table" then layerTargets = {}; node[field.key] = layerTargets end
        local layerChildren = {}

        if not targetObj or not targetObj.texLayers or #targetObj.texLayers == 0 then
            table.insert(layerChildren, UI.Label {
                text = "目标物件无贴图图层", fontSize = 9, fontColor = {140, 120, 120, 180},
            })
        else
            for li, tl in ipairs(targetObj.texLayers) do
                local curVal = layerTargets[li]
                if curVal == nil then curVal = 1.0 end
                local layerName = tl.name or ("图层" .. li)
                if #layerName > 8 then layerName = layerName:sub(1, 8) .. ".." end
                table.insert(layerChildren, UI.Panel {
                    flexDirection = "row", alignItems = "center", width = "100%", gap = 2,
                    children = {
                        UI.Label { text = li .. "." .. layerName, fontSize = 9, fontColor = {160, 180, 200, 200}, width = 60 },
                        UI.Button {
                            text = "−", fontSize = 12, width = 22, height = 22,
                            backgroundColor = {60, 60, 80, 220}, borderRadius = 3,
                            fontColor = {150, 200, 255, 255}, justifyContent = "center", alignItems = "center",
                            onClick = function()
                                layerTargets[li] = math.max(0, (layerTargets[li] or 1.0) - 0.1)
                                M.logNodeChange(nodeRef.id, field.key, layerTargets)
                                state.inspectorNodeId = nil
                                coreApi._buildInspector(nodeRef.id)
                            end,
                        },
                        UI.TextField {
                            value = string.format("%.2f", curVal),
                            fontSize = 10, height = 22, flexGrow = 1,
                            backgroundColor = {45, 45, 60, 255}, fontColor = {200, 230, 255, 255},
                            borderRadius = 3, paddingHorizontal = 3, textAlign = "center",
                            onSubmit = function(self, txt)
                                local v = tonumber(txt)
                                if v then
                                    layerTargets[li] = math.max(0, math.min(1, v))
                                    M.logNodeChange(nodeRef.id, field.key, layerTargets)
                                    state.inspectorNodeId = nil
                                    coreApi._buildInspector(nodeRef.id)
                                end
                            end,
                        },
                        UI.Button {
                            text = "+", fontSize = 12, width = 22, height = 22,
                            backgroundColor = {60, 60, 80, 220}, borderRadius = 3,
                            fontColor = {150, 200, 255, 255}, justifyContent = "center", alignItems = "center",
                            onClick = function()
                                layerTargets[li] = math.min(1, (layerTargets[li] or 1.0) + 0.1)
                                M.logNodeChange(nodeRef.id, field.key, layerTargets)
                                state.inspectorNodeId = nil
                                coreApi._buildInspector(nodeRef.id)
                            end,
                        },
                    },
                })
            end
        end
        return UI.Panel {
            width = "100%", flexDirection = "column", gap = 3,
            backgroundColor = {38, 38, 50, 200}, borderRadius = 4,
            paddingVertical = 4, paddingHorizontal = 4,
            children = layerChildren,
        }
    end

    return nil
end

return M
