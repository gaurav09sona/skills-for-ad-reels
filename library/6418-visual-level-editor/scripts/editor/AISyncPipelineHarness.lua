-- ============================================================================
-- editor/AISyncPipelineHarness.lua
-- Offline checks for Event → Intent → Patch → Replay pipeline stages.
-- ============================================================================

local EventFixer = require("editor.EventFixer")
local IntentClassifier = require("editor.IntentClassifier")
local IntentMerger = require("editor.IntentMerger")
local PatchGenerator = require("editor.PatchGenerator")
local PatchMerger = require("editor.PatchMerger")
local PatchPreview = require("editor.PatchPreview")
local ReplayEngine = require("editor.ReplayEngine")

local M = {}

local function sampleLogEntries()
    return {
        {
            patchId = 1,
            eventId = 1,
            state = "active",
            undoGeneration = 0,
            event = { type = "obj_add", objId = 10, data = { objId = 10, type = "platform", x = 1, y = 2, w = 3, h = 1 } },
        },
        {
            patchId = 2,
            eventId = 2,
            state = "active",
            undoGeneration = 0,
            event = { type = "obj_move", objId = 10, x = 4, y = 5, oldX = 1, oldY = 2 },
        },
        {
            patchId = 3,
            eventId = 3,
            state = "revoked",
            undoGeneration = 1,
            event = { type = "obj_delete", objId = 10 },
        },
    }
end

function M.RunSelfTest()
    local report = { passed = 0, failed = 0, checks = {} }

    local function check(name, ok, detail)
        report.checks[#report.checks + 1] = { name = name, ok = ok, detail = detail or "" }
        if ok then
            report.passed = report.passed + 1
        else
            report.failed = report.failed + 1
        end
    end

    local logEntries = sampleLogEntries()
    local events = EventFixer.PrepareLogEntries(logEntries)
    check("EventFixer skips revoked entries", #events == 2, "events=" .. tostring(#events))

    local pipeline = ReplayEngine.BuildPipeline(logEntries)
    check("ReplayEngine builds pipeline", pipeline and #pipeline.events == 2, "events=" .. tostring(pipeline and #pipeline.events))
    check("IntentMerger coalesces move", pipeline and #pipeline.mergedIntents == 2,
        "mergedIntents=" .. tostring(pipeline and #pipeline.mergedIntents))

    local moveIntent = nil
    for _, intent in ipairs(pipeline.mergedIntents or {}) do
        if intent.intent_type == "TRANSFORM_OBJECT" then
            moveIntent = intent
            break
        end
    end
    check("Transform intent preserved", moveIntent ~= nil and moveIntent.params.x == 4, "x=" .. tostring(moveIntent and moveIntent.params.x))

    local patches = PatchGenerator.GenerateMany(pipeline.mergedIntents)
    local mergedPatches = PatchMerger.Merge(patches)
    check("PatchGenerator emits patches", #patches >= 2, "patches=" .. tostring(#patches))
    check("PatchMerger compacts replace paths", #mergedPatches <= #patches, "merged=" .. tostring(#mergedPatches))

    local intents = IntentClassifier.ClassifyMany(events)
    check("IntentClassifier classifies obj_add", intents[1] and intents[1].intent_type == "CREATE_OBJECT",
        tostring(intents[1] and intents[1].intent_type))

    local mockEditor = {
        objects = {
            ["1_1"] = {
                { objId = 10, type = "platform", name = "p10", x = 4, y = 5, w = 3, h = 1 },
            },
        },
    }
    local diffPreview = PatchPreview.BuildFromIntents(mockEditor, "1_1", pipeline.mergedIntents)
    local hasMoveX, hasMoveY = false, false
    for _, change in ipairs(diffPreview.changes or {}) do
        if change.field == "x" and change.oldValue == 1 and change.newValue == 4 then hasMoveX = true end
        if change.field == "y" and change.oldValue == 2 and change.newValue == 5 then hasMoveY = true end
    end
    check("PatchPreview shows drag diff with old coords", hasMoveX and hasMoveY,
        "x=" .. tostring(hasMoveX) .. " y=" .. tostring(hasMoveY))

    report.ok = report.failed == 0
    return report
end

function M.PrintSelfTest()
    local report = M.RunSelfTest()
    print("[AISyncPipelineHarness] passed=" .. report.passed .. " failed=" .. report.failed)
    for _, item in ipairs(report.checks) do
        local mark = item.ok and "OK" or "FAIL"
        print("  [" .. mark .. "] " .. item.name .. (item.detail ~= "" and (" (" .. item.detail .. ")") or ""))
    end
    return report
end

return M
