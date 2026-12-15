-- ============================================================================
-- NodeCanvasCore.lua - shared state, viewport, rendering, inspector shell
-- 使用 NanoVG 渲染, 支持拖拽节点、连接端口、平移缩放
-- Inspector 面板使用 UI 组件（支持 TextBox 编辑）
-- ============================================================================

local SN = require("StrategyNode")

local M = {}

local graph_, bridge_

-- ============================================================================
-- 状态
-- ============================================================================

local state = {
    active = false,
    tree = nil,
    fieldName = "",
    obj = nil,
    onClose = nil,

    -- 视口
    panX = 0,
    panY = 0,
    zoom = 1.0,

    -- 交互
    draggingNode = nil,
    dragOffsetX = 0,
    dragOffsetY = 0,
    dragStartNodeX = 0,
    dragStartNodeY = 0,
    panning = false,
    panStartX = 0,
    panStartY = 0,
    panStartPanX = 0,
    panStartPanY = 0,

    -- 连线
    connecting = false,
    connSrcNodeId = nil,
    connSrcPortIdx = nil,
    connSrcIsOutput = true,
    connMouseX = 0,
    connMouseY = 0,

    -- 选中
    selectedNode = nil,

    -- 右键菜单
    contextMenu = false,
    contextX = 0,
    contextY = 0,
    menuWorldX = 0,
    menuWorldY = 0,
    menuSelectedCat = 1,  -- 当前选中的分类tab索引

    -- Inspector (UI 组件)
    inspectorRoot = nil,
    inspectorNodeId = nil,  -- 当前 inspector 正在展示的节点 id

    -- Dropdown (节点类型快捷创建)
    dropdownVisible = false,
}

M.state = state

function M.Bind(deps)
    graph_ = deps.graph
    bridge_ = deps.bridge
end

-- ============================================================================
-- 视觉常量
-- ============================================================================

local NODE_W         = 170
local NODE_HEADER_H  = 30
local NODE_PORT_H    = 24
local NODE_PADDING   = 10
local PORT_RADIUS    = 5.5
local GRID_SIZE      = 50
local INSPECTOR_W    = 280

-- 颜色调色板
local COL_BG         = {22, 22, 28, 252}
local COL_GRID       = {50, 50, 60}
local COL_NODE_BODY  = {38, 38, 46, 245}
local COL_NODE_BORDER= {60, 60, 70, 200}
local COL_SEL_BORDER = {255, 200, 60, 240}
local COL_SHADOW     = {0, 0, 0, 60}
local COL_TOOLBAR    = {30, 30, 38, 245}
local COL_MENU_BG    = {42, 42, 52, 248}
local COL_MENU_HOVER = {70, 70, 95, 200}
local COL_TEXT       = {220, 220, 230, 240}
local COL_TEXT_DIM   = {160, 160, 175, 200}
local COL_TEXT_HINT  = {120, 120, 140, 160}


-- ============================================================================
-- 公共接口
-- ============================================================================

function M.IsActive()
    return state.active
end

function M.JustClosed()
    return state.justClosed == true
end

function M.ClearJustClosed()
    state.justClosed = false
end

function M.Open(obj, fieldName, onClose)
    state.active = true
    state.obj = obj
    state.fieldName = fieldName
    state.onClose = onClose
    state.ownerObjId = obj.objId or nil  -- 记录宿主物件 objId，供事件日志使用

    if obj[fieldName] and obj[fieldName].rootId then
        state.tree = obj[fieldName]
        -- 重置 ID 计数器，确保新建节点不会覆盖已有节点
        local maxId = 0
        for id, _ in pairs(state.tree.nodes) do
            if id > maxId then maxId = id end
        end
        SN.ResetIdCounter(maxId)
    else
        state.tree = SN.CreateTree()
        obj[fieldName] = state.tree
    end

    local evNode = state.tree.nodes[state.tree.rootId]
    if evNode then
        state.panX = -evNode.x + 350
        state.panY = -evNode.y + 250
    end

    state.selectedNode = nil
    state.contextMenu = false
    state.connecting = false
    state.dropdownVisible = false

    M._setEditorUIVisible(false)
    M._destroyInspector()
end

function M.Close()
    -- 如果 DialogEditor 仍打开，先确认关闭（保存改动到事件日志）
    bridge_.closeDialogEditorIfOpen()
    M._destroyInspector()
    M._setEditorUIVisible(true)
    if state.onClose then state.onClose() end
    state.active = false
    state.tree = nil
    state.obj = nil
    state.contextMenu = false
    state.connecting = false
    state.dropdownVisible = false
end

function M._setEditorUIVisible(visible)
    local UI = require("urhox-libs/UI")
    if not visible then
        -- 保存当前编辑器 UI root 并替换为节点画布专用 root（空透明容器）
        state.prevUIRoot = UI.GetRoot()
        state.canvasUIRoot = UI.Panel {
            width = "100%", height = "100%",
            pointerEvents = "box-none",
        }
        UI.SetRoot(state.canvasUIRoot, false)
    else
        -- 恢复编辑器 UI root
        if state.prevUIRoot then
            UI.SetRoot(state.prevUIRoot, false)
        end
        state.prevUIRoot = nil
        state.canvasUIRoot = nil
    end
end

-- ============================================================================
-- Inspector UI 组件（实际可编辑面板）
-- ============================================================================

function M._destroyInspector()
    if state.inspectorRoot then
        state.inspectorRoot:Destroy()
        state.inspectorRoot = nil
    end
    state.inspectorNodeId = nil
end

function M._buildInspector(nodeId)
    -- 如果已经在展示该节点则不重建
    if state.inspectorNodeId == nodeId and state.inspectorRoot then return end
    M._destroyInspector()

    local node = state.tree and state.tree.nodes[nodeId]
    if not node then return end

    local UI = require("urhox-libs/UI")
    local meta = SN.NODE_TYPES[node.type] or { label = "?", color = {128,128,128}, desc = "" }
    local fields = SN.INSPECTOR_FIELDS[node.type]

    local physW = graphics:GetWidth()
    local dpr = graphics:GetDPR()
    local logW = physW / dpr

    local children = {}

    -- 标题行
    table.insert(children, UI.Label {
        text = (meta.icon or "") .. " " .. meta.label,
        fontSize = 14, fontColor = {meta.color[1], meta.color[2], meta.color[3], 255},
        marginBottom = 2,
    })
    table.insert(children, UI.Label {
        text = meta.desc or "", fontSize = 10, fontColor = {140, 140, 160, 200}, marginBottom = 8,
    })

    -- 分割线
    table.insert(children, UI.Panel { width = "100%", height = 1, backgroundColor = {80, 80, 100, 100}, marginBottom = 8 })

    if not fields or #fields == 0 then
        table.insert(children, UI.Label { text = "该节点无可编辑属性", fontSize = 11, fontColor = {120,120,140,180} })
    else
        for _, field in ipairs(fields) do
            -- showWhen 条件过滤：字段仅在节点某个属性匹配时显示
            if field.showWhen then
                local visible = true
                for condKey, condVal in pairs(field.showWhen) do
                    if node[condKey] ~= condVal then visible = false; break end
                end
                if not visible then goto continueField end
            end
            -- hideWhen 条件过滤：字段在节点某个属性匹配时隐藏
            if field.hideWhen then
                for condKey, condVal in pairs(field.hideWhen) do
                    if node[condKey] == condVal then goto continueField end
                end
            end

            -- 字段标签
            table.insert(children, UI.Label {
                text = field.label, fontSize = 10, fontColor = {180, 180, 200, 220}, marginBottom = 2,
            })

            -- 字段编辑器
            local editor = bridge_.createFieldEditor(node, field)
            if editor then
                table.insert(children, editor)
            end

            -- 间距
            table.insert(children, UI.Panel { width = "100%", height = 6 })
            ::continueField::
        end
    end

    -- 删除节点按钮（非 event）
    if node.type ~= "event" then
        table.insert(children, UI.Panel { width = "100%", height = 1, backgroundColor = {80, 50, 50, 100}, marginTop = 10, marginBottom = 6 })
        table.insert(children, UI.Button {
            text = "删除节点", fontSize = 11, width = "100%", height = 28,
            backgroundColor = {120, 40, 40, 220}, borderRadius = 4,
            fontColor = {255, 200, 200, 255}, justifyContent = "center", alignItems = "center",
            onClick = function()
                bridge_.logNodeRemove(nodeId)
                SN.RemoveNode(state.tree, nodeId)
                state.selectedNode = nil
                M._destroyInspector()
            end,
        })
    end

    -- 创建面板容器
    local panelWidth = INSPECTOR_W / dpr
    state.inspectorRoot = UI.Panel {
        position = "absolute",
        top = 40 / dpr,
        right = 0,
        width = panelWidth,
        height = "100%",
        backgroundColor = {32, 32, 40, 235},
        borderLeftWidth = 1,
        borderColor = {70, 70, 85, 200},
        paddingTop = 12,
        paddingBottom = 60,
        paddingLeft = 12,
        paddingRight = 12,
        flexDirection = "column",
        overflow = "scroll",
        children = children,
    }

    -- 挂载到节点画布专用 UI root
    local canvasRoot = state.canvasUIRoot
    if canvasRoot then
        canvasRoot:AddChild(state.inspectorRoot)
    end
    state.inspectorNodeId = nodeId
end

-- ============================================================================
-- 坐标转换
-- ============================================================================

local function screenToWorld(sx, sy)
    return (sx - state.panX) / state.zoom, (sy - state.panY) / state.zoom
end

local function worldToScreen(wx, wy)
    return wx * state.zoom + state.panX, wy * state.zoom + state.panY
end

-- ============================================================================
-- 输入处理
-- ============================================================================

function M.HandleInput(dt)
    if not state.active then return end

    state.justClosed = false

    if bridge_.handleDialogEditorInput() then return end

    -- ESC 关闭
    if input:GetKeyPress(KEY_ESCAPE) then
        if state.contextMenu then
            state.contextMenu = false
        else
            state.justClosed = true
            M.Close()
        end
        return
    end

    local mx = input.mousePosition.x
    local my = input.mousePosition.y
    local wx, wy = screenToWorld(mx, my)

    -- Inspector 区域检测 (右侧 UI 面板)
    local physW = graphics:GetWidth()
    local inInspector = state.selectedNode and state.inspectorRoot and mx > (physW - INSPECTOR_W)

    -- 滚轮缩放
    local wheel = input.mouseMoveWheel
    if wheel ~= 0 and not inInspector then
        local oldZoom = state.zoom
        local factor = 1.0005
        local newZoom = state.zoom * (factor ^ wheel)
        state.zoom = math.max(0.2, math.min(4.0, newZoom))
        local ratio = state.zoom / oldZoom
        state.panX = mx - (mx - state.panX) * ratio
        state.panY = my - (my - state.panY) * ratio
    end

    -- Delete 删除选中节点（inspector 区域内或输入框聚焦时不触发）
    if input:GetKeyPress(KEY_DELETE) or input:GetKeyPress(KEY_BACKSPACE) then
        local focused = UI.GetFocus and UI.GetFocus()
        local isTextEditing = focused and focused.OnTextInput
        local pointerOverUI = UI.IsPointerOverUI and UI.IsPointerOverUI()
        if inInspector or isTextEditing or pointerOverUI then
            return
        end
        if not isTextEditing and not inInspector then
            if state.selectedNode and state.tree.nodes[state.selectedNode] then
                local node = state.tree.nodes[state.selectedNode]
                if node.type ~= "event" then
                    bridge_.logNodeRemove(state.selectedNode)
                    SN.RemoveNode(state.tree, state.selectedNode)
                    state.selectedNode = nil
                    M._destroyInspector()
                end
            end
        end
        return
    end

    -- 右键菜单
    if input:GetMouseButtonPress(MOUSEB_RIGHT) then
        if state.connecting then
            state.connecting = false
        elseif not inInspector then
            state.contextMenu = true
            state.contextX = mx
            state.contextY = my
            state.menuWorldX = wx
            state.menuWorldY = wy
        end
        return
    end

    -- 左键按下
    if input:GetMouseButtonPress(MOUSEB_LEFT) then
        -- Inspector 面板内点击由 UI 组件处理，不再干预
        if inInspector then
            return
        end

        -- 上下文菜单点击
        if state.contextMenu then
            local handled, keepOpen = graph_.handleContextMenuClick(mx, my)
            if not keepOpen then
                state.contextMenu = false
            end
            if handled then return end
        end

        -- 端口命中
        local portNodeId, portIdx, isOutput = graph_.hitTestPort(wx, wy)
        if portNodeId then
            state.connecting = true
            state.connSrcNodeId = portNodeId
            state.connSrcPortIdx = portIdx
            state.connSrcIsOutput = isOutput
            state.connMouseX = mx
            state.connMouseY = my
            return
        end

        -- 节点命中
        local hitId = graph_.hitTestNode(wx, wy)
        if hitId then
            state.selectedNode = hitId
            state.draggingNode = hitId
            local node = state.tree.nodes[hitId]
            state.dragOffsetX = wx - node.x
            state.dragOffsetY = wy - node.y
            state.dragStartNodeX = node.x
            state.dragStartNodeY = node.y
            M._buildInspector(hitId)
        else
            state.selectedNode = nil
            M._destroyInspector()
            state.panning = true
            state.panStartX = mx
            state.panStartY = my
            state.panStartPanX = state.panX
            state.panStartPanY = state.panY
        end
    end

    -- 中键平移
    if input:GetMouseButtonPress(MOUSEB_MIDDLE) then
        state.panning = true
        state.panStartX = mx
        state.panStartY = my
        state.panStartPanX = state.panX
        state.panStartPanY = state.panY
    end

    -- 拖拽中
    if input:GetMouseButtonDown(MOUSEB_LEFT) or input:GetMouseButtonDown(MOUSEB_MIDDLE) then
        if state.draggingNode then
            local node = state.tree.nodes[state.draggingNode]
            if node then
                node.x = wx - state.dragOffsetX
                node.y = wy - state.dragOffsetY
            end
        elseif state.panning then
            state.panX = state.panStartPanX + (mx - state.panStartX)
            state.panY = state.panStartPanY + (my - state.panStartY)
        elseif state.connecting then
            state.connMouseX = mx
            state.connMouseY = my
        end
    end

    -- 释放
    if not input:GetMouseButtonDown(MOUSEB_LEFT) and not input:GetMouseButtonDown(MOUSEB_MIDDLE) then
        if state.connecting then
            local portNodeId2, portIdx2, isOutput2 = graph_.hitTestPort(wx, wy)
            if portNodeId2 and portNodeId2 ~= state.connSrcNodeId and isOutput2 ~= state.connSrcIsOutput then
                graph_.makeConnection(state.connSrcNodeId, state.connSrcPortIdx, state.connSrcIsOutput,
                                  portNodeId2, portIdx2, isOutput2)
            end
            state.connecting = false
        end
        if state.draggingNode then
            local movedNode = state.tree.nodes[state.draggingNode]
            if movedNode and (movedNode.x ~= state.dragStartNodeX or movedNode.y ~= state.dragStartNodeY) then
                bridge_.logNodeChange(state.draggingNode, "x", movedNode.x)
                bridge_.logNodeChange(state.draggingNode, "y", movedNode.y)
            end
        end
        state.draggingNode = nil
        state.panning = false
    end
end


-- ============================================================================
-- NanoVG 渲染入口
-- ============================================================================

function M.Draw(vg, physW, physH)
    if not state.active or not state.tree then return end

    -- 深色背景
    nvgBeginPath(vg)
    nvgRect(vg, 0, 0, physW, physH)
    nvgFillColor(vg, nvgRGBA(COL_BG[1], COL_BG[2], COL_BG[3], COL_BG[4]))
    nvgFill(vg)

    -- 网格
    M._drawGrid(vg, physW, physH)

    -- 连线
    M._drawConnections(vg)

    -- 正在连线
    if state.connecting then
        M._drawConnectingLine(vg)
    end

    -- 节点
    for id, node in pairs(state.tree.nodes) do
        M._drawNode(vg, node, id == state.selectedNode)
    end

    -- 右键菜单 (最上层 NanoVG)
    if state.contextMenu then
        graph_.drawContextMenu(vg, { COL_MENU_BG=COL_MENU_BG, COL_MENU_HOVER=COL_MENU_HOVER, COL_TEXT=COL_TEXT })
    end

    -- 顶部工具栏
    M._drawToolbar(vg, physW)

    -- 底部提示
    M._drawHints(vg, physW, physH)

    -- 对话编辑器实时预览（覆盖在最上层）
    bridge_.drawDialogEditorPreview(vg, physW, physH)
end

-- ============================================================================
-- 绘制: 网格
-- ============================================================================

function M._drawGrid(vg, physW, physH)
    local gridSize = GRID_SIZE * state.zoom
    if gridSize < 8 then return end

    local alpha = math.min(35, math.floor(gridSize * 0.6))
    local startX = state.panX % gridSize
    local startY = state.panY % gridSize

    nvgBeginPath(vg)
    nvgStrokeColor(vg, nvgRGBA(COL_GRID[1], COL_GRID[2], COL_GRID[3], alpha))
    nvgStrokeWidth(vg, 0.8)

    local x = startX
    while x < physW do
        nvgMoveTo(vg, x, 0)
        nvgLineTo(vg, x, physH)
        x = x + gridSize
    end
    local y = startY
    while y < physH do
        nvgMoveTo(vg, 0, y)
        nvgLineTo(vg, physW, y)
        y = y + gridSize
    end
    nvgStroke(vg)

    -- 粗网格
    local bigGrid = gridSize * 5
    if bigGrid > 40 then
        local bigAlpha = math.min(50, math.floor(bigGrid * 0.3))
        local bsx = state.panX % bigGrid
        local bsy = state.panY % bigGrid
        nvgBeginPath(vg)
        nvgStrokeColor(vg, nvgRGBA(COL_GRID[1], COL_GRID[2], COL_GRID[3], bigAlpha))
        nvgStrokeWidth(vg, 1.2)
        x = bsx
        while x < physW do
            nvgMoveTo(vg, x, 0)
            nvgLineTo(vg, x, physH)
            x = x + bigGrid
        end
        y = bsy
        while y < physH do
            nvgMoveTo(vg, 0, y)
            nvgLineTo(vg, physW, y)
            y = y + bigGrid
        end
        nvgStroke(vg)
    end
end

-- ============================================================================
-- 绘制: 节点
-- ============================================================================

function M._drawNode(vg, node, isSelected)
    local sx, sy = worldToScreen(node.x, node.y)
    local sw = NODE_W * state.zoom
    local nh = graph_.getNodeHeight(node)
    local sh = nh * state.zoom
    local rr = 8 * state.zoom

    local meta = SN.NODE_TYPES[node.type] or { label = "?", color = {128, 128, 128}, icon = "?" }
    local r, g, b = meta.color[1], meta.color[2], meta.color[3]

    -- 阴影
    nvgBeginPath(vg)
    nvgRoundedRect(vg, sx + 2 * state.zoom, sy + 3 * state.zoom, sw, sh, rr)
    nvgFillColor(vg, nvgRGBA(COL_SHADOW[1], COL_SHADOW[2], COL_SHADOW[3], COL_SHADOW[4]))
    nvgFill(vg)

    -- 主体
    nvgBeginPath(vg)
    nvgRoundedRect(vg, sx, sy, sw, sh, rr)
    nvgFillColor(vg, nvgRGBA(COL_NODE_BODY[1], COL_NODE_BODY[2], COL_NODE_BODY[3], COL_NODE_BODY[4]))
    nvgFill(vg)

    -- 边框
    if isSelected then
        nvgStrokeColor(vg, nvgRGBA(COL_SEL_BORDER[1], COL_SEL_BORDER[2], COL_SEL_BORDER[3], COL_SEL_BORDER[4]))
        nvgStrokeWidth(vg, 2.5 * state.zoom)
    else
        nvgStrokeColor(vg, nvgRGBA(COL_NODE_BORDER[1], COL_NODE_BORDER[2], COL_NODE_BORDER[3], COL_NODE_BORDER[4]))
        nvgStrokeWidth(vg, 1.0 * state.zoom)
    end
    nvgStroke(vg)

    -- 头部渐变
    local headerH = NODE_HEADER_H * state.zoom
    nvgSave(vg)
    nvgIntersectScissor(vg, sx, sy, sw, headerH)
    nvgBeginPath(vg)
    nvgRoundedRect(vg, sx, sy, sw, sh, rr)
    local headerPaint = nvgLinearGradient(vg, sx, sy, sx, sy + headerH,
        nvgRGBA(r, g, b, 200), nvgRGBA(math.floor(r * 0.7), math.floor(g * 0.7), math.floor(b * 0.7), 200))
    nvgFillPaint(vg, headerPaint)
    nvgFill(vg)
    nvgRestore(vg)

    -- 头部分隔线
    nvgBeginPath(vg)
    nvgMoveTo(vg, sx, sy + headerH)
    nvgLineTo(vg, sx + sw, sy + headerH)
    nvgStrokeColor(vg, nvgRGBA(0, 0, 0, 60))
    nvgStrokeWidth(vg, 1)
    nvgStroke(vg)

    -- 头部文字
    nvgFontFace(vg, "sans")
    local iconSize = 14 * state.zoom
    local titleSize = 12 * state.zoom
    nvgFontSize(vg, iconSize)
    nvgFillColor(vg, nvgRGBA(255, 255, 255, 220))
    nvgTextAlign(vg, NVG_ALIGN_LEFT + NVG_ALIGN_MIDDLE)
    local iconX = sx + 8 * state.zoom
    local headerCenterY = sy + headerH / 2
    nvgText(vg, iconX, headerCenterY, meta.icon or "")

    nvgFontSize(vg, titleSize)
    nvgFillColor(vg, nvgRGBA(255, 255, 255, 240))
    nvgText(vg, iconX + iconSize + 4 * state.zoom, headerCenterY, meta.label)

    -- 摘要行
    local extraLines = graph_.getNodeContentLines(node)
    if extraLines > 0 then
        local inPorts = SN.GetInputPorts(node)
        local outPorts = SN.GetOutputPorts(node)
        local portCount = math.max(#inPorts, #outPorts)
        local summaryY = sy + headerH + portCount * NODE_PORT_H * state.zoom + 4 * state.zoom
        nvgFontSize(vg, 10 * state.zoom)
        nvgFillColor(vg, nvgRGBA(COL_TEXT_DIM[1], COL_TEXT_DIM[2], COL_TEXT_DIM[3], COL_TEXT_DIM[4]))
        nvgTextAlign(vg, NVG_ALIGN_CENTER + NVG_ALIGN_TOP)
        local summary = graph_.getNodeSummary(node)
        if summary then
            nvgText(vg, sx + sw / 2, summaryY, summary)
        end
    end

    -- 输入端口
    local inPorts = SN.GetInputPorts(node)
    for pi, port in ipairs(inPorts) do
        local px, py = graph_.getInputPortPos(node, pi)
        local spx, spy = worldToScreen(px, py)
        M._drawPort(vg, spx, spy, port, false)
    end

    -- 输出端口
    local outPorts = SN.GetOutputPorts(node)
    for pi, port in ipairs(outPorts) do
        if port.isAdd then
            local px, py = graph_.getOutputPortPos(node, pi)
            local spx, spy = worldToScreen(px, py)
            nvgFontSize(vg, 12 * state.zoom)
            nvgFillColor(vg, nvgRGBA(150, 150, 160, 180))
            nvgTextAlign(vg, NVG_ALIGN_CENTER + NVG_ALIGN_MIDDLE)
            nvgText(vg, spx, spy, "+")
        else
            local px, py = graph_.getOutputPortPos(node, pi)
            local spx, spy = worldToScreen(px, py)
            M._drawPort(vg, spx, spy, port, true)
        end
    end
end

function M._drawPort(vg, spx, spy, port, isOutput)
    local pr = PORT_RADIUS * state.zoom
    local pc = SN.PORT_COLORS[port.type] or {180, 180, 180}

    if port.type == "flow" then
        local s = pr * 1.2
        nvgBeginPath(vg)
        if isOutput then
            nvgMoveTo(vg, spx - s * 0.5, spy - s)
            nvgLineTo(vg, spx + s, spy)
            nvgLineTo(vg, spx - s * 0.5, spy + s)
        else
            nvgMoveTo(vg, spx + s * 0.5, spy - s)
            nvgLineTo(vg, spx - s, spy)
            nvgLineTo(vg, spx + s * 0.5, spy + s)
        end
        nvgClosePath(vg)
        nvgFillColor(vg, nvgRGBA(pc[1], pc[2], pc[3], 220))
        nvgFill(vg)
        nvgStrokeColor(vg, nvgRGBA(20, 20, 25, 180))
        nvgStrokeWidth(vg, 1.0 * state.zoom)
        nvgStroke(vg)
    else
        nvgBeginPath(vg)
        nvgCircle(vg, spx, spy, pr)
        nvgFillColor(vg, nvgRGBA(pc[1], pc[2], pc[3], 220))
        nvgFill(vg)
        nvgStrokeColor(vg, nvgRGBA(20, 20, 25, 180))
        nvgStrokeWidth(vg, 1.2 * state.zoom)
        nvgStroke(vg)
    end

    -- 端口名
    nvgFontFace(vg, "sans")
    nvgFontSize(vg, 10 * state.zoom)
    nvgFillColor(vg, nvgRGBA(COL_TEXT_DIM[1], COL_TEXT_DIM[2], COL_TEXT_DIM[3], COL_TEXT_DIM[4]))
    if isOutput then
        nvgTextAlign(vg, NVG_ALIGN_RIGHT + NVG_ALIGN_MIDDLE)
        nvgText(vg, spx - (PORT_RADIUS + 5) * state.zoom, spy, port.name)
    else
        nvgTextAlign(vg, NVG_ALIGN_LEFT + NVG_ALIGN_MIDDLE)
        nvgText(vg, spx + (PORT_RADIUS + 5) * state.zoom, spy, port.name)
    end
end


-- ============================================================================
-- 绘制: 连线
-- ============================================================================

function M._drawConnections(vg)
    local conns = SN.GetAllConnections(state.tree)
    for _, conn in ipairs(conns) do
        local srcNode = state.tree.nodes[conn.srcNodeId]
        local dstNode = state.tree.nodes[conn.dstNodeId]
        if srcNode and dstNode then
            local sx, sy = graph_.getOutputPortPos(srcNode, conn.srcPortIdx)
            local dx, dy = graph_.getInputPortPos(dstNode, conn.dstPortIdx)
            sx, sy = worldToScreen(sx, sy)
            dx, dy = worldToScreen(dx, dy)
            M._drawBezier(vg, sx, sy, dx, dy, conn.portType)
        end
    end
end

function M._drawBezier(vg, x1, y1, x2, y2, portType)
    local pc = SN.PORT_COLORS[portType] or {180, 180, 180}
    local dist = math.abs(x2 - x1) * 0.4 + 30 * state.zoom
    dist = math.max(dist, 40 * state.zoom)

    nvgBeginPath(vg)
    nvgMoveTo(vg, x1, y1)
    nvgBezierTo(vg, x1 + dist, y1, x2 - dist, y2, x2, y2)
    nvgStrokeColor(vg, nvgRGBA(pc[1], pc[2], pc[3], 160))
    nvgStrokeWidth(vg, 2.2 * state.zoom)
    nvgStroke(vg)
end

function M._drawConnectingLine(vg)
    local srcNode = state.tree.nodes[state.connSrcNodeId]
    if not srcNode then return end

    local px, py
    if state.connSrcIsOutput then
        px, py = graph_.getOutputPortPos(srcNode, state.connSrcPortIdx)
    else
        px, py = graph_.getInputPortPos(srcNode, state.connSrcPortIdx)
    end
    px, py = worldToScreen(px, py)

    local mx, my = state.connMouseX, state.connMouseY
    if state.connSrcIsOutput then
        M._drawBezier(vg, px, py, mx, my, "flow")
    else
        M._drawBezier(vg, mx, my, px, py, "flow")
    end
end

-- ============================================================================
-- 绘制: 顶部工具栏
-- ============================================================================

function M._drawToolbar(vg, physW)
    local barH = 40

    nvgBeginPath(vg)
    nvgRect(vg, 0, 0, physW, barH)
    nvgFillColor(vg, nvgRGBA(COL_TOOLBAR[1], COL_TOOLBAR[2], COL_TOOLBAR[3], COL_TOOLBAR[4]))
    nvgFill(vg)
    nvgBeginPath(vg)
    nvgMoveTo(vg, 0, barH)
    nvgLineTo(vg, physW, barH)
    nvgStrokeColor(vg, nvgRGBA(70, 70, 85, 180))
    nvgStrokeWidth(vg, 1)
    nvgStroke(vg)

    nvgFontFace(vg, "sans")
    nvgFontSize(vg, 15)
    nvgFillColor(vg, nvgRGBA(240, 200, 60, 240))
    nvgTextAlign(vg, NVG_ALIGN_LEFT + NVG_ALIGN_MIDDLE)
    local title = "策略节点编辑器"
    if state.fieldName == "triggerStrategy" then
        title = "触发策略 - 节点编辑器"
    elseif state.fieldName == "executorStrategy" then
        title = "执行策略 - 节点编辑器"
    end
    nvgText(vg, 14, barH / 2, title)

    -- 缩放
    nvgFontSize(vg, 12)
    nvgFillColor(vg, nvgRGBA(COL_TEXT_DIM[1], COL_TEXT_DIM[2], COL_TEXT_DIM[3], COL_TEXT_DIM[4]))
    nvgTextAlign(vg, NVG_ALIGN_CENTER + NVG_ALIGN_MIDDLE)
    nvgText(vg, physW / 2, barH / 2, string.format("%.0f%%", state.zoom * 100))

    -- 节点数
    local nodeCount = 0
    if state.tree then
        for _ in pairs(state.tree.nodes) do nodeCount = nodeCount + 1 end
    end
    nvgFontSize(vg, 11)
    nvgFillColor(vg, nvgRGBA(COL_TEXT_HINT[1], COL_TEXT_HINT[2], COL_TEXT_HINT[3], COL_TEXT_HINT[4]))
    nvgTextAlign(vg, NVG_ALIGN_CENTER + NVG_ALIGN_MIDDLE)
    nvgText(vg, physW / 2, barH / 2 + 14, nodeCount .. " nodes")

    -- 关闭提示
    nvgFontSize(vg, 12)
    nvgFillColor(vg, nvgRGBA(200, 200, 210, 200))
    nvgTextAlign(vg, NVG_ALIGN_RIGHT + NVG_ALIGN_MIDDLE)
    nvgText(vg, physW - 14, barH / 2, "[ESC] 关闭")
end

-- ============================================================================
-- 绘制: 底部提示
-- ============================================================================

function M._drawHints(vg, physW, physH)
    local hintY = physH - 24
    nvgFontFace(vg, "sans")
    nvgFontSize(vg, 10)
    nvgFillColor(vg, nvgRGBA(COL_TEXT_HINT[1], COL_TEXT_HINT[2], COL_TEXT_HINT[3], COL_TEXT_HINT[4]))
    nvgTextAlign(vg, NVG_ALIGN_LEFT + NVG_ALIGN_MIDDLE)
    nvgText(vg, 14, hintY, "右键:添加节点 | 拖拽端口:连线 | 中键/空白拖拽:平移 | 滚轮:缩放 | Del:删除")
end

return M
