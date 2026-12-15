-- NodeCanvasGraph.lua - node tree CRUD, ports, context menu, summaries
local SN = require("StrategyNode")

local M = {}

local state
local coreApi
local bridge
local NODE_W, NODE_HEADER_H, NODE_PORT_H, NODE_PADDING, PORT_RADIUS

function M.Bind(api, ctx)
    coreApi = api
    state = ctx.state
    bridge = ctx.bridge
    NODE_W = ctx.NODE_W
    NODE_HEADER_H = ctx.NODE_HEADER_H
    NODE_PORT_H = ctx.NODE_PORT_H
    NODE_PADDING = ctx.NODE_PADDING
    PORT_RADIUS = ctx.PORT_RADIUS
end

function M.getNodeContentLines(node)
    if node.type == "value" or node.type == "string" or node.type == "param"
       or node.type == "compare" or node.type == "math" or node.type == "logic"
       or node.type == "concat" then
        return 1
    end
    if node.type == "spawn" or node.type == "play_fx" or node.type == "dialog"
       or node.type == "delay" or node.type == "repeat_n" or node.type == "win_level"
       or node.type == "set_var" or node.type == "damage" or node.type == "camera_zoom"
       or node.type == "read_item" or node.type == "modify_item"
       or node.type == "set_ability" or node.type == "destroy_self" then
        return 1
    end
    return 0
end

function M.getNodeHeight(node)
    local inPorts = SN.GetInputPorts(node)
    local outPorts = SN.GetOutputPorts(node)
    local portCount = math.max(#inPorts, #outPorts)
    local extraLines = M.getNodeContentLines(node)
    return NODE_HEADER_H + math.max(portCount, 1) * NODE_PORT_H + extraLines * NODE_PORT_H + NODE_PADDING
end

-- ============================================================================
-- 端口位置计算 (世界坐标)
-- ============================================================================

function M.getInputPortPos(node, portIdx)
    local x = node.x
    local y = node.y + NODE_HEADER_H + (portIdx - 0.5) * NODE_PORT_H
    return x, y
end

function M.getOutputPortPos(node, portIdx)
    local y = node.y + NODE_HEADER_H + (portIdx - 0.5) * NODE_PORT_H
    local x = node.x + NODE_W
    return x, y
end
function M.hitTestNode(wx, wy)
    for id, node in pairs(state.tree.nodes) do
        local nh = M.getNodeHeight(node)
        if wx >= node.x and wx <= node.x + NODE_W and wy >= node.y and wy <= node.y + nh then
            return id
        end
    end
    return nil
end

function M.hitTestPort(wx, wy)
    local hitR = (PORT_RADIUS + 5)
    for id, node in pairs(state.tree.nodes) do
        local inPorts = SN.GetInputPorts(node)
        for pi = 1, #inPorts do
            local px, py = M.getInputPortPos(node, pi)
            local dx, dy = wx - px, wy - py
            if dx * dx + dy * dy <= hitR * hitR then
                return id, pi, false
            end
        end
        local outPorts = SN.GetOutputPorts(node)
        for pi = 1, #outPorts do
            local px, py = M.getOutputPortPos(node, pi)
            local dx, dy = wx - px, wy - py
            if dx * dx + dy * dy <= hitR * hitR then
                return id, pi, true
            end
        end
    end
    return nil
end
-- ============================================================================
-- 建立连接
-- ============================================================================

function M.makeConnection(nodeA, portA, isOutputA, nodeB, portB, isOutputB)
    local srcNodeId, srcPortIdx, dstNodeId, dstPortIdx
    if isOutputA then
        srcNodeId, srcPortIdx = nodeA, portA
        dstNodeId, dstPortIdx = nodeB, portB
    else
        srcNodeId, srcPortIdx = nodeB, portB
        dstNodeId, dstPortIdx = nodeA, portA
    end

    local srcNode = state.tree.nodes[srcNodeId]
    local dstNode = state.tree.nodes[dstNodeId]
    if not srcNode or not dstNode then return end

    local srcPorts = SN.GetOutputPorts(srcNode)
    local dstPorts = SN.GetInputPorts(dstNode)
    local srcPort = srcPorts[srcPortIdx]
    local dstPort = dstPorts[dstPortIdx]
    if not srcPort or not dstPort then return end

    -- 类型兼容性
    if srcPort.type == "flow" and dstPort.type ~= "flow" then return end
    if srcPort.type ~= "flow" and dstPort.type == "flow" then return end

    local ok = SN.Connect(state.tree, srcNodeId, srcPort, dstNodeId, dstPort)
    if not ok then return end
    if srcPort.type == "flow" then
        if srcPort.field == "children" then
            bridge.logNodeChange(srcNodeId, "children", srcNode.children or {})
            if srcNode.weights then
                bridge.logNodeChange(srcNodeId, "weights", srcNode.weights)
            end
        elseif srcPort.field then
            bridge.logNodeChange(srcNodeId, srcPort.field, srcNode[srcPort.field])
        end
    elseif dstPort and dstPort.field then
        bridge.logNodeChange(dstNodeId, dstPort.field, dstNode[dstPort.field])
    end
end

-- ============================================================================
-- 右键菜单 - 分类（自动从 NODE_TYPES 生成，新增节点自动出现）
-- ============================================================================

-- 分类显示顺序（不在此列表中的分类追加到末尾）
local MENU_CAT_ORDER = { "数据", "条件", "运算", "流程", "动作" }
-- 不显示在菜单中的分类（入口节点由系统自动创建）
local MENU_CAT_EXCLUDE = { ["入口"] = true }

local MENU_CATEGORIES  -- 延迟构建，首次打开菜单时生成

local function buildMenuCategories()
    if MENU_CATEGORIES then return end
    -- 按 category 聚合所有节点类型
    local catMap = {}  -- category_name -> { nodeType1, nodeType2, ... }
    for nodeType, def in pairs(SN.NODE_TYPES) do
        local cat = def.category
        if cat and not MENU_CAT_EXCLUDE[cat] then
            if not catMap[cat] then catMap[cat] = {} end
            catMap[cat][#catMap[cat] + 1] = nodeType
        end
    end
    -- 按预定义顺序构建
    MENU_CATEGORIES = {}
    local added = {}
    for _, name in ipairs(MENU_CAT_ORDER) do
        if catMap[name] then
            MENU_CATEGORIES[#MENU_CATEGORIES + 1] = { name = name, types = catMap[name] }
            added[name] = true
        end
    end
    -- 追加未在预定义顺序中的新分类
    for name, types in pairs(catMap) do
        if not added[name] then
            MENU_CATEGORIES[#MENU_CATEGORIES + 1] = { name = name, types = types }
        end
    end
end

local MENU_ITEM_H = 38
local MENU_TAB_H = 32
local MENU_W = 240
local MENU_TAB_PAD = 8  -- tab 区域上下内边距

function M.getMenuActualWidth()
    buildMenuCategories()
    local tabsTotalW = MENU_TAB_PAD
    for _, cat in ipairs(MENU_CATEGORIES) do
        tabsTotalW = tabsTotalW + #cat.name * 14 + 16 + 4
    end
    tabsTotalW = tabsTotalW + MENU_TAB_PAD
    return math.max(MENU_W, tabsTotalW)
end

function M.getMenuTotalHeight()
    buildMenuCategories()
    local catIdx = state.menuSelectedCat or 1
    local cat = MENU_CATEGORIES[catIdx]
    local itemCount = cat and #cat.types or 0
    -- tab行 + items
    return MENU_TAB_PAD + MENU_TAB_H + MENU_TAB_PAD + itemCount * MENU_ITEM_H + MENU_TAB_PAD
end

function M.handleContextMenuClick(mx, my)
    buildMenuCategories()
    local menuX = state.contextX
    local menuY = state.contextY

    -- 检查 tab 区域点击
    local tabY = menuY + MENU_TAB_PAD
    if my >= tabY and my <= tabY + MENU_TAB_H then
        local tabX = menuX + MENU_TAB_PAD
        for i, cat in ipairs(MENU_CATEGORIES) do
            local tabW = #cat.name * 14 + 16
            if mx >= tabX and mx <= tabX + tabW then
                state.menuSelectedCat = i
                return true, true  -- handled=true, keepOpen=true
            end
            tabX = tabX + tabW + 4
        end
    end

    -- 检查 item 区域点击
    local itemStartY = menuY + MENU_TAB_PAD + MENU_TAB_H + MENU_TAB_PAD
    local catIdx = state.menuSelectedCat or 1
    local cat = MENU_CATEGORIES[catIdx]
    local menuW = M.getMenuActualWidth()
    if cat then
        for idx, nodeType in ipairs(cat.types) do
            local itemY = itemStartY + (idx - 1) * MENU_ITEM_H
            if mx >= menuX and mx <= menuX + menuW and my >= itemY and my <= itemY + MENU_ITEM_H then
                local newNode = SN.Create(nodeType, { x = state.menuWorldX, y = state.menuWorldY })
                SN.AddNode(state.tree, newNode)
                state.selectedNode = newNode.id
                bridge.logNodeAdd(newNode)
                coreApi._buildInspector(newNode.id)
                return true
            end
        end
    end
    return false
end
function M.getNodeSummary(node)
    local t = node.type
    if t == "value" then return tostring(node.value or 0) end
    if t == "string" then
        local s = node.strValue or ""
        if #s > 12 then s = s:sub(1, 12) .. "…" end
        return '"' .. s .. '"'
    end
    if t == "param" then
        for _, p in ipairs(SN.RUNTIME_PARAMS) do
            if p.id == node.paramName then return "$" .. p.label end
        end
        return "$" .. (node.paramName or "?")
    end
    if t == "compare" then return node.op or ">" end
    if t == "math" then
        for _, o in ipairs(SN.MATH_OPS) do if o.id == node.op then return o.label end end
        return node.op or "+"
    end
    if t == "logic" then
        for _, o in ipairs(SN.LOGIC_OPS) do if o.id == node.op then return o.label end end
        return node.op or "and"
    end
    if t == "concat" then return "A .. B" end
    if t == "spawn" then
        for _, s in ipairs(SN.SPAWN_TYPES) do if s.id == node.spawnType then return s.label end end
        return node.spawnType or ""
    end
    if t == "play_fx" then
        for _, f in ipairs(SN.FX_TYPES) do if f.id == node.fxType then return f.label end end
        return node.fxType or ""
    end
    if t == "dialog" then
        local s = node.dialogText or ""
        if #s > 10 then s = s:sub(1, 10) .. "…" end
        return s
    end
    if t == "delay" then return string.format("%.1f秒", node.delaySeconds or 1) end
    if t == "repeat_n" then return string.format("%d次", node.repeatCount or 3) end
    if t == "win_level" then
        for _, w in ipairs(SN.WIN_TYPES) do if w.id == node.winType then return w.label end end
        return node.winType or ""
    end
    if t == "set_var" then
        for _, p in ipairs(SN.RUNTIME_PARAMS) do
            if p.id == node.varName then return p.label end
        end
        return node.varName or ""
    end
    if t == "damage" then
        local prefix = node.damageIsHeal and "+" or "-"
        return prefix .. tostring(node.damageAmount or 10) .. " HP"
    end
    if t == "move_obj" then
        local objId = node.targetObjIdx or 0
        if objId == 0 then return "未选择" end
        local EditorState = require("editor.EditorState")
        local edState = EditorState.state
        local chKey = edState.chapterIdx .. "_" .. edState.levelIdx
        local objects = edState.objects[chKey] or {}
        local ObjIdUtil = require("editor.ObjIdUtil")
        local obj = ObjIdUtil.FindByObjId(objects, objId)
        if obj then
            local name = obj.name or obj.type or "物件"
            if #name > 8 then name = name:sub(1, 8) .. "…" end
            return name
        end
        return "#" .. objId
    end
    if t == "camera_zoom" then
        local s = tostring(node.zoomScale or 1.0) .. "x"
        if node.zoomUsePan then
            s = s .. string.format(" →(%.0f,%.0f)", node.zoomCenterX or 15, node.zoomCenterY or 8.75)
        end
        return s
    end
    if t == "read_item" then
        for _, it in ipairs(SN.ITEM_TYPES) do if it.id == node.itemName then return "$" .. it.label end end
        return "$" .. (node.itemName or "?")
    end
    if t == "modify_item" then
        local opLabel = node.itemOp or "add"
        for _, o in ipairs(SN.ITEM_OPS) do if o.id == node.itemOp then opLabel = o.label; break end end
        local itemLabel = node.itemName or "?"
        for _, it in ipairs(SN.ITEM_TYPES) do if it.id == node.itemName then itemLabel = it.label; break end end
        return opLabel .. " " .. itemLabel
    end
    if t == "set_ability" then
        local abilLabel = node.abilityName or "?"
        for _, a in ipairs(SN.ABILITY_TYPES) do if a.id == node.abilityName then abilLabel = a.label; break end end
        return (node.abilityEnabled and "启用" or "禁用") .. " " .. abilLabel
    end
    if t == "destroy_self" then
        return "销毁自身"
    end
    return nil
end

function M.drawContextMenu(vg, colors)
    local COL_MENU_BG = colors.COL_MENU_BG
    local COL_MENU_HOVER = colors.COL_MENU_HOVER
    local COL_TEXT = colors.COL_TEXT
    local mx, my = state.contextX, state.contextY
    local totalH = M.getMenuTotalHeight()
    local menuW = M.getMenuActualWidth()
    local MENU_CATEGORIES = M.getMenuCategories()
    local MENU_TAB_PAD = M.MENU_TAB_PAD
    local MENU_TAB_H = M.MENU_TAB_H
    local MENU_ITEM_H = M.MENU_ITEM_H

    nvgBeginPath(vg)
    nvgRoundedRect(vg, mx + 2, my + 2, menuW, totalH, 8)
    nvgFillColor(vg, nvgRGBA(0, 0, 0, 100))
    nvgFill(vg)

    nvgBeginPath(vg)
    nvgRoundedRect(vg, mx, my, menuW, totalH, 8)
    nvgFillColor(vg, nvgRGBA(COL_MENU_BG[1], COL_MENU_BG[2], COL_MENU_BG[3], COL_MENU_BG[4]))
    nvgFill(vg)
    nvgStrokeColor(vg, nvgRGBA(70, 70, 85, 200))
    nvgStrokeWidth(vg, 1)
    nvgStroke(vg)

    local curMx = input.mousePosition.x
    local curMy = input.mousePosition.y
    nvgFontFace(vg, "sans")

    local tabX = mx + MENU_TAB_PAD
    local tabY = my + MENU_TAB_PAD
    local catIdx = state.menuSelectedCat or 1

    for i, cat in ipairs(MENU_CATEGORIES) do
        local tabW = #cat.name * 14 + 16
        local isActive = (i == catIdx)
        local isHovered = curMx >= tabX and curMx <= tabX + tabW and curMy >= tabY and curMy <= tabY + MENU_TAB_H

        nvgBeginPath(vg)
        nvgRoundedRect(vg, tabX, tabY, tabW, MENU_TAB_H, 5)
        if isActive then
            nvgFillColor(vg, nvgRGBA(80, 100, 160, 220))
        elseif isHovered then
            nvgFillColor(vg, nvgRGBA(60, 60, 90, 180))
        else
            nvgFillColor(vg, nvgRGBA(40, 40, 60, 150))
        end
        nvgFill(vg)

        nvgFontSize(vg, 13)
        nvgFillColor(vg, isActive and nvgRGBA(255, 255, 255, 240) or nvgRGBA(180, 180, 200, 200))
        nvgTextAlign(vg, NVG_ALIGN_CENTER + NVG_ALIGN_MIDDLE)
        nvgText(vg, tabX + tabW / 2, tabY + MENU_TAB_H / 2, cat.name)
        tabX = tabX + tabW + 4
    end

    local sepY = my + MENU_TAB_PAD + MENU_TAB_H + 4
    nvgBeginPath(vg)
    nvgMoveTo(vg, mx + 8, sepY)
    nvgLineTo(vg, mx + menuW - 8, sepY)
    nvgStrokeColor(vg, nvgRGBA(80, 80, 110, 150))
    nvgStrokeWidth(vg, 1)
    nvgStroke(vg)

    local itemStartY = my + MENU_TAB_PAD + MENU_TAB_H + MENU_TAB_PAD
    local cat = MENU_CATEGORIES[catIdx]
    if cat then
        for idx, nodeType in ipairs(cat.types) do
            local itemY = itemStartY + (idx - 1) * MENU_ITEM_H
            local hovered = curMx >= mx and curMx <= mx + menuW and curMy >= itemY and curMy <= itemY + MENU_ITEM_H

            if hovered then
                nvgBeginPath(vg)
                nvgRoundedRect(vg, mx + 4, itemY + 2, menuW - 8, MENU_ITEM_H - 4, 5)
                nvgFillColor(vg, nvgRGBA(COL_MENU_HOVER[1], COL_MENU_HOVER[2], COL_MENU_HOVER[3], COL_MENU_HOVER[4]))
                nvgFill(vg)
            end

            local nodeMeta = SN.NODE_TYPES[nodeType] or { label = "?", color = {128,128,128}, icon = "?" }
            nvgBeginPath(vg)
            nvgCircle(vg, mx + 22, itemY + MENU_ITEM_H / 2, 6)
            nvgFillColor(vg, nvgRGBA(nodeMeta.color[1], nodeMeta.color[2], nodeMeta.color[3], 220))
            nvgFill(vg)
            nvgFontSize(vg, 15)
            nvgFillColor(vg, nvgRGBA(COL_TEXT[1], COL_TEXT[2], COL_TEXT[3], COL_TEXT[4]))
            nvgTextAlign(vg, NVG_ALIGN_LEFT + NVG_ALIGN_MIDDLE)
            nvgText(vg, mx + 38, itemY + MENU_ITEM_H / 2, nodeMeta.label)
        end
    end
end

function M.getMenuCategories()
    buildMenuCategories()
    return MENU_CATEGORIES
end

M.MENU_TAB_PAD = 8
M.MENU_TAB_H = 32
M.MENU_ITEM_H = 38

return M
