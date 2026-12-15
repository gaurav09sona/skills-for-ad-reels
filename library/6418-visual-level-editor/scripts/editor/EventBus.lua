-- ============================================================================
-- editor/EventBus.lua — 编辑器事件总线 (Append-Only Event Log)
-- 职责: 收集编辑器 UI 操作事件，维护不可变事件日志
-- 核心原则:
--   1. Patch 与 Undo 生命周期绑定：Undo 会 revoke 对应 patch
--   2. Append-only 模型：永不覆盖/删除历史
--   3. 导出只输出 active patches，不改变 buffer 状态
-- ============================================================================

local M = {}

-- ============================================================================
-- 内部状态 (Append-Only Log)
-- ============================================================================
local patchLog_ = {}        -- append-only: { {patchId, event, state, undoGeneration, time}, ... }
local nextPatchId_ = 1      -- 自增 patch ID
local nextEventId_ = 1      -- event-layer stable ID
local undoGeneration_ = 0   -- 当前 undo 世代（每次 PushUndoState 递增）
local listeners_ = {}       -- { [eventType] = { callback, ... }, ... }
local enabled_ = true       -- 全局开关
local lastExportGen_ = 0    -- 上次导出时的 generation（用于增量导出）
local pushUndoCallback_ = nil

-- ============================================================================
-- Undo 绑定 API（由 TitleMenu.PushUndoState / UndoLevelEditor 调用）
-- ============================================================================

--- 注入 Undo 快照回调，避免 EventBus → TitleMenu 硬依赖
---@param fn function|nil
function M.SetPushUndoCallback(fn)
    pushUndoCallback_ = fn
end

local function invokePushUndo()
    if pushUndoCallback_ then
        pushUndoCallback_()
    end
end

--- 通知 EventBus：即将创建新的 undo 快照
--- 在 PushUndoState 之后调用，后续的 patch 属于新 generation
function M.NotifyUndoPush()
    undoGeneration_ = undoGeneration_ + 1
end

--- 通知 EventBus：执行了一次 Undo
--- 撤回最近一个 generation 中所有 active patches → 标记为 revoked
function M.NotifyUndo()
    if undoGeneration_ <= 0 then return end
    local targetGen = undoGeneration_
    -- 从后往前找属于 targetGen 的 active patches，标记为 revoked
    local revokedCount = 0
    for i = #patchLog_, 1, -1 do
        local entry = patchLog_[i]
        if entry.undoGeneration == targetGen and entry.state == "active" then
            entry.state = "revoked"
            revokedCount = revokedCount + 1
        elseif entry.undoGeneration < targetGen then
            break  -- 已经超过目标 generation，停止
        end
    end
    undoGeneration_ = undoGeneration_ - 1
    if revokedCount > 0 then
        print("[EventBus] Undo revoked " .. revokedCount .. " patches (gen=" .. targetGen .. ")")
    end
end

-- ============================================================================
-- 公开 API
-- ============================================================================

local function appendEventLog(event, result, err)
    if event and not event._eventId then
        event._eventId = nextEventId_
        nextEventId_ = nextEventId_ + 1
    end
    if not err and event and event.type and event.type ~= "batch" then
        local ok, PatchCompiler = pcall(require, "editor.PatchCompiler")
        if ok and PatchCompiler then
            local ops, compileErr = PatchCompiler.Compile(event)
            if not ops then
                err = compileErr or "compile failed"
                result = nil
                print("[EventBus] Invalid event '" .. tostring(event.type) .. "': " .. err)
            end
        end
    end
    local entry = {
        patchId = nextPatchId_,
        eventId = event and event._eventId or nextEventId_,
        kind = "event",
        event = event,
        state = (err and "error") or "active",
        undoGeneration = undoGeneration_,
        result = result,
        error = err,
        time = os.clock(),
    }
    if not event then
        nextEventId_ = nextEventId_ + 1
    end
    nextPatchId_ = nextPatchId_ + 1
    patchLog_[#patchLog_ + 1] = entry
end

--- 记录事件到日志（append-only，不修改数据——渐进迁移模式）
--- 当前系统中数据已由调用方直接修改，此处仅记录事件以供 AI 同步导出
---@param event table { type: string, ... }
---@param result table|nil 应用结果
---@param err string|nil 错误信息
function M.Record(event, result, err)
    appendEventLog(event, result, err)
end

--- 兼容旧名称：请改用 EditorChange.record() 或 EventBus.Record()
---@deprecated
function M._appendLog(event, result, err)
    M.Record(event, result, err)
end

--- 发射事件：编译为 Patch 并应用（完整 EventBus 流程入口）
---@param event table { type: string, ... }
---@return table|nil result
function M.Emit(event)
    if not enabled_ then return nil end
    if not event or not event.type then
        print("[EventBus] ERROR: event missing 'type' field")
        return nil
    end

    local PatchCompiler = require("editor.PatchCompiler")
    local ops, err = PatchCompiler.Compile(event)
    if not ops then
        print("[EventBus] Compile failed for '" .. event.type .. "': " .. (err or "unknown"))
        M.Record(event, nil, err)
        return nil
    end
    if #ops == 0 then
        return { applied = 0, skipped = 0, errors = {} }
    end

    local StateStore = require("editor.StateStore")
    local EditorState = require("editor.EditorState")
    local levelEditor = EditorState.state
    local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx

    local result = StateStore.ApplyPatch(levelEditor, key, ops, function()
        invokePushUndo()
    end)

    M.Record(event, result, nil)
    M._notify(event, result)
    return result
end

--- 批量发射
---@param events table[]
---@return table result
function M.EmitBatch(events)
    if not enabled_ or not events or #events == 0 then return nil end

    local PatchCompiler = require("editor.PatchCompiler")
    local allOps = {}
    for _, event in ipairs(events) do
        if event and event.type then
            local ops = PatchCompiler.Compile(event)
            if ops then
                for _, op in ipairs(ops) do allOps[#allOps + 1] = op end
            end
        end
    end
    if #allOps == 0 then return { applied = 0, skipped = 0, errors = {} } end

    local StateStore = require("editor.StateStore")
    local EditorState = require("editor.EditorState")
    local levelEditor = EditorState.state
    local key = levelEditor.chapterIdx .. "_" .. levelEditor.levelIdx

    local result = StateStore.ApplyPatch(levelEditor, key, allOps, function()
        invokePushUndo()
    end)

    M.Record({ type = "batch", count = #events }, result, nil)
    return result
end

--- 获取所有 active patches（供导出）
---@return table[] activePatches
function M.GetActivePatches()
    local result = {}
    for _, entry in ipairs(patchLog_) do
        if entry.state == "active" then
            result[#result + 1] = entry
        end
    end
    return result
end

--- 获取所有 active events（新架构命名；兼容旧 GetActivePatches）
---@return table[] activeEvents
function M.GetActiveEvents()
    return M.GetActivePatches()
end

--- 获取 active event 数量（供 UI 按钮显示）
---@return number count
function M.GetActiveEventCount()
    local count = 0
    for _, entry in ipairs(patchLog_) do
        if entry.state == "active" then count = count + 1 end
    end
    return count
end

--- 兼容旧名称：新代码请使用 GetActiveEventCount()
---@return number count
function M.GetActivePatchCount()
    return M.GetActiveEventCount()
end

--- 获取完整日志（供调试/LLM 查看操作上下文）
---@param count number|nil 返回最近 N 条（nil=全部）
---@return table[] log
function M.GetLog(count)
    if not count then return patchLog_ end
    local start = math.max(1, #patchLog_ - count + 1)
    local result = {}
    for i = start, #patchLog_ do
        result[#result + 1] = patchLog_[i]
    end
    return result
end

--- 标记所有 active patches 为已同步（导出后调用）
--- 不删除日志，只标记 state = "synced"（从 active 变为 synced）
---@param levelKey string|nil 关卡 key（传入时删除持久化文件）
function M.MarkSynced(levelKey)
    for _, entry in ipairs(patchLog_) do
        if entry.state == "active" then
            entry.state = "synced"
        end
    end
    -- 已全部同步，删除持久化文件
    if levelKey then
        M.DeletePersisted(levelKey)
    end
end

--- 兼容新架构命名：标记 active events 已同步
---@param levelKey string|nil
function M.MarkEventsSynced(levelKey)
    M.MarkSynced(levelKey)
end

--- 持久化 active patches 到文件（退出编辑器时调用）
---@param levelKey string 关卡标识如 "1_1"
function M.Persist(levelKey)
    local active = M.GetActivePatches()
    if #active == 0 then
        -- 无 active patch，删除旧文件（如果有）
        M.DeletePersisted(levelKey)
        return
    end
    -- 序列化 active patches
    local patches = {}
    for _, entry in ipairs(active) do
        local ev = entry.event
        if ev then
            local patch = { _patchId = entry.patchId, _eventId = entry.eventId, _gen = entry.undoGeneration }
            for k, v in pairs(ev) do patch[k] = v end
            patches[#patches + 1] = patch
        end
    end
    local data = {
        version = 2,
        levelKey = levelKey,
        patchCount = #patches,
        nextPatchId = nextPatchId_,
        nextEventId = nextEventId_,
        undoGeneration = undoGeneration_,
        patches = patches,
    }
    local json = cjson.encode(data)
    fileSystem:CreateDir("levels")
    local filePath = "levels/" .. levelKey .. "_patches.json"
    local file = File(filePath, FILE_WRITE)
    if file:IsOpen() then
        file:WriteString(json)
        file:Close()
        print("[EventBus] Persisted " .. #patches .. " active patches to " .. filePath)
    end
end

--- 从持久化文件恢复 patches（进入编辑器时调用）
---@param levelKey string
---@return boolean restored 是否成功恢复
function M.Restore(levelKey)
    local filePath = "levels/" .. levelKey .. "_patches.json"
    local jsonStr = nil
    if fileSystem:FileExists(filePath) then
        local f = File(filePath, FILE_READ)
        if f and f:IsOpen() then
            jsonStr = f:ReadString()
            f:Close()
        end
    end
    if not jsonStr or jsonStr == "" then return false end

    local ok, data = pcall(cjson.decode, jsonStr)
    if not ok or type(data) ~= "table" then return false end
    if data.levelKey ~= levelKey then return false end

    -- 恢复状态
    local patches = data.patches or {}
    patchLog_ = {}
    for _, patch in ipairs(patches) do
        local pId = patch._patchId or nextPatchId_
        local eId = patch._eventId or pId
        local gen = patch._gen or 0
        -- 去除内部字段，还原事件
        local ev = {}
        for k, v in pairs(patch) do
            if k ~= "_patchId" and k ~= "_eventId" and k ~= "_gen" then
                ev[k] = v
            end
        end
        ev._eventId = eId
        patchLog_[#patchLog_ + 1] = {
            patchId = pId,
            eventId = eId,
            kind = "event",
            event = ev,
            state = "active",
            undoGeneration = gen,
            result = { applied = 1, skipped = 0, errors = {} },
            time = os.clock(),
        }
    end
    nextPatchId_ = data.nextPatchId or (#patchLog_ + 1)
    nextEventId_ = data.nextEventId or nextPatchId_
    undoGeneration_ = data.undoGeneration or 0
    print("[EventBus] Restored " .. #patchLog_ .. " patches from " .. filePath)
    return true
end

--- 删除持久化文件
---@param levelKey string
function M.DeletePersisted(levelKey)
    local filePath = "levels/" .. levelKey .. "_patches.json"
    if fileSystem:FileExists(filePath) then
        fileSystem:Delete(filePath)
        print("[EventBus] Deleted persisted patches: " .. filePath)
    end
end

--- 重置日志（仅在关卡切换时调用，切换前应先 Persist）
function M.Reset()
    patchLog_ = {}
    nextPatchId_ = 1
    nextEventId_ = 1
    undoGeneration_ = 0
    lastExportGen_ = 0
end

--- 暂停/恢复事件流
function M.Pause() enabled_ = false end
function M.Resume() enabled_ = true end

--- 注册事件监听器
---@param eventType string 事件类型（"*" 表示监听所有）
---@param callback function(event, result)
function M.On(eventType, callback)
    if not listeners_[eventType] then listeners_[eventType] = {} end
    table.insert(listeners_[eventType], callback)
end

function M.OffAll() listeners_ = {} end

-- ============================================================================
-- 内部方法
-- ============================================================================

function M._notify(event, result)
    local typedListeners = listeners_[event.type]
    if typedListeners then
        for _, cb in ipairs(typedListeners) do cb(event, result) end
    end
    local allListeners = listeners_["*"]
    if allListeners then
        for _, cb in ipairs(allListeners) do cb(event, result) end
    end
end

return M
