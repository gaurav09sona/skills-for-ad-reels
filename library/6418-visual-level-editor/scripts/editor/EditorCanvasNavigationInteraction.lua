local M = {}

function M.Handle(context)
    local dt = context.dt
    local levelEditor = context.levelEditor
    local input = context.input
    local graphics = context.graphics
    local UI = context.UI
    local rebuild = context.rebuild

    -- WASD 键盘平移画布（TextField 聚焦时不触发）
    local focusedWidget = UI.GetFocus()
    local isTextInput = focusedWidget and focusedWidget.OnTextInput and focusedWidget.state and focusedWidget.state.focused
    if not isTextInput then
        local panSpeed = 300 * dt  -- 像素/秒
        local panChanged = false
        if input:GetKeyDown(KEY_W) then
            levelEditor.canvasPanY = (levelEditor.canvasPanY or 0) + panSpeed
            panChanged = true
        end
        if input:GetKeyDown(KEY_S) then
            levelEditor.canvasPanY = (levelEditor.canvasPanY or 0) - panSpeed
            panChanged = true
        end
        if input:GetKeyDown(KEY_A) then
            levelEditor.canvasPanX = (levelEditor.canvasPanX or 0) + panSpeed
            panChanged = true
        end
        if input:GetKeyDown(KEY_D) then
            levelEditor.canvasPanX = (levelEditor.canvasPanX or 0) - panSpeed
            panChanged = true
        end
        if panChanged and levelEditor.uiRoot then
            local contentPanel = levelEditor.uiRoot:FindById("canvas_content")
            if contentPanel then
                contentPanel:SetStyle({ left = levelEditor.canvasPanX, top = levelEditor.canvasPanY })
            end
        end
    end

    -- 鼠标滚轮缩放画布（无文本聚焦 + 鼠标不在inspector面板上）
    local dprZ = graphics:GetDPR()
    local mouseXLogical = input.mousePosition.x / dprZ
    local mouseYLogical = input.mousePosition.y / dprZ
    local screenWLogical = graphics:GetWidth() / dprZ
    local screenHLogical = graphics:GetHeight() / dprZ
    local rightPanelW = 280
    local marginZ = levelEditor.margin or 8
    local mouseOverInspector = mouseXLogical > (screenWLogical - rightPanelW - marginZ)
    -- AI 同步浮层是绝对定位在画布上方的交互区；鼠标落在该区域时应屏蔽画布交互抢焦点
    local mouseOverAISync = false
    if levelEditor.aiSyncPanelOpen or levelEditor.pendingPatchPreview then
        local aiTop = 56
        local aiRight = 292
        local aiWidth = 340
        local aiHeight = math.min(520, math.max(0, screenHLogical - aiTop - 8))
        local aiLeft = screenWLogical - aiRight - aiWidth
        local aiBottom = aiTop + aiHeight
        mouseOverAISync = (mouseXLogical >= aiLeft and mouseXLogical <= (aiLeft + aiWidth) and mouseYLogical >= aiTop and mouseYLogical <= aiBottom)
    end
    -- JSON 导入浮层
    local mouseOverJsonImport = false
    if levelEditor.jsonImportPanelOpen then
        local jiTop = 56
        local jiRight = 10
        local jiWidth = 380
        local jiHeight = math.min(480, math.max(0, screenHLogical - jiTop - 8))
        local jiLeft = screenWLogical - jiRight - jiWidth
        local jiBottom = jiTop + jiHeight
        mouseOverJsonImport = (mouseXLogical >= jiLeft and mouseXLogical <= (jiLeft + jiWidth) and mouseYLogical >= jiTop and mouseYLogical <= jiBottom)
    end
    -- 编辑器指南浮层：鼠标在指南上时滚轮应滚动指南，不穿透缩放画布
    local mouseOverGuide = false
    if levelEditor.guidePanelOpen then
        local guideTop = 108
        local guideLeft = 14
        local guideWidth = 460
        local guideHeight = math.min(560, math.max(0, screenHLogical - guideTop - 8))
        local guideBottom = guideTop + guideHeight
        local overPanel = (mouseXLogical >= guideLeft and mouseXLogical <= (guideLeft + guideWidth) and mouseYLogical >= guideTop and mouseYLogical <= guideBottom)
        local btnTop = 68
        local btnLeft = 18
        local btnWidth = 72
        local btnHeight = 38
        local overButton = (mouseXLogical >= btnLeft and mouseXLogical <= (btnLeft + btnWidth) and mouseYLogical >= btnTop and mouseYLogical <= (btnTop + btnHeight))
        mouseOverGuide = overPanel or overButton
    end
    if not isTextInput and not mouseOverInspector and not mouseOverAISync and not mouseOverJsonImport and not mouseOverGuide then
        local wheel = input.mouseMoveWheel
        if wheel ~= 0 then
            local oldZoom = levelEditor.canvasZoom or 1.0
            local newZoom = oldZoom * (1.0005 ^ wheel)
            newZoom = math.max(0.3, math.min(3.0, newZoom))
            -- 以鼠标位置为中心缩放（调整 pan 使鼠标指向的世界点不变）
            local dpr2 = graphics:GetDPR()
            local mxz = input.mousePosition.x / dpr2
            local myz = input.mousePosition.y / dpr2
            local canvasOffXz = levelEditor.margin or 8
            local canvasOffYz = (levelEditor.toolbarH or 50) + (levelEditor.margin or 8)
            local localMX = mxz - canvasOffXz
            local localMY = myz - canvasOffYz
            local ratio = newZoom / oldZoom
            local panX = levelEditor.canvasPanX or 0
            local panY = levelEditor.canvasPanY or 0
            levelEditor.canvasPanX = localMX - (localMX - panX) * ratio
            levelEditor.canvasPanY = localMY - (localMY - panY) * ratio
            levelEditor.canvasZoom = newZoom
            -- 实时重建 UI（网格线、背景图层等跟随缩放更新）
            rebuild()
        end
    end

    return mouseOverAISync
end

return M
