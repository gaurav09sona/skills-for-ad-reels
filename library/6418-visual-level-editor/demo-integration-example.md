# Demo 接入示例

本示例展示一个新项目如何最小接入可视化关卡编辑器。

---

## 1. 复制文件

从原项目复制：

```text
scripts/editor/                 # 包含 preview/state/ui/ui/props 子目录
scripts/editor-host/EditorHost.lua
scripts/editor-host/NullPreviewServices.lua
scripts/dialog/
scripts/effects/
scripts/StrategyNode.lua
scripts/StrategyEditor.lua
scripts/NodeCanvas.lua
scripts/NodeCanvasCore.lua
scripts/NodeCanvasGraph.lua
scripts/NodeCanvasEditorBridge.lua
```

然后在目标项目创建：

```text
scripts/editor-host/EditorHostAdapterImpl.lua
```

可按 `adapter-template.md` 实现。

---

## 2. 准备 Demo 状态

```lua
-- scripts/DemoEditorHost.lua

local M = {}

M.gameState = {
    editorMode = false,
    mainMenuUIRoot = nil,
}

M.levelData = {
    ["1_1"] = {
        version = 1,
        chapter = 1,
        level = 1,
        chapterName = "Demo",
        levelName = "Demo Level",
        worldW = 30,
        worldH = 17.5,
        playerStartX = 2,
        playerStartY = 5,
        nextObjId = 2,
        cameraBounds = { enabled = true, x = 0, y = 17.5, w = 30, h = 17.5 },
        objects = {
            { objId = 1, type = "platform", name = "platform", x = 3, y = 12, w = 8, h = 1 },
        },
        bgLayers = {},
        customTextures = {},
        levelMeta = {},
    }
}

M.editorConfig = {
    SCREEN_WIDTH = 1280,
    SCREEN_HEIGHT = 720,
    PIXELS_PER_UNIT = 60,
    PLAYER_SPEED = 5,
    PLAYER_JUMP_SPEED = 12,
    COYOTE_TIME = 0.1,
    JUMP_BUFFER_TIME = 0.1,
    VAR_JUMP_TIME = 0.18,
    JUMP_CUT_MULT = 0.45,
    JUMP_CUT_GRAVITY = 2.0,
    HANG_COOLDOWN_TIME = 0.2,
    HANG_GRAVITY_SCALE = 0.25,
    WING_SHATTER_DURATION = 0.3,
    ANIM_IDLE = "idle",
}

function M.GetLevelData()
    return M.levelData
end

return M
```

---

## 3. 安装 EditorHost

```lua
-- scripts/main.lua 或目标项目菜单初始化处

local UI = require("urhox-libs/UI")
local EditorHost = require("editor-host.EditorHost")
local Adapter = require("editor-host.EditorHostAdapterImpl")
local DemoHost = require("DemoEditorHost")
local LevelEditorUI = require("editor.LevelEditorUI")
local EditorState = require("editor.EditorState")

function Start()
    UI.Init({ theme = "default-dark", scale = UI.Scale.DEFAULT })

    local root = UI.Panel {
        width = "100%",
        height = "100%",
        flexDirection = "column",
    }
    UI.SetRoot(root)
    DemoHost.gameState.mainMenuUIRoot = root

    EditorHost.Install(Adapter.Build(DemoHost, {
        gameState = DemoHost.gameState,
        levelDataService = {
            GetLevelData = DemoHost.GetLevelData,
        },
        uiRoot = root,
        editorConfig = DemoHost.editorConfig,
    }))

    local ed = EditorState.state
    ed.active = true
    ed.chapterIdx = 1
    ed.levelIdx = 1

    -- 当前版本入口是 BuildLevelEditorUI()，它会通过 EditorHost.AttachEditorUiRoot 挂载 UI。
    LevelEditorUI.BuildLevelEditorUI()
end
```

---

## 4. 接入渲染 overlay

如果目标项目已有 NanoVG 主渲染事件，在其中调用：

```lua
local EditorRenderer = require("editor.EditorRenderer")
local EditorPreview = require("editor.EditorPreview")

function HandleNanoVGRender(eventType, eventData)
    local vg = nvgContext
    local w = graphics:GetWidth()
    local h = graphics:GetHeight()

    if EditorPreview.IsPreviewActive() then
        EditorPreview.DrawPreview(vg, w, h)
    else
        EditorRenderer.DrawEditorCanvasTextures(vg, w, h)
    end
end
```

如果目标项目使用当前项目的 overlay 方式，可复制并注册：

```text
scripts/render/OverlayBridge.lua
```

---

## 5. 无战斗项目的 PreviewServices

如果目标项目没有攻击、战斗、索敌系统，不需要实现 PreviewServices：

```lua
-- Adapter 中不提供 getPreviewServices()
-- EditorHost 会自动回退到 NullPreviewServices
```

如果希望显式传入：

```lua
local NullPreviewServices = require("editor-host.NullPreviewServices")

EditorHost.Install(Adapter.Build(DemoHost, {
    gameState = DemoHost.gameState,
    levelDataService = { GetLevelData = DemoHost.GetLevelData },
    uiRoot = root,
    editorConfig = DemoHost.editorConfig,
    previewServices = NullPreviewServices,
}))
```

---

## 6. 验证步骤

1. 能打开编辑器 UI。
2. 能显示画布和 demo 平台物件。
3. 能选中、移动、缩放物件。
4. 能保存/导出 JSON。
5. 能进入预览模式。
6. Lua LSP Error 为 0。
7. 项目构建成功。

---

## 7. 常见问题

### 编辑器 UI 不显示

检查：

```text
UI.Init 是否已调用
UI.SetRoot(root) 是否已设置
EditorHost.AttachEditorUiRoot 是否能访问 root
```

### require GameConfig / Combat / Targetable 失败

说明使用了当前项目 Adapter，而不是目标项目 Adapter。应改用 `adapter-template.md` 中的模板，并让 `getPreviewServices()` 返回目标项目实现或 `NullPreviewServices`。

### AI Sync 节点字段缺失

查看：

```text
compression-safety-classification.md
```

确保 Patch Apply / createNode / Deserialize 使用 `StrategyNode.NODE_DEFAULTS` 补默认值。


---

## 8. 当前版本注意事项（2026-07-03）

- skill 代码包已与当前项目同步到 117 个编辑器相关 Lua 文件。
- Demo 接入示例应调用 `LevelEditorUI.BuildLevelEditorUI()`，不是旧版 `LevelEditorUI.Build()`。
- 如果只复制 `scripts/editor/` 但遗漏 `editor/preview/*`、`editor/ui/JsonImportPanel.lua`、`editor/ui/EditorGuidePanel.lua`，会出现 require 失败或面板缺失。
- Prefab 已依赖 `customPrefabs` 持久化字段；目标项目导入/导出关卡时需要保留该字段。
- 直接迁移 `TitleMenu.lua` / `main.lua` 不是推荐路径，它们只作为两种宿主接入参考。
