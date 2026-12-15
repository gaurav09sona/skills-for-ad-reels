-- ============================================================================
-- editor/AISyncPanel.lua
-- AI sync import/preview panel for the level editor.
-- ============================================================================
local UI = require("urhox-libs/UI")
local Host = require("editor-host.EditorHost")

local M = {}
local function shortText(text, maxLen)
    text = tostring(text or "")
    maxLen = maxLen or 80
    if #text <= maxLen then return text end
    return text:sub(1, maxLen) .. "..."
end

local function joinErrors(errors)
    if not errors or #errors == 0 then return "" end
    local parts = {}
    for i = 1, math.min(#errors, 3) do
        parts[#parts + 1] = tostring(errors[i])
    end
    if #errors > 3 then
        parts[#parts + 1] = "..."
    end
    return table.concat(parts, "\n")
end

function M.Build(panel, context)
    local levelEditor = context.levelEditor
    local rebuild = context.rebuild or function() end

    if not levelEditor.aiSyncPanelOpen and not levelEditor.pendingPatchPreview then
        return
    end

    panel:AddChild(UI.Panel { width = "100%", height = 1, backgroundColor = {90,70,40,130}, marginBottom = 6 })
    panel:AddChild(UI.Panel {
        flexDirection = "row", alignItems = "center", justifyContent = "space-between", width = "100%", marginBottom = 2,
        children = {
            UI.Label {
                text = "AI 同步应用", fontSize = 14, fontColor = {255, 210, 140, 255},
            },
            UI.Button {
                text = "清空", fontSize = 10,
                paddingLeft = 6, paddingRight = 6, paddingTop = 3, paddingBottom = 3,
                backgroundColor = {80, 50, 50, 220}, borderRadius = 4,
                fontColor = {255, 180, 180, 255},
                onClick = function()
                    levelEditor.pendingPatchPreview = nil
                    levelEditor.aiSyncImportText = ""
                    levelEditor.aiSyncStatus = ""
                    rebuild()
                end,
            },
            UI.Button {
                text = "导出Diff", fontSize = 10,
                paddingLeft = 6, paddingRight = 6, paddingTop = 3, paddingBottom = 3,
                backgroundColor = {100, 80, 40, 220}, borderRadius = 4,
                fontColor = {255, 220, 150, 255},
                onClick = function()
                    local pending = levelEditor.pendingPatchPreview
                    if not pending or not pending.preview then
                        levelEditor.aiSyncStatus = "无 Diff 可导出（请先生成预览）"
                        rebuild()
                        return
                    end
                    local preview = pending.preview
                    local PatchPreview = require("editor.PatchPreview")
                    local diffText = PatchPreview.FormatText(preview)
                    ui.useSystemClipboard = true
                    ui.clipboardText = diffText
                    print("===DIFF_PREVIEW_START===")
                    print(diffText)
                    print("===DIFF_PREVIEW_END===")
                    levelEditor.aiSyncStatus = "Diff 已导出"
                    rebuild()
                end,
            },
        },
    })

    local pending = levelEditor.pendingPatchPreview
    if pending and pending.preview then
        local preview = pending.preview
        panel:AddChild(UI.Panel {
            width = "100%", padding = 8,
            backgroundColor = {45, 35, 20, 230}, borderRadius = 6,
            borderWidth = 1, borderColor = {220, 150, 70, 160},
            flexDirection = "column", gap = 5,
            children = {
                UI.Label {
                    text = "Diff 预览 #" .. tostring(preview.previewId or pending.previewId),
                    fontSize = 11, fontColor = {255, 230, 180, 255},
                },
                UI.Label {
                    text = "变更 " .. tostring(preview.changeCount or 0) .. " 项 / Patch " .. tostring(preview.opCount or 0) .. " 条",
                    fontSize = 10, fontColor = {220, 200, 160, 230},
                },
            },
        })

        local changes = preview.changes or {}
        for i = 1, #changes do
            local change = changes[i]
            panel:AddChild(UI.Label {
                text = tostring(i) .. ". " .. shortText(change.summary, 92),
                fontSize = 9, fontColor = {220, 220, 190, 230},
            })
        end
    else
        panel:AddChild(UI.Label {
            text = "粘贴 AI Sync JSON 后点击生成预览查看 Diff。",
            fontSize = 9, fontColor = {180, 160, 130, 220},
        })
        panel:AddChild(UI.TextField {
            width = "100%", height = 30, fontSize = 10,
            value = levelEditor.aiSyncImportText or "",
            backgroundColor = {30, 28, 36, 255},
            borderRadius = 4, borderWidth = 1, borderColor = {140, 110, 70, 180},
            fontColor = {235, 225, 200, 255},
            paddingHorizontal = 6,
            placeholder = "粘贴 AI Sync JSON",
            onChange = function(self, text)
                levelEditor.aiSyncImportText = text or ""
            end,
        })
        panel:AddChild(UI.Button {
            width = "100%", paddingTop = 6, paddingBottom = 6,
            backgroundColor = {180, 100, 40, 230}, borderRadius = 5,
            justifyContent = "center", alignItems = "center",
            children = { UI.Label { text = "生成预览", fontSize = 10, fontColor = {255,255,255,255} } },
            onClick = function()
                local json = levelEditor.aiSyncImportText
                if not json or json == "" then
                    ui.useSystemClipboard = true
                    json = ui.clipboardText or ""
                end
                local preview = Host.PreviewAISyncBundle(json)
                if (not preview or not preview.ok) and json and json ~= "" then
                    ui.useSystemClipboard = true
                    local clipboardJson = ui.clipboardText or ""
                    if clipboardJson ~= "" and clipboardJson ~= json then
                        local clipboardPreview = Host.PreviewAISyncBundle(clipboardJson)
                        if clipboardPreview and clipboardPreview.ok then
                            json = clipboardJson
                            levelEditor.aiSyncImportText = clipboardJson
                            preview = clipboardPreview
                        end
                    end
                end
                if preview and preview.ok then
                    levelEditor.aiSyncStatus = "已生成预览: " .. tostring(preview.changeCount or 0) .. " 项变更"
                else
                    levelEditor.aiSyncStatus = "生成失败:\n" .. joinErrors(preview and preview.errors or { "未知错误" })
                end
                rebuild()
            end,
        })
    end

    if levelEditor.aiSyncStatus and levelEditor.aiSyncStatus ~= "" then
        panel:AddChild(UI.Label {
            text = levelEditor.aiSyncStatus,
            fontSize = 9, fontColor = {210, 190, 150, 240}, marginTop = 4,
        })
    end
end

function M.BuildFloating(root, context)
    local levelEditor = context.levelEditor
    if not levelEditor.aiSyncPanelOpen and not levelEditor.pendingPatchPreview then
        return
    end

    root:AddChild(UI.Panel {
        id = "ai_sync_floating_panel",
        position = "absolute",
        top = 56,
        right = 292,
        width = 340,
        maxHeight = 520,
        backgroundColor = {20, 18, 28, 246},
        borderRadius = 8,
        borderWidth = 1,
        borderColor = {180, 130, 70, 200},
        paddingTop = 10,
        paddingBottom = 10,
        paddingLeft = 10,
        paddingRight = 10,
        overflow = "scroll",
        zIndex = 60,
        children = {},
    })

    local floating = root:FindById("ai_sync_floating_panel")
    if floating then
        M.Build(floating, context)
    end
end

-- ============================================================================
-- 全局素材库加载（缓存）
-- ============================================================================

return M
