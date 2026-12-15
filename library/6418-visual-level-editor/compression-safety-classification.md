> **配套文档**: 本文件配合 `@normi_ai-editor-sync` skill 使用。
> 当 ExportService 执行 stripDefaults 裁剪时，依据本文件的 A/B/C 分类决策。
> 新增策略节点字段时，必须在此评估归类后方可导出。

# AI Sync 字段压缩安全分类

> **目的**: 指导 ExportService.stripDefaults() 裁剪决策，防止 opacityTarget 类事故重现。
> **维护规则**: 每次新增策略节点字段时，必须在此文档评估并归类。
> **权威默认值来源**: `StrategyNode.NODE_DEFAULTS`（单一来源，禁止各处自行维护）

---

## 分类定义

| 分类 | 名称 | 规则 | stripDefaults 行为 |
|------|------|------|-------------------|
| **A** | Safe Compressible | `value == default` 时可安全裁剪；运行时 `or default` 保证语义一致 | 允许裁剪 |
| **B** | Explicit Required | 即使等于默认值也**必须保留**；运行时区分 nil 和 default | **永不裁剪** |
| **C** | Context Sensitive | createNode 时必须保留；setNode 时可裁剪（节点已持有完整字段） | 按操作类型判断 |

### 判定规则（新字段评估流程）

```
1. 该字段是结构连接字段（outputNode/children/thenNode/...）？
   → Class B

2. 默认值为 true 的布尔字段？（Lua 中 nil ≠ true）
   → Class B

3. 运行时是否用 `if field then` 判断（nil=false 会改变逻辑）？
   → 如果默认非 false → Class B
   → 如果默认为 false → Class A（nil 和 false 等价）

4. 是核心语义字段（决定节点做什么，如 nodeType/varName/itemName）？
   → Class B

5. 运行时读取方式为 `node.field or DEFAULT`，且 DEFAULT == NODE_DEFAULTS 中的值？
   → Class A

6. 字段有复杂交互（如 opacityTarget 与 opacityDuration 联动）？
   → Class C

7. 字段值为特定位置/尺寸常量（如对话布局 -76/-333）？
   → Class C（createNode 保留，setNode 可裁剪）
```

---

## 全局结构字段（所有节点共用）

| 字段 | 分类 | 理由 |
|------|------|------|
| `id` | — | 必须保留（标识符） |
| `type` | — | 必须保留（类型标识） |
| `x`, `y` | — | 画布位置，不导出 |
| `outputNode` | **B** | 结构连接，nil 意味着无后续节点 |
| `children` | **B** | 结构连接 |
| `thenNode` / `elseNode` | **B** | 结构连接 |
| `bodyNode` | **B** | 结构连接 |
| `left` / `right` | **B** | 数据连接 |
| `condition` | **B** | 数据连接 |

---

## 按节点类型分类

### event

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `outputNode` | nil | B | 结构连接 |

### value

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `value` | 0.0 | B | 核心语义；评估返回此值，nil→返回nil导致运算错误 |

### string

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `strValue` | "" | B | 核心语义；nil→concat时报错 |

### param

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `paramName` | "playerX" | B | 核心语义；nil→索引runtimeParams报错 |

### compare

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `op` | ">" | B | 核心语义；决定比较逻辑 |
| `left` / `right` | nil | B | 数据连接 |

### math

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `op` | "+" | B | 核心语义 |
| `left` / `right` | nil | B | 数据连接 |

### logic

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `op` | "and" | B | 核心语义 |
| `left` / `right` | nil | B | 数据连接 |

### concat

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `left` / `right` | nil | B | 数据连接 |
| `separator` | "" | A | 运行时 `node.separator or ""`，nil→"" 等价 |

### branch

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `condition` | nil | B | 数据连接 |
| `thenNode` / `elseNode` | nil | B | 结构连接 |

### sequence / random

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `children` | {} | B | 结构连接数组 |
| `weights` | {} | B | 与 children 对应的权重 |

### delay

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `delaySeconds` | 1.0 | A | 运行时 `or 1.0` |
| `duration` | nil | A | 别名，默认nil |
| `outputNode` | nil | B | 结构连接 |

### repeat_n

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `repeatCount` | 3 | A | 运行时 `or 3` |
| `count` | nil | A | 别名，默认nil |
| `bodyNode` | nil | B | 结构连接 |
| `outputNode` | nil | B | 结构连接 |

### break_flow

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `outputNode` | nil | B | 结构连接 |

### spawn

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `spawnType` | "enemy_melee" | B | 核心语义：决定生成什么 |
| `spawnCount` | 1 | A | 运行时 `or 1` |
| `spawnDir` | "auto" | A | 运行时 `or "auto"` |
| `spawnX` / `spawnY` | nil | A | 默认nil=使用触发器位置 |
| `outputNode` | nil | B | 结构连接 |

### move_obj ⚠️ 复杂节点

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `targetObjIdx` | 0 | C | 0="自身"；createNode保留以明确目标，setNode可裁剪 |
| `pathType` | "linear" | A | 运行时 `or "linear"` |
| `pathPoints` | {} | C | createNode保留（空表≠nil在某些遍历中），setNode可裁剪 |
| `moveDuration` | 1.0 | A | 运行时 `or 1.0` |
| `moveEase` | "easeOut" | A | 运行时 `or "easeOut"` |
| `moveRoundTrip` | false | A | nil=falsy=false |
| `moveLoop` | false | A | nil=falsy=false |
| `moveRepeatCount` | 1 | A | 运行时 `or 1` |
| `rotationDeg` | 0 | A | 运行时 `or 0` |
| `flipByMoveDir` | false | A | nil=falsy=false |
| `opacityMode` | "whole" | A | 运行时 `or "whole"` |
| `opacityTarget` | 1.0 | **C** | ⚠️ 历史事故字段。与opacityDuration联动；createNode必须保留 |
| `opacityLayerTargets` | {} | C | createNode保留，setNode可裁剪 |
| `opacityDuration` | 0.5 | A | 运行时 `or 0.5` |
| `teleportX` / `teleportY` | 0 | A | 运行时 `or 0` |
| `outputNode` | nil | B | 结构连接 |

### set_var

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `varName` | "custom1" | B | 核心语义：决定设置哪个变量 |
| `setMode` | "set" | B | 核心语义：决定操作类型(set/add/sub) |
| `newValue` | nil | A | 默认nil |
| `outputNode` | nil | B | 结构连接 |

### play_fx

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `fxType` | "sound" | B | 核心语义：决定播放什么效果 |
| `soundFile` | "" | A | nil和""都表示无文件 |
| `soundVolume` | 1.0 | A | `or 1.0` |
| `shakeDuration` | 0.3 | A | `or 0.3` |
| `shakeIntensity` | 1.0 | A | `or 1.0` |
| `flashColor` | "white" | A | `or "white"` |
| `flashDuration` | 0.2 | A | `or 0.2` |
| `floatText` | "" | A | nil和""等价 |
| `floatColor` | "white" | A | `or "white"` |
| `floatSize` | 24 | A | `or 24` |
| `particleDir` | "up" | A | `or "up"` |
| `particleCount` | 10 | A | `or 10` |
| `particleSpeed` | 3.0 | A | `or 3.0` |
| `slowFactor` | 0.3 | A | `or 0.3` |
| `slowDuration` | 1.0 | A | `or 1.0` |
| `outputNode` | nil | B | 结构连接 |

### dialog ⚠️ 大量布局字段

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `dialogText` | "你好！" | B | 核心内容 |
| `dlgSpeaker` | "" | A | nil和""都表示无说话人 |
| `dlgDisableMove` | false | A | nil=falsy=false |
| `dlgDurationMode` | "click" | A | `or "click"` |
| `dlgDuration` | 3.0 | A | `or 3.0` |
| `dlgBgTexture` | "" | A | nil和""都表示无贴图 |
| `dlgBgOffsetX` | -76 | C | 布局常量；createNode保留 |
| `dlgBgOffsetY` | -333 | C | 布局常量 |
| `dlgBgOpacity` | 0.95 | C | 非标准默认值 |
| `dlgBgWidth` | 1550 | C | 布局常量 |
| `dlgBgHeight` | 660 | C | 布局常量 |
| `dlgPortraitTexture` | "" | A | nil和""等价 |
| `dlgPortraitOffsetX` | -500 | C | 布局常量 |
| `dlgPortraitOffsetY` | -300 | C | 布局常量 |
| `dlgPortraitOpacity` | 1.0 | A | `or 1.0` |
| `dlgPortraitWidth` | 610 | C | 布局常量 |
| `dlgPortraitHeight` | 600 | C | 布局常量 |
| `dlgNameOffsetX` | -100 | C | 布局常量 |
| `dlgNameOffsetY` | -140 | C | 布局常量 |
| `dlgNameOpacity` | 1.0 | A | `or 1.0` |
| `dlgTextOffsetX` | -400 | C | 布局常量 |
| `dlgTextOffsetY` | -244.2 | C | 布局常量 |
| `dlgTextOpacity` | 1.0 | A | `or 1.0` |
| `dlgNameFontSize` | 16 | C | 布局参数 |
| `dlgNameFontColor` | {255,255,255,255} | C | 用户可能显式设白色 |
| `dlgNameStrokeW` | 0 | A | `or 0` |
| `dlgNameStrokeColor` | {0,0,0,255} | A | 仅当StrokeW>0时生效 |
| `dlgTextFontSize` | 30 | C | 布局参数 |
| `dlgTextFontColor` | {37,63,155,255} | C | 非标准颜色 |
| `dlgTextStrokeW` | 0 | A | `or 0` |
| `dlgTextStrokeColor` | {255,255,255,255} | A | 仅当StrokeW>0时生效 |
| `dlgTextAnim` | "typewriter" | A | `or "typewriter"` |
| `dlgTextAnimSpeed` | 5.0 | A | `or 5.0` |
| `dlgWholeTexture` | "" | A | nil和""等价 |
| `dlgWholeOffsetX` | -200 | C | 布局常量 |
| `dlgWholeOffsetY` | -317.1 | C | 布局常量 |
| `dlgWholeOpacity` | 1.0 | A | `or 1.0` |
| `dlgWholeWidth` | 1600 | C | 布局常量 |
| `dlgWholeHeight` | 1075 | C | 布局常量 |
| `textInput` | nil | A | 内部字段，默认nil |
| `outputNode` | nil | B | 结构连接 |

### damage

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `damageAmount` | 10 | A | `or 10` |
| `damageIsHeal` | false | A | nil=falsy=false |
| `amount` | nil | A | 别名，默认nil |
| `outputNode` | nil | B | 结构连接 |

### win_level

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `winType` | "win" | B | 核心语义：win/lose 行为不同 |

### camera_zoom

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `zoomScale` | 1.0 | A | `or 1.0` |
| `zoomUsePan` | false | A | nil=falsy=false |
| `zoomCenterX` | 15.0 | A | `or 15.0`，仅zoomUsePan=true时生效 |
| `zoomCenterY` | 8.75 | A | `or 8.75` |
| `zoomDuration` | 0.5 | A | `or 0.5` |
| `zoomEase` | "easeOut" | A | `or "easeOut"` |
| `zoomAutoRestore` | false | A | nil=falsy=false |
| `zoomHoldDuration` | 3.0 | A | `or 3.0` |
| `zoomRestoreDuration` | 0.5 | A | `or 0.5` |
| `zoomRestoreEase` | "easeOut" | A | `or "easeOut"` |
| `zoomDisableMove` | false | A | nil=falsy=false |
| `zoomLevel` | nil | A | 默认nil |
| `outputNode` | nil | B | 结构连接 |

### read_item

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `itemName` | "light_fragment" | B | 核心语义 |

### modify_item

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `itemName` | "light_fragment" | B | 核心语义 |
| `itemOp` | "add" | B | 核心语义：操作类型 |
| `itemAmount` | nil | A | 默认nil |
| `outputNode` | nil | B | 结构连接 |

### set_ability

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `abilityName` | "hang_glide" | B | 核心语义 |
| `abilityEnabled` | **true** | **B** | ⚠️ 默认true！Lua中 nil≠true，裁剪后行为反转 |
| `outputNode` | nil | B | 结构连接 |

### destroy_self

无可裁剪字段。

### teleport_player

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `targetX` | 15.0 | A | `or 15.0` |
| `targetY` | 8.0 | A | `or 8.0` |
| `outputNode` | nil | B | 结构连接 |

### reset_trigger

| 字段 | 默认 | 分类 | 理由 |
|------|------|------|------|
| `resetTargetIdx` | 0 | A | `or 0`，0=自身触发器 |
| `resetMethod` | "keep" | A | `or "keep"` |
| `outputNode` | nil | B | 结构连接 |

---

## 统计汇总

| 分类 | 数量 | 占比 |
|------|------|------|
| A (可安全裁剪) | ~75 | 61% |
| B (必须保留) | ~30 | 24% |
| C (上下文相关) | ~18 | 15% |

---

## ExportService 实现指南

```lua
-- 建议在 ExportService.lua 顶部维护
local EXPLICIT_FIELDS = {
    -- Class B: 非结构字段但必须保留（结构字段已由 stripDefaults 特殊处理）
    value     = { value = true },
    string    = { strValue = true },
    param     = { paramName = true },
    compare   = { op = true },
    math      = { op = true },
    logic     = { op = true },
    spawn     = { spawnType = true },
    set_var   = { varName = true, setMode = true },
    play_fx   = { fxType = true },
    dialog    = { dialogText = true },
    win_level = { winType = true },
    read_item = { itemName = true },
    modify_item = { itemName = true, itemOp = true },
    set_ability = { abilityName = true, abilityEnabled = true },  -- ⚠️ 布尔true默认
}

local CONTEXT_FIELDS = {
    -- Class C: createNode 保留，setNode 可裁剪
    move_obj = {
        targetObjIdx = true, pathPoints = true,
        opacityTarget = true, opacityLayerTargets = true,
    },
    dialog = {
        dlgBgOffsetX = true, dlgBgOffsetY = true, dlgBgOpacity = true,
        dlgBgWidth = true, dlgBgHeight = true,
        dlgPortraitOffsetX = true, dlgPortraitOffsetY = true,
        dlgPortraitWidth = true, dlgPortraitHeight = true,
        dlgNameOffsetX = true, dlgNameOffsetY = true,
        dlgTextOffsetX = true, dlgTextOffsetY = true,
        dlgNameFontSize = true, dlgNameFontColor = true,
        dlgTextFontSize = true, dlgTextFontColor = true,
        dlgWholeOffsetX = true, dlgWholeOffsetY = true,
        dlgWholeWidth = true, dlgWholeHeight = true,
    },
}
```

### stripDefaults 改造（伪代码）

```lua
local function stripDefaults(nodeData, opType)
    -- opType: "createNode" | "setNode"
    local nodeType = nodeData.type
    local defaults = SN.GetNodeDefaults(nodeType)
    local explicit = EXPLICIT_FIELDS[nodeType] or {}
    local context  = CONTEXT_FIELDS[nodeType] or {}

    local diff = {}
    for k, v in pairs(nodeData) do
        if k == "x" or k == "y" then
            -- 画布位置永不导出
        elseif k == "id" or k == "type" or k == "outputNode"
            or k == "children" or k == "thenNode" or k == "elseNode"
            or k == "bodyNode" or k == "left" or k == "right"
            or k == "condition" or k == "weights" then
            -- 结构字段 (Class B): 始终保留
            diff[k] = compressValues(v)
        elseif explicit[k] then
            -- Class B 非结构: 始终保留
            diff[k] = compressValues(v)
        elseif context[k] then
            -- Class C: createNode 保留，setNode 裁剪
            if opType == "createNode" or not valEqual(v, defaults[k]) then
                diff[k] = compressValues(v)
            end
        elseif not valEqual(v, defaults and defaults[k]) then
            -- Class A: 只在 value \!= default 时保留
            diff[k] = compressValues(v)
        end
    end
    return diff
end
```

---

## 新增字段评估模板

新增字段时，复制此模板填写：

```markdown
### 新字段: `<nodeType>.<fieldName>`

- **默认值**: <value>
- **运行时读取方式**: `node.field or <fallback>` / `if node.field then` / 直接访问
- **nil 与 default 是否等价**: 是 / 否
- **是否与其他字段联动**: 是（说明）/ 否
- **分类**: A / B / C
- **理由**: <一句话说明>
```

---

## 已知 Class B 陷阱模式

| 模式 | 示例 | 为什么危险 |
|------|------|-----------|
| `default = true` 的布尔 | `abilityEnabled` | Lua nil≠true，裁剪后逻辑反转 |
| 核心标识字段 | `varName`, `fxType` | nil→运行时报错或走错分支 |
| 评估返回的字面量 | `value`, `strValue` | nil→传递给运算节点导致崩溃 |

## 已知 Class C 陷阱模式

| 模式 | 示例 | 为什么危险 |
|------|------|-----------|
| 与其他字段联动 | `opacityTarget` + `opacityDuration` | 有duration无target→运行时补1.0（现已修复）但中间脚本可能不补 |
| 非标准默认常量 | `dlgBgOffsetX = -76` | 接收端不知道-76是默认，渲染位置错误 |
| 空表 vs nil | `pathPoints = {}` | `ipairs(nil)` 报错 |

---

*创建: 2026-06-23*
*最后更新: 2026-06-23*
*版本: v1.0*


---

## Prefab 与编辑器资产字段（2026-07-03）

Prefab 不属于单个策略节点字段，而是编辑器级资产库数据。当前版本通过：

```text
levelEditor.customPrefabs
```

持久化，并通过 EventBus / Patch / AI Sync 记录 `prefab_save`、`prefab_delete`。

压缩原则：

- `prefabData.items[*].dx/dy` 表示相对锚点坐标，不能裁剪。
- `anchorMode = "first_selected"` 用于说明放置语义；如果目标项目有旧 prefab 数据，可兼容缺失字段，但新数据应保留。
- `objectCount` 可从 `items` 推导，但用于 UI 列表展示，建议保留。
- `texLayers`、`effects`、`triggerStrategy`、`executorStrategy` 内部仍遵循各自字段的默认值补全规则。
- 多选保存依赖 `multiSelectOrder`，这不是导出字段，但会影响生成 prefab 时的锚点选择。

迁移接收端不得把 Prefab 当作普通 object patch 处理；它是 meta/editor asset 级操作。
