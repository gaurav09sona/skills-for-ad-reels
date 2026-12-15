-- ============================================================================
-- dialog/DialogManager.lua - 对话框管理器（单例）
-- 职责：互斥控制 + 队列排队 + 阻塞节点流 + 计时/点击关闭
-- 保证屏幕上同时只存在一个对话框，后续请求排队等待
-- ============================================================================

local DialogConfig = require("dialog.DialogConfig")
local DialogView = require("dialog.DialogView")

local M = {}

--- 当前活跃对话（nil = 无对话显示）
---@type table|nil
M.active = nil

--- 等待队列（当前对话未结束时，新请求入队）
---@type table[]
M._queue = {}

--- 显示对话框（若已有对话显示则入队等待）
---@param nodeData table  节点原始数据
---@param onDismiss function|nil  关闭时回调（恢复节点流）
function M.Show(nodeData, onDismiss)
    -- 已有对话激活：入队等待，不打断当前对话
    if M.active then
        table.insert(M._queue, { nodeData = nodeData, onDismiss = onDismiss })
        print("[DIALOG] Queued (queue size: " .. #M._queue .. ")")
        return
    end
    -- 直接显示
    local config = DialogConfig.FromNode(nodeData)
    M.active = {
        config = config,
        elapsed = 0,
        onDismiss = onDismiss,
    }
    DialogView.Show(config)
    print("[DIALOG] Show: " .. (config.nameplateText or "") .. " - " .. (config.dialogText or ""))
end

--- 每帧更新（计时关闭）
---@param dt number
function M.Update(dt)
    if not M.active then return end
    local a = M.active
    a.elapsed = a.elapsed + dt
    -- 驱动 UI 视图（文本动画 / effects / 提示闪烁）
    DialogView.Update(dt, a.config, a.elapsed)
    if a.config.durationMode == "timed" then
        if a.elapsed >= a.config.duration then
            M.Dismiss()
        end
    end
    -- "click" 模式不自动关闭，等 HandleClick
end

--- 处理鼠标点击（两阶段：动画未完 → 跳过动画；动画已完 → 关闭）
---@return boolean consumed 是否消费了点击事件
function M.HandleClick()
    if not M.active then return false end
    local a = M.active
    -- 检查文本动画是否已播放完毕
    if not DialogView.IsTextAnimComplete(a.config, a.elapsed) then
        -- 第一次点击：跳过动画，立即显示完整文字
        DialogView.SkipTextAnim(a.config)
        -- 将 elapsed 设为足够大的值，使后续 Update 不再驱动动画
        a.elapsed = 9999
        return true
    end
    -- 动画已完毕：关闭对话框
    M.Dismiss()
    return true
end

--- 关闭当前对话框，触发回调恢复节点流
function M.Dismiss()
    if not M.active then return end
    local cb = M.active.onDismiss
    M.active = nil
    DialogView.Hide()
    print("[DIALOG] Dismiss")
    -- 执行当前对话的 onDismiss 回调（可能触发后续节点链的 Show 调用）
    if cb then cb() end
    -- 回调执行完毕后，若仍无活跃对话且队列有等待项，取出下一个显示
    if not M.active and #M._queue > 0 then
        local next = table.remove(M._queue, 1)
        M.Show(next.nodeData, next.onDismiss)
    end
end

--- 是否正在显示对话框（用于判断阻塞）
---@return boolean
function M.IsBlocking()
    return M.active ~= nil
end

--- 当前对话是否锁定角色移动/操作
---@return boolean
function M.ShouldLockMovement()
    return M.active ~= nil and M.active.config ~= nil and M.active.config.disableMove == true
end

--- 重置（预览开始/结束时调用）
function M.Reset()
    M.active = nil
    M._queue = {}
    DialogView.Hide()
end

return M
