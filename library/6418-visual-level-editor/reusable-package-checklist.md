# 最小可复用包清单

用于把当前可视化关卡编辑器迁移到其他 UrhoX 项目。

## 必须复制：编辑器核心

```text
scripts/editor/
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

当前 `scripts/editor/` 必须包含这些新增拆分模块：

```text
scripts/editor/preview/PreviewContact.lua
scripts/editor/preview/PreviewLifecycle.lua
scripts/editor/preview/PreviewRender.lua
scripts/editor/preview/PreviewRuntimeMotion.lua
scripts/editor/preview/PreviewStrategy.lua
scripts/editor/preview/PreviewUpdate.lua
scripts/editor/ui/EditorGuidePanel.lua
scripts/editor/ui/JsonImportPanel.lua
```

这些文件已在 2026-07-03 同步进 skill 代码包。

## 基础运行依赖

```text
urhox-libs/UI
cjson
```

- `urhox-libs/UI`：编辑器面板、Inspector、NodeCanvas UI。
- `cjson`：关卡 JSON、Prefab、Patch、AI Sync 编解码。

## 目标项目必须实现

```text
scripts/editor-host/EditorHostAdapterImpl.lua
```

最低必需接口：

```text
getLevelData()
saveLevelData(silent)
startPreview()
stopPreview()
showLevelSelect(chapterIdx)
pushUndoState()
getGameState()
```

推荐接口：

```text
getEditorConfig()
getPreviewServices()
createBackButton(opts)
attachEditorUiRoot(root)
setLevelSelectVisible(visible)
setUiRoot(root)
worldToCanvas(...)
canvasToWorld(...)
getObjectColor(type)
```

## 当前项目参考实现，可选复制

```text
scripts/editor-host/EditorHostAdapterImpl.lua
scripts/editor-host/PreviewServicesAdapter.lua
scripts/editor-host/titlemenu/
scripts/render/OverlayBridge.lua
```

这些文件绑定了当前项目的 `TitleMenu`、`MenuFlow`、`GameState`、`LevelDataService`、`Animation`、`Combat`、`Targetable`，迁移时更建议作为参考而不是直接作为通用核心。

## 不建议进入通用核心

```text
scripts/GameConfig.lua
scripts/GameState.lua
scripts/Player.lua
scripts/Animation.lua
scripts/Combat.lua
scripts/Targetable.lua
scripts/Enemy.lua
scripts/BatEnemy.lua
scripts/CastleEnemies.lua
scripts/WorldMap.lua
scripts/GMConsole.lua
scripts/SpriteEditor.lua
scripts/menu/
scripts/render/GameRenderer.lua
scripts/bootstrap/
```

## 推荐目标项目目录

```text
scripts/
├── editor/
│   ├── preview/
│   ├── state/
│   ├── ui/
│   └── ui/props/
├── editor-host/
│   ├── EditorHost.lua
│   ├── EditorHostAdapterImpl.lua
│   ├── NullPreviewServices.lua
│   └── PreviewServicesAdapter.lua（可选，目标项目可重写）
├── dialog/
├── effects/
├── NodeCanvas.lua
├── NodeCanvasCore.lua
├── NodeCanvasGraph.lua
├── NodeCanvasEditorBridge.lua
├── StrategyNode.lua
└── StrategyEditor.lua
```

## 迁移后检查

```text
scripts/editor/ 下不应 require:
TitleMenu / GameState / Player / GameConfig / Animation / Combat / Targetable
```

安装 Host：

```lua
local EditorHost = require("editor-host.EditorHost")
local Adapter = require("editor-host.EditorHostAdapterImpl")
EditorHost.Install(Adapter.Build(hostFacade, context))
```

验证：

```text
Lua LSP Error = 0
项目构建成功
```


## 当前文件数量对比（2026-07-03）

| 项 | Lua 文件数 |
|----|-----------:|
| skill 同步前 | 109 |
| 当前项目编辑器相关范围 | 117 |
| skill 同步后 | 117 |

差异来自 8 个新增/拆分文件，见上方“必须复制：编辑器核心”。

Prefab / EventBus 相关迁移注意：

- `TextureLibState.lua` 中包含 `customPrefabs`，应随关卡导入/导出保存。
- `Prefab.lua` 支持多选序列化和首选物件锚点放置。
- `PrefabSection.lua`、`EditorToolbar.lua`、`EditorCanvasObjectsSection.lua`、`EditorCanvasSection.lua` 共同实现顶部预制体工具多选保存/放置流程。
- 直接修改状态的拖拽类交互在释放时使用 `EditorChange.record()` 记录最终变更，避免 `emit()` 因状态已变更而生成 no-op。
