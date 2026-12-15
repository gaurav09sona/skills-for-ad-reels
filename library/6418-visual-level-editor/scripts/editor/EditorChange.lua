-- ============================================================================
-- editor/EditorChange.lua
-- 编辑器变更统一入口（EventBus 单通道迁移）
--
-- record() — 调用方已直接修改 EditorState，仅追加事件日志（渐进迁移）
-- emit()   — 经 PatchCompiler + StateStore 完整落盘（新代码首选）
-- ============================================================================

local EventBus = require("editor.EventBus")

local M = {}

local DEFAULT_RESULT = { applied = 1, skipped = 0, errors = {} }

--- 记录已直接落盘的操作（替代 EventBus._appendLog）
---@param event table
function M.record(event)
    EventBus.Record(event, DEFAULT_RESULT, nil)
end

--- 经 EventBus 完整管线应用变更
---@param event table
---@return table|nil
function M.emit(event)
    return EventBus.Emit(event)
end

--- 批量应用变更（单次 Undo 快照）
---@param events table[]
---@return table|nil
function M.emitBatch(events)
    return EventBus.EmitBatch(events)
end

return M
