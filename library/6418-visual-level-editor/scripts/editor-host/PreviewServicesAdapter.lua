-- ============================================================================
-- editor-host/PreviewServicesAdapter.lua
-- 预览服务适配器（白盒项目返回空服务）
-- ============================================================================
local NullPreviewServices = require("editor-host.NullPreviewServices")
local M = {}

function M.Build()
    return NullPreviewServices
end

return M
