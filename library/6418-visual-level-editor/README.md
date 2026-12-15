# TapMaker Visual Level Editor 使用说明

> 本目录提供的是一套经过项目验证的 2D 横版动作游戏可视化关卡编辑器架构参考。
>
> 它适合作为编辑器设计、模块拆分、数据流、预览模式、策略节点系统的参考。
>
> **请不要假设直接复制源码后即可在任意项目中开箱运行。**

---

## 使用前请先阅读

### 这不是通用 SDK

该编辑器最初服务于一个具体游戏项目。即使经过模块化与解耦，它仍可能包含项目特定内容，例如：

- 项目特定的数据结构
- 项目特定的关卡 JSON 字段
- 项目特定的对象类型与默认值
- 项目特定的运行时逻辑
- 项目特定的预览模式与玩家/镜头/对话/动效行为

因此：

- 不保证直接迁移后能运行
- 不保证字段名、节点类型、配置格式与你的项目一致
- 不保证所有按钮、预览、导入导出、AI Sync 流程都能无修改生效
- 推荐把它作为“编辑器架构参考”，而不是可直接复制的通用编辑器 SDK
- 如果正在迁移或调试，请同时阅读 `@normi_visual-level-editor/editor-migration-troubleshooting.md`，其中整理了实际迁移中常见的 Host 安装、预览、物理、策略节点、渲染、UI、导入导出问题

---

## 推荐使用方式

### 方式一：参考设计思路（推荐）

建议让 Agent 阅读该 skill 中的编辑器架构设计，然后基于你的项目重新设计或实现适配层。

你可以这样和 Agent 描述：

> 请参考 `@normi_visual-level-editor` skill 中的编辑器架构、模块划分、数据流与交互方式。
>
> 不要直接复制原项目源码。
>
> 请基于当前项目的数据结构、对象类型、配置字段和运行时需求，给出适配当前项目的实现方案。

最好同时补充：

- 当前项目的关卡 JSON 结构
- 当前项目有哪些对象类型
- 当前项目的关键字段和默认值
- 当前项目如何加载/保存关卡
- 当前项目的运行时逻辑、玩家控制、镜头、对话、动效需求
- 你希望编辑器支持哪些具体功能

这种方式通常比直接迁移源码更稳定。

---

### 方式二：直接迁移源码（高级用户）

如果你选择直接复制编辑器源码，请预期需要 Debug。

常见迁移风险包括：

- 模块路径不一致
- 字段名称不一致
- 关卡 JSON Schema 不一致
- 对象类型或默认值不同
- 宿主接口没有实现
- Adapter 仍是空实现或占位实现
- 回调未绑定
- 预览模式依赖的玩家、镜头、动画、对话、战斗系统不存在
- AI Sync Patch 与目标项目 LevelPatch / Runtime Loader 不匹配
- UI 框架、资源路径、素材命名与目标项目不同

迁移者需要自行检查并修复这些问题。

---

## 迁移排障参考

如果你已经开始迁移，或遇到按钮无效、预览异常、策略节点不触发、导入导出失败等问题，请阅读：

- `@normi_visual-level-editor/editor-migration-troubleshooting.md`

该文档是 README 的补充排障指南，记录了实际迁移调试中遇到的常见问题及处理方式。

---

## 常见问题

### 按钮能点但没有效果

通常不是 UI 本身坏了，而是宿主能力没有接上。例如：

```lua
EditorHost.OpenPreview()
```

如果目标项目没有实现对应宿主接口，按钮可以正常显示和点击，但不会产生实际效果。

请检查：

- Host Adapter 是否实现
- 回调是否绑定
- 目标项目是否有对应运行时能力

---

### AI Sync 能导出但无法应用

常见原因：

- Patch 对象类型与目标项目不一致
- 字段名变了
- 默认值定义不同
- 目标项目没有对应节点类型
- LevelPatch 或 Runtime Loader 没有适配

请优先检查：

- 数据 Schema
- Patch Compiler
- LevelPatch
- Runtime Loader
- 关卡 JSON 读写流程

---

### 预览模式异常

预览模式通常依赖当前游戏的运行时系统，例如：

- 玩家控制
- 动画系统
- 碰撞/战斗系统
- 摄像机系统
- 对话系统
- 目标/任务系统

不同项目的这些系统差异很大，因此不要假设预览模块可以无修改迁移。

---

## 迁移原则

> 架构复用 > 代码复用

更推荐：

- 参考模块划分
- 参考 Event / Intent / Patch 数据流
- 参考 EditorHost Adapter 解耦方式
- 参考 NodeCanvas / StrategyNode / Preview 的设计思路
- 基于当前项目重新实现适配层

不推荐：

- 直接复制全部模块后期望立即可用
- 不检查字段和 Schema 就套用 Patch
- 不实现宿主接口就期待按钮生效
- 不适配运行时系统就开启预览模式

---

## 与 Agent 协作的推荐说法

推荐：

> 我已经阅读 `@normi_visual-level-editor/README.md`。
>
> 请参考该 skill 中的可视化关卡编辑器架构，不要直接复制原项目源码。
>
> 我的项目数据结构是……对象类型是……关卡配置字段是……运行时需求是……
>
> 请基于这些信息设计适配当前项目的编辑器实现方式。

不推荐：

> 帮我把这个编辑器完整复制到新项目。

除非你已经准备好处理字段差异、空接口、运行时缺失和 Debug 工作。
---

## 当前同步状态（2026-07-03）

本 skill 的 `scripts/` 代码包已按当前 `/workspace/scripts` 中的编辑器实现同步。

文件数量对比：

| 范围 | Lua 文件数 | 说明 |
|------|-----------:|------|
| skill 同步前 `scripts/` | 109 | 旧包缺少部分拆分后的 UI / Preview 文件 |
| 当前项目编辑器相关范围 | 117 | `editor`、`editor-host`、`dialog`、`effects`、`menu`、`render`、`NodeCanvas*`、`Strategy*`、`TitleMenu`、`Renderer`、`main` |
| skill 同步后 `scripts/` | 117 | 已补齐当前项目文件 |

本次补齐的文件：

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

当前功能增量记录：

- EventBus 已覆盖物件拖拽、背景图层拖拽、物件贴图层拖拽/缩放等直接变更场景。
- Prefab 已迁移为 `levelEditor.customPrefabs` 状态库，随关卡导入/导出持久化，保存/删除通过 EventBus/Patch/AI Sync 管线。
- 顶部工具栏“预制体”工具支持画布多选保存，按点击顺序记录多选；第一个选中的物件作为放置锚点，放置时保持相对布局。
- `editor/ui/JsonImportPanel.lua` 和 `editor/ui/EditorGuidePanel.lua` 已纳入 UI 子系统。
- 预览模式已按 `editor/preview/*` 拆分为生命周期、输入更新、渲染、碰撞、策略执行和运行时运动模块。

迁移判断：当前结构可以迁移，但仍不是零成本 SDK。推荐复制核心包后重写目标项目的 `EditorHostAdapterImpl.lua`，不要直接把当前项目的 `TitleMenu.lua` / `main.lua` 当成通用宿主。

