# 可视化关卡编辑器迁移 — 常见问题及解决方式指南

> **适用场景**：将 `@normi_visual-level-editor` skill 集成到白盒项目或其他宿主项目时遇到的典型问题。
> 本文档基于实际迁移调试案例整理，可作为 skill 补充参考。

---

## 目录

1. [架构集成类](#1-架构集成类)
2. [预览系统类](#2-预览系统类)
3. [物理碰撞类](#3-物理碰撞类)
4. [策略节点/触发器类](#4-策略节点触发器类)
5. [渲染与动效类](#5-渲染与动效类)
6. [UI 交互类](#6-ui-交互类)
7. [数据同步/导入导出类](#7-数据同步导入导出类)

---

## 1. 架构集成类

### 1.1 EditorHost 未安装导致 require 失败

**现象**：启动时报 `EditorHost not installed` 或编辑器模块 require 时获取 nil。

**原因**：编辑器模块在模块加载时（require 顶部）就调用了 `EditorHost.GetXXX()`，但此时 Host 尚未 Install。

**解决**：采用**延迟 require** 模式 — 先 Install Host，再 require 编辑器模块。

```lua
-- main.lua
EditorHost.Install(buildHostAdapter())

-- ★ 在 Install 之后才安全 require 编辑器模块
LevelEditorUI = require("editor.LevelEditorUI")
EditorPreview = require("editor.EditorPreview")
```

**关键规则**：所有对 `EditorHost` 的 `require` 必须早于其他编辑器模块；编辑器模块的 `require` 必须在 `Install()` 之后。

---

### 1.2 交互管线 HandleUpdate 为 nil

**现象**：`HandleUpdate is nil` 或 `attempt to call a nil value`，编辑器无法响应输入。

**原因**：`EditorInteractionPipeline` 导出的是 `M.Handle(context)` 而不是 `HandleUpdate(dt)`。Skill 的交互管线基于 context 对象驱动。

**解决**：在宿主的 Update 中构建正确的 inputCtx 并调用 `Pipeline.Handle(context)`：

```lua
local EditorCanvasInputContext = require("editor.EditorCanvasInputContext")
local Pipeline = require("editor.EditorInteractionPipeline")

function HandleUpdate(eventType, eventData)
    local dt = eventData["TimeStep"]:GetFloat()
    if levelEditor_.previewActive then
        PreviewUpdate.Update(dt)
    else
        local inputCtx = EditorCanvasInputContext.Build()
        Pipeline.Handle({ inputCtx = inputCtx, dt = dt })
    end
end
```

---

### 1.3 宿主适配器 (EditorHost) 接口缺失

**现象**：运行时报 `attempt to call a nil value (method 'XXX')` 指向 EditorHost 方法。

**原因**：宿主未实现编辑器所需的全部 Host 接口方法。

**解决**：对照 `editor-host/EditorHost.lua` 中定义的所有方法，逐一实现或提供空存根。必须实现的核心方法包括：

| 方法 | 用途 |
|------|------|
| `AttachEditorUiRoot(root)` | 将编辑器 UI 挂载到引擎 |
| `StartPreview()` / `StopPreview()` | 启停预览 |
| `ExportLevelTerrainData()` | 保存关卡 |
| `ImportLevelData()` | 导入关卡 |
| `ExportAISyncLog()` | 导出 AI 同步日志 |
| `PreviewAISyncBundle(json)` | 预览 AI 同步包 |
| `GetPreviewServices()` | 返回预览服务适配器 |

---

## 2. 预览系统类

### 2.1 PreviewContact 签名不匹配

**现象**：预览中碰撞回调崩溃，报参数类型错误。

**原因**：碰撞回调函数的签名需要 3 个参数：`(context, eventType, eventData)`，而非单参数 `(context)`。

**解决**：

```lua
-- ✅ 正确签名
function PreviewContact.HandleCollision(context, eventType, eventData)
    local bodyA = eventData["BodyA"]:GetPtr("RigidBody2D")
    -- ...
end
```

---

### 2.2 预览状态未重置导致二次进入异常

**现象**：第二次进入预览时，触发器不生效、运动动画残留。

**原因**：`PreviewLifecycle` 启动时未清理上次预览的运行时状态。

**解决**：在 `StartPreview` 中显式初始化所有运行时状态：

```lua
levelEditor_.previewTriggeredSet = {}
levelEditor_.previewMotions = {}
levelEditor_.previewParticles = {}
levelEditor_.previewScreenFlash = nil
levelEditor_.previewWin = false
levelEditor_.previewInteractHint = false
levelEditor_.previewJumpCount = 0
```

---

### 2.3 预览中物件移动后贴图/碰撞不跟随

**现象**：策略动作 `move_obj` 执行后，物件的物理碰撞体移动了但视觉贴图仍在原位。

**原因**：`PreviewRender` 读取的是静态 `obj.x/obj.y`，而非运行时节点 `previewNodes[i]:GetPosition2D()`。

**解决**：渲染时优先使用节点位置：

```lua
local previewNode = levelEditor_.previewNodes and levelEditor_.previewNodes[i]
if previewNode then
    local pos = previewNode:GetPosition2D()
    bx = pos.x
    by = pos.y
else
    bx = obj.x + obj.w / 2
    by = worldH - obj.y - obj.h / 2
end
```

---

## 3. 物理碰撞类

### 3.1 碰撞形状/摩擦力设置不生效

**现象**：在编辑器中设置了 `hasCollision=false` 或修改摩擦力，预览中无效果。

**原因**：物件缺少 `objId`，导致 `ObjIdUtil.FindByObjId` 找不到对象，属性变更未写入。

**解决**：在关卡数据加载后立即调用迁移：

```lua
local ObjIdUtil = require("editor.ObjIdUtil")
local idState = { nextObjId = levelEditor_.nextObjId[key] or 1 }
ObjIdUtil.MigrateIfNeeded(objects, idState)
levelEditor_.nextObjId[key] = idState.nextObjId
```

### 3.2 hasCollision=false 的物件仍有碰撞

**现象**：设置无碰撞的物件在预览中仍参与物理碰撞。

**原因**：`PreviewLifecycle` 创建物理体时未检查 `obj.hasCollision` 字段。

**解决**：创建碰撞体前检查：

```lua
if obj.hasCollision == false then
    -- 跳过碰撞体创建，仅创建视觉节点
else
    -- 创建 RigidBody2D + CollisionShape
    local shape = node:CreateComponent("CollisionBox2D") -- 或 CollisionCircle2D
    shape.friction = obj.friction or 0.3
    if obj.collisionShape == "circle" then
        -- 使用 CollisionCircle2D
    end
end
```

---

## 4. 策略节点/触发器类

### 4.1 触发器完全不触发

**现象**：触发器配置了策略节点，但玩家接触后无任何效果和日志。

**原因**：对象的 `triggerMethod` 默认值为 `"none"`，在触发检测逻辑中被跳过。

**解决**：将 `"none"` 或空值作为 `"touch"` 处理（这是最常见的触发方式）：

```lua
local method = obj.triggerMethod or "touch"
if method == "none" or method == "" then
    method = "touch"  -- 默认按触碰处理
end
```

### 4.2 策略动作的 type 字段为 "?"

**现象**：日志打印 `action type=?`，策略动作不执行。

**原因**：`StrategyNode.Execute` 返回的 action 结构是 `{ nodeType = "move_obj", node = {...} }`，不是 `{ type = "move_obj" }`。

**解决**：dispatch 逻辑必须读取 `action.nodeType`：

```lua
local function _dispatchActions(actions, trigObj, context)
    for _, action in ipairs(actions) do
        local actionType = action.nodeType  -- ★ 不是 action.type
        local node = action.node
        if actionType == "move_obj" then
            -- ...
        elseif actionType == "play_fx" then
            -- ...
        end
    end
end
```

### 4.3 策略节点的 outputNode 连接断裂

**现象**：节点之间有连线但执行时不跟随 outputNode。

**原因**：`_collectActions` 递归时未正确查找 `outputNode` 引用的下一个节点。

**解决**：确保 `_collectActions` 按 `node.outputNode` ID 在节点列表中递归查找：

```lua
local function _collectActions(nodes, startNodeId)
    local results = {}
    local visited = {}
    local currentId = startNodeId
    while currentId and not visited[currentId] do
        visited[currentId] = true
        local node = findNodeById(nodes, currentId)
        if not node then break end
        results[#results + 1] = { nodeType = node.type, node = node }
        currentId = node.outputNode
    end
    return results
end
```

---

## 5. 渲染与动效类

### 5.1 贴图加载失败刷屏（每帧 1000+ 错误日志）

**现象**：控制台被 "resource not found" 日志淹没，编辑器卡顿。

**原因**：每帧都尝试加载不存在的贴图，`nvgCreateImage` 反复失败。

**解决**：添加失败贴图缓存，记录失败 path 避免重复尝试：

```lua
local failedTextures_ = {}

local function GetNvgTexture(vg, path)
    if not path or path == "" then return nil end
    if failedTextures_[path] then return nil end
    -- ... 尝试加载 ...
    if not handle or handle <= 0 then
        failedTextures_[path] = true
        return nil
    end
    return handle
end
```

### 5.2 物件/图层动态效果在预览中不生效

**现象**：编辑器画布中物件有浮动、旋转等效果，但进入预览后全部静态。

**原因**：`PreviewRender.lua` 未调用 `EffectRegistry.Apply()`。

**解决**：在预览渲染的物件循环中加入效果应用（与编辑器渲染一致）：

```lua
local EffectRegistry = require("effects.EffectRegistry")
local effectTime = time.elapsedTime

-- 物件本体效果
local edx, edy, eScale, eAngle, eAlpha, renderCtx = EffectRegistry.Apply(obj.effects, effectTime)
bx = bx + edx
by = by + edy
local sw = obj.w * eScale * ppu
local sh = obj.h * eScale * ppu

-- 贴图图层独立效果
if tLayer.effects and #tLayer.effects > 0 then
    local lEdx, lEdy, lEsc, lEang, lEalp = EffectRegistry.Apply(tLayer.effects, effectTime)
    -- 应用到图层渲染参数...
end

-- 背景图层效果
if layer.effects and #layer.effects > 0 then
    local bgEdx, bgEdy, bgEsc, bgEang, bgEalp = EffectRegistry.Apply(layer.effects, effectTime)
    -- 应用到背景渲染参数...
end
```

### 5.3 背景图层贴图在预览中不显示

**现象**：编辑器中背景正常，预览中只有黑色背景。

**原因**：预览渲染使用不同的坐标系统（Y-up 物理世界 vs Y-down 画布），背景层的 Y 坐标转换公式不同。

**解决**：预览中背景使用世界坐标 + 相机变换（与物件相同的 `w2s` 函数），而非画布坐标：

```lua
local byCtr = ly + lh / 2  -- Y-up 中心
local bxCtr = lx + lw / 2
local bsx = (bxCtr - bgCamX + halfW) / (halfW * 2) * screenW
local bsy = (1.0 - (byCtr - bgCamY + halfH) / (halfH * 2)) * screenH
```

---

## 6. UI 交互类

### 6.1 按钮点击导致画布无法拖动

**现象**：点击工具栏某个按钮后，画布拖动失效。

**原因**：按钮的 onClick 切换了 UI 状态，但画布交互判断的矩形区域未更新或 UI 层级覆盖了画布事件。

**解决方案 A**：移除不必要的按钮（如"返回"按钮在无父级菜单时无意义）。

**解决方案 B**：在 `EditorCanvasNavigationInteraction` 中为新增的浮层面板添加鼠标区域屏蔽：

```lua
local mouseOverPanel = false
if levelEditor.panelOpen then
    local panelTop, panelRight, panelWidth, panelHeight = 56, 10, 380, 480
    local panelLeft = screenWLogical - panelRight - panelWidth
    mouseOverPanel = (mouseX >= panelLeft and mouseX <= panelLeft + panelWidth
        and mouseY >= panelTop and mouseY <= panelTop + panelHeight)
end
-- 在交互判断条件中加入 `and not mouseOverPanel`
```

### 6.2 NodeCanvas 检查器修改字段无效

**现象**：在节点画布中修改节点属性（如 outputNode），UI 显示已改但实际数据未变。

**原因**：`applyFieldChange` 只记录了变更日志，没有实际赋值到节点对象。

**解决**：在 logNodeChange 之前先写入值：

```lua
local function applyFieldChange(nodeRef, key, value)
    nodeRef[key] = value  -- ★ 必须实际赋值
    logNodeChange(nodeRef.id, key, value)
end
```

### 6.3 快捷键不生效（Ctrl+Z / Delete / Ctrl+C）

**现象**：Ctrl+Z 无法撤销，Delete 无法删除选中物件，Ctrl+C 无法复制。所有键盘快捷键失效。

**原因**：`EditorShortcutInteraction` 模块已存在且逻辑完整，但**没有被注册到 `EditorInteractionPipeline` 的调用链中**。管线只处理了鼠标交互，跳过了键盘快捷键。

**解决**：在 `EditorInteractionPipeline.lua` 中引入并在管线最前端调用快捷键模块（优先于鼠标交互）：

```lua
local ShortcutInteraction = require("editor.EditorShortcutInteraction")
local EditorUndoAction = require("editor.EditorUndoAction")

function M.Handle(context)
    local levelEditor = context.levelEditor
    local rebuild = context.rebuild

    -- ★ 快捷键优先处理（在所有鼠标交互之前）
    local UI = require("urhox-libs/UI")
    if ShortcutInteraction.Handle({
        levelEditor = levelEditor,
        input = input,  -- 全局 input 对象
        UI = UI,        -- 用于检测 TextField 焦点状态
        undo = function()
            EditorUndoAction.UndoLevelEditor(levelEditor, rebuild or function() end)
        end,
        pushUndoState = context.pushUndoState or function() end,
        rebuild = rebuild or function() end,
    }) then
        return true  -- 快捷键已消费事件，不再继续
    end

    -- ... 后续鼠标交互处理 ...
end
```

**关键点**：
1. 快捷键必须在鼠标交互**之前**检查（return true 阻止后续处理）
2. `UI.GetFocus()` 用于判断 TextField 是否处于编辑状态，避免 Delete/Backspace 与文本输入冲突
3. `undo` 回调调用 `EditorUndoAction.UndoLevelEditor` 而非 `EditorUndoState`（后者只负责 Push）

---

## 7. 数据同步/导入导出类

### 7.1 EventBus.Emit 后撤销栈为空

**现象**：对编辑器做了操作，Ctrl+Z 无法撤销。

**原因**：`EventBus.SetPushUndoCallback` 从未被调用，Emit 内部的 undo 回调为 nil。

**解决**：在 Start() 中设置回调：

```lua
local EventBus = require("editor.EventBus")
EventBus.SetPushUndoCallback(function()
    -- 推入撤销栈的逻辑
    table.insert(undoStack, captureSnapshot())
end)
```

### 7.2 AI Sync 导出崩溃（nil access）

**现象**：点击"AI同步"按钮时报 nil 错误。

**原因**：`ExportAISyncLog` 函数内部依赖 `EventBus.GetActiveEvents()` 返回值和 `ReplayEngine`，需确保这些模块正确初始化。

**解决**：实现完整的导出链路：

```lua
function adapter.ExportAISyncLog()
    local ExportService = require("editor.ExportService")
    return ExportService.ExportAISync(levelEditor_)
end
```

### 7.3 CHAPTER_DATA nil 导致导出失败

**现象**：导出关卡数据时报 `attempt to index nil value 'CHAPTER_DATA'`。

**原因**：宿主项目没有章节系统，但编辑器的 `LevelDataService` 需要至少一个章节条目。

**解决**：提供最小化的章节数据：

```lua
-- LevelDataService 或 GameConfig 中
CHAPTER_DATA = { { name = "第1章" } }
```

### 7.4 JSON 粘贴导入流程

**完整流程**（适用于 AI Sync grouped v4 协议）：

```lua
local AISyncCodec = require("editor.AISyncCodec")
local IntentPatchCompiler = require("editor.IntentPatchCompiler")
local LevelPatch = require("editor.LevelPatch")

-- 1. 解码 JSON
local bundle, err = AISyncCodec.DecodeBundleJson(jsonText)

-- 2. 展开为 intents
local intents = AISyncCodec.ExpandGroupedToIntents(bundle)

-- 3. 编译为 patch ops
local ops, errors = IntentPatchCompiler.CompileMany(intents, levelEditor, key)

-- 4. 应用到关卡
local result = LevelPatch.ApplyPatch(levelEditor, key, ops, nil)
```

---

## 快速排查检查表

遇到问题时按以下顺序排查：

| # | 检查项 | 常见错误 |
|---|--------|---------|
| 1 | `EditorHost.Install()` 是否在所有 require 之前？ | require 顺序错误 |
| 2 | 物件是否有 `objId`？ | 未调用 `ObjIdUtil.MigrateIfNeeded` |
| 3 | 预览状态是否在每次启动时重置？ | 二次预览残留状态 |
| 4 | 策略动作读的是 `action.nodeType` 还是 `action.type`？ | 字段名错误 |
| 5 | `triggerMethod` 为 "none" 时是否有 fallback？ | 默认值未处理 |
| 6 | 渲染中是否调用了 `EffectRegistry.Apply()`？ | 动效不生效 |
| 7 | 贴图加载失败是否有缓存？ | 日志刷屏 / 卡顿 |
| 8 | 碰撞回调签名是否为 3 参数？ | 参数数量错误 |
| 9 | 浮层面板是否加入了画布交互屏蔽？ | 拖拽冲突 |
| 10 | 预览物件位置是否从 `previewNodes` 读取？ | 移动后视觉不同步 |
| 11 | `EditorShortcutInteraction` 是否加入了管线？ | 快捷键全部失效 |

---

*文档版本: v1.1*
*基于迁移案例整理: 2026-06-25*
*最后更新: 2026-06-25 — 新增 §6.3 快捷键未接入管线*


---

## 8. 当前同步版本新增排障（2026-07-03）

### 8.1 require editor.preview.* 失败

**现象**：启动时报找不到 `editor.preview.PreviewLifecycle`、`PreviewUpdate`、`PreviewRender`、`PreviewContact`、`PreviewStrategy` 或 `PreviewRuntimeMotion`。

**原因**：旧 skill 包只有 `EditorPreview.lua`，未复制拆分后的 `scripts/editor/preview/` 子模块。

**解决**：确认目标项目包含完整目录：

```text
scripts/editor/preview/PreviewContact.lua
scripts/editor/preview/PreviewLifecycle.lua
scripts/editor/preview/PreviewRender.lua
scripts/editor/preview/PreviewRuntimeMotion.lua
scripts/editor/preview/PreviewStrategy.lua
scripts/editor/preview/PreviewUpdate.lua
```

### 8.2 JsonImportPanel / EditorGuidePanel 缺失

**现象**：`LevelEditorUI.lua` require 失败，提示 `editor.ui.JsonImportPanel` 或 `editor.ui.EditorGuidePanel` 找不到。

**原因**：只复制了旧版 `editor/ui/props` 和画布工具文件，遗漏新增 UI 面板。

**解决**：补齐：

```text
scripts/editor/ui/JsonImportPanel.lua
scripts/editor/ui/EditorGuidePanel.lua
```

### 8.3 Prefab 保存后重进消失

**现象**：预制体可以保存，但重建 UI 或重新进入关卡后列表丢失。

**原因**：目标项目导入/导出流程没有保留 `customPrefabs`。

**解决**：确认 `EditorExport.lua` / `EditorImport.lua` 或目标项目等价逻辑保存并恢复：

```text
levelEditor.customPrefabs
```

### 8.4 Prefab 放置相对位置不对

**现象**：多选保存预制体后，放置时整体偏移不符合预期。

**原因**：当前版本使用“第一个选中的物件”作为锚点，而不是几何中心。迁移时如果丢失 `multiSelectOrder`，锚点顺序会不稳定。

**解决**：确认以下文件为当前版本：

```text
scripts/editor/state/SelectionState.lua
scripts/editor/ui/EditorToolbar.lua
scripts/editor/ui/EditorCanvasObjectsSection.lua
scripts/editor/ui/props/PrefabSection.lua
scripts/editor/Prefab.lua
```

### 8.5 拖拽操作没有进入 AI Sync

**现象**：物件拖拽、背景拖拽、贴图层拖拽后 AI Sync 没有记录。

**原因**：这类交互先直接修改内存状态，如果释放时再 `EditorChange.emit()`，PatchCompiler 可能判断为 no-op。

**解决**：当前版本在释放时使用 `EditorChange.record()` 记录最终变更。迁移时确认以下文件同步：

```text
scripts/editor/EditorMouseReleaseInteraction.lua
scripts/editor/EditorBgLayerHitInteraction.lua
scripts/editor/EditorBgLayerDragInteraction.lua
scripts/editor/EditorTextureToolInteraction.lua
```
