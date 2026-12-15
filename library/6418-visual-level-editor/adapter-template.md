# EditorHostAdapterImpl 模板

目标项目迁移编辑器时，需要实现自己的：

```text
scripts/editor-host/EditorHostAdapterImpl.lua
```

它负责把通用编辑器核心需要的能力转接到目标项目的菜单、状态、关卡数据和预览运行时。

---

## 模板代码

```lua
-- scripts/editor-host/EditorHostAdapterImpl.lua

local EditorState = require("editor.EditorState")
local NullPreviewServices = require("editor-host.NullPreviewServices")

local M = {}

---@class EditorHostBuildContext
---@field gameState table
---@field levelDataService table
---@field uiRoot userdata|nil
---@field levelSelect table|nil
---@field menuFlow table|nil
---@field editorConfig table|nil
---@field previewServices table|nil

---@param host table 目标项目宿主 facade，例如 TitleMenu 或 MainMenu
---@param ctx EditorHostBuildContext
---@return table EditorHostImpl
function M.Build(host, ctx)
    ctx = ctx or {}
    local S = ctx.gameState or {}
    local LevelDataService = ctx.levelDataService

    local function getUiRoot()
        if ctx.levelSelect and ctx.levelSelect.uiRoot then
            return ctx.levelSelect.uiRoot
        end
        return ctx.uiRoot or S.mainMenuUIRoot
    end

    return {
        getLevelData = function()
            if LevelDataService and LevelDataService.GetLevelData then
                return LevelDataService.GetLevelData()
            end
            return ctx.levelData or {}
        end,

        saveLevelData = function(silent)
            if host and host.ExportLevelTerrainData then
                host.ExportLevelTerrainData(silent)
            end
        end,

        startPreview = function()
            if host and host.StartPreview then host.StartPreview() end
        end,

        stopPreview = function()
            if host and host.StopPreview then host.StopPreview() end
        end,

        showLevelSelect = function(chapterIdx)
            if host and host.ShowLevelSelect then host.ShowLevelSelect(chapterIdx) end
        end,

        pushUndoState = function()
            if host and host.PushUndoState then host.PushUndoState() end
        end,

        getGameState = function()
            return S
        end,

        getEditorConfig = function()
            return ctx.editorConfig or {
                SCREEN_WIDTH = 1280,
                SCREEN_HEIGHT = 720,
                PIXELS_PER_UNIT = 60,
                PLAYER_SPEED = 5,
                PLAYER_JUMP_SPEED = 12,
                ANIM_IDLE = "idle",
            }
        end,

        getPreviewServices = function()
            return ctx.previewServices or NullPreviewServices
        end,

        createBackButton = function(opts)
            local UI = require("urhox-libs/UI")
            opts = opts or {}
            return UI.Button {
                text = opts.text or "返回",
                fontSize = 14,
                position = "absolute",
                top = opts.top or 10,
                left = opts.left or 10,
                onClick = opts.onClick,
            }
        end,

        attachEditorUiRoot = function(editorRoot)
            local root = getUiRoot()
            if root and editorRoot then root:AddChild(editorRoot) end
        end,

        setLevelSelectVisible = function(visible)
            if ctx.levelSelect and ctx.levelSelect.uiRoot then
                ctx.levelSelect.uiRoot:SetVisible(visible)
            end
        end,

        setUiRoot = function(root)
            local UI = require("urhox-libs/UI")
            UI.SetRoot(root)
        end,

        setEditorMode = function(active)
            S.editorMode = active
        end,

        worldToCanvas = function(x, y, w, h)
            return EditorState.WorldToCanvas(x, y, w, h)
        end,

        canvasToWorld = function(px, py, pw, ph)
            return EditorState.CanvasToWorld(px, py, pw, ph)
        end,

        getObjectColor = function(objType)
            return EditorState.GetObjectColor(objType)
        end,
    }
end

return M
```

---

## PreviewServices 模板

目标项目有战斗/动画系统时，可传入：

```lua
local previewServices = {
    animation = {
        update = function(dt, moveX)
            -- 更新预览角色动画
        end,
    },
    combat = {
        castSpell = function() end,
        spawnIceCrystals = function(chargeTimer) end,
        processPendingProjectile = function(dt) end,
        processPendingMelee = function(dt) end,
        updateProjectiles = function(dt) end,
        updateIceCrystals = function(dt) end,
        checkProjectileHits = function() end,
    },
    target = {
        register = function(id, handlers) end,
        unregister = function(id) end,
        checkDashHits = function(x, y, dir, damage, hitEnemies, bleedDuration, bleedDps) end,
    },
}
```

没有这些系统时，直接使用：

```lua
local NullPreviewServices = require("editor-host.NullPreviewServices")
```

---

## 安装 Adapter

```lua
local EditorHost = require("editor-host.EditorHost")
local Adapter = require("editor-host.EditorHostAdapterImpl")

EditorHost.Install(Adapter.Build(MainMenuOrHostFacade, {
    gameState = GameState,
    levelDataService = LevelDataService,
    uiRoot = mainUiRoot,
    editorConfig = editorConfig,
    previewServices = previewServices,
}))
```


---

## 当前版本 Adapter 补充说明（2026-07-03）

当前编辑器 UI 会通过 `EditorHost` 调用素材、颜色、AI Sync、Prefab 相关能力。迁移时除最低必需接口外，建议实现或确认以下接口可用：

```text
importTexture(path, name, cat)
addBgLayer(path, name)
removeBgLayer(index)
moveBgLayer(index, direction)
addObjTexLayer(objIndex, path, name)
removeObjTexLayer(objIndex, layerIndex)
moveObjTexLayer(objIndex, layerIndex, direction)
applyColorToObject(objIndex, r, g, b, a)
rgbToHex(r, g, b)
hexToRgb(hex)
exportLevelTerrainData(silent)
importLevelData(filePath)
exportAISyncLog()
exportAISyncDiffPreview()
exportAISyncDebugLog()
previewAISyncBundle(json)
refreshPreviewTerrain()
rebuildEditorUi()
```

Prefab 本身主要由 `editor.Prefab`、`LevelPatch`、`PrefabSection` 处理，Adapter 不需要单独实现 Prefab API；但目标项目的关卡保存/导入流程必须保留：

```text
levelEditor.customPrefabs
```

如果目标项目没有菜单返回按钮、战斗、动画或索敌系统，可继续使用 `EditorHost.CreateBackButton()` fallback 和 `NullPreviewServices`。
