-- ============================================================================
-- editor/EventFixer.lua
-- Normalizes legacy editor log entries into explicit event records.
-- ============================================================================

local M = {}

local function deepCopy(value)
    if type(value) ~= "table" then return value end
    local copy = {}
    for k, v in pairs(value) do
        copy[k] = deepCopy(v)
    end
    return copy
end

function M.GetEntryEvent(entry)
    if entry and entry.event then
        return entry.event
    end
    return entry
end

--- EventBus log entry is active and has a recordable event payload.
---@param entry table|nil
---@return boolean
function M.IsActiveLogEntry(entry)
    if type(entry) ~= "table" then return false end
    local state = entry.state or entry._state
    if state and state ~= "active" then return false end
    local event = M.GetEntryEvent(entry)
    if type(event) ~= "table" then return false end
    if event.type == "batch" then return false end
    return event.type ~= nil and event.type ~= ""
end

function M.NormalizeEntry(entry, index)
    local source = M.GetEntryEvent(entry)
    local event = deepCopy(source or {})

    if not event.type or event.type == "" then
        event.type = "unknown_event"
        event._fixed = true
    end

    event._eventId = event._eventId or event._patchId or (entry and entry.eventId) or (entry and entry.patchId) or index
    event._generation = event._generation or (entry and entry.undoGeneration) or 0
    event._state = event._state or (entry and entry.state) or "active"
    event._source = event._source or ((entry and entry.event) and "event_log" or "direct_event")
    if entry and entry.error then
        event._logError = entry.error
    end

    return event
end

function M.NormalizeEntries(entries)
    local result = {}
    for i, entry in ipairs(entries or {}) do
        result[#result + 1] = M.NormalizeEntry(entry, i)
    end
    return result
end

--- Filter EventBus log entries and normalize to pipeline events.
--- Skips revoked/synced/error rows and batch markers.
---@param entries table[]
---@return table[] events
function M.PrepareLogEntries(entries)
    local result = {}
    for i, entry in ipairs(entries or {}) do
        if M.IsActiveLogEntry(entry) then
            result[#result + 1] = M.NormalizeEntry(entry, i)
        end
    end
    return result
end

--- Auto-detect EventBus log rows vs direct event tables.
---@param entries table[]
---@return table[] events
function M.ResolveEvents(entries)
    if not entries or #entries == 0 then return {} end
    local first = entries[1]
    if type(first) == "table" and (first.event or first.patchId or first.eventId) then
        return M.PrepareLogEntries(entries)
    end
    return M.NormalizeEntries(entries)
end

return M
