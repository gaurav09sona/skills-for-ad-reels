local M = {}

function M.Handle(context)
    local dt = context.dt
    local levelEditor = context.levelEditor
    local NodeCanvas = context.NodeCanvas

    -- 每帧清除"刚退出预览"标志
    levelEditor.justStoppedPreview = false
    -- 延迟清除"刚完成画布平移"标志（给 onClick 回调一帧时间读取）
    if levelEditor.justPannedClear then
        levelEditor.justPanned = false
        levelEditor.justPannedClear = false
    end
    if levelEditor.justPanned then
        levelEditor.justPannedClear = true
    end
    -- 预览模式下编辑器不可见时跳过键盘/鼠标处理
    if levelEditor.previewActive and levelEditor.uiRoot and not levelEditor.uiRoot:IsVisible() then
        return true
    end

    -- NodeCanvas 打开时，优先处理其输入并跳过编辑器其他输入
    if NodeCanvas.IsActive() then
        -- 确保编辑器 UI 面板被隐藏（避免遮挡画布）
        if levelEditor.uiRoot and levelEditor.uiRoot:IsVisible() then
            levelEditor.uiRoot:SetVisible(false)
        end
        NodeCanvas.HandleInput(dt)
        return true
    else
        -- NodeCanvas 关闭后恢复编辑器 UI 面板显示
        if levelEditor.uiRoot and not levelEditor.uiRoot:IsVisible() and not levelEditor.previewActive then
            levelEditor.uiRoot:SetVisible(true)
        end
    end

    return false
end

return M
