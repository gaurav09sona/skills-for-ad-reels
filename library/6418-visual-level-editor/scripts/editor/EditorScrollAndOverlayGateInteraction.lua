local M = {}

function M.Handle(context)
    local levelEditor = context.levelEditor

    -- 延迟恢复滚动位置（等布局完成后）
    if levelEditor.scrollRestoreFrames_ and levelEditor.scrollRestoreFrames_ > 0 then
        levelEditor.scrollRestoreFrames_ = levelEditor.scrollRestoreFrames_ - 1
        if levelEditor.pendingScrollY_ and levelEditor.pendingScrollY_ > 0 then
            local pp = levelEditor.uiRoot and levelEditor.uiRoot:FindById("editor_props")
            if pp and pp.SetScrollDirect then
                pp:SetScrollDirect(0, levelEditor.pendingScrollY_)
            end
        end
        if levelEditor.scrollRestoreFrames_ <= 0 then
            levelEditor.pendingScrollY_ = nil
            levelEditor.scrollRestoreFrames_ = nil
        end
    end

    -- 导出面板打开时跳过画布交互（避免点击按钮同帧触发 BuildLevelEditorUI 销毁面板）
    if levelEditor.uiRoot and levelEditor.uiRoot:FindById("terrain_export_overlay") then
        return true
    end

    return false
end

return M
