-- ============================================================================
-- editor-host/NullPreviewServices.lua
-- 空预览服务 fallback（无战斗/动画系统时使用）
-- ============================================================================
local M = {}

M.animation = {
    update = function(dt, state) end,
    setState = function(state, anim) end,
}

M.combat = {
    update = function(dt, context) end,
    castSpell = function(context) end,
}

M.target = {
    register = function(node, data) end,
    unregister = function(node) end,
    getAll = function() return {} end,
}

return M
