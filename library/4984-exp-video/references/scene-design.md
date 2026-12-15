# 镜头画面构成设计（多元素 · VOX 动画导向）

> 定位：介于导演分镜（director-guide.md 的镜头设计卡）与出图执行
> （local-comfyui-pipeline.md）之间——回答"一个镜头里的多个元素如何设计、
> 如何分别生成、如何组织成可供 VOX 动画使用的图层资产"。

## 一、从镜头设计卡到元素清单

一个镜头的画面 = **1 张背景板 + N 个独立元素层**（N ≤ 4，克制是硬纪律）。

拆分原则：

- **会动的才独立**：凡是动画中需要单独入场、位移、强调（放大/高亮）的对象，
  必须是独立元素层；静止且与背景融为一体的装饰，并入背景板一次生成。
- **一个元素一个对象**：人物是人物、物品是物品，不让模型把两个对象画进同一层
  （抠图会黏连，动画无法分别驱动）。
- 常用元素类型：`character` 人物｜`prop` 关键物品｜`env` 环境块（机房、校园）｜
  `deco` 大色块/箭头类装饰（简单几何装饰优先 Remotion 代码画，不出图）。
- **绝不入图的内容**：数据、图表、地图、标注箭头、高亮框、字幕、微观小字——
  这些永远是 Remotion 代码层（核心原则 1、3）。

## 二、布局规划（动画先行，不是先画后摆）

先设计动画，再决定出图：

1. **网格落位**：按 12 列网格给每个元素定 `x / y / target_w / rotation_deg / z`
   （前后关系）。人物通常 0.25–0.45 画布宽，视觉重心偏左或偏右，忌全部居中堆叠。
2. **入场编舞**：元素依次定格弹入（`steps()` 缓动，间隔 8–10 帧）。
   **入场顺序 = 叙事顺序**：旁白先讲谁，谁先入场；背景板始终最先就位。
3. **每层一个动作**：元素入场后只保留微颤（±4px）或轻微视差（1.0→1.05），
   不再做第二次位移（核心原则 3：一个镜头只讲一个动作）。
4. `shot_layout.json` 是**唯一事实源**：合成预览（composite_shot.py）与
   Remotion LayeredScene 都读它，改布局只改这一个文件。

```json
{
  "canvas": [1664, 928],
  "layers": [
    {"name": "env",       "x": 1130, "y": 320, "target_w": 830, "rotation_deg": -1.5},
    {"name": "character", "x": 500,  "y": 520, "target_w": 700, "rotation_deg": 1.0},
    {"name": "prop",      "x": 1160, "y": 740, "target_w": 600, "rotation_deg": 2.0}
  ]
}
```

`x/y` = 元素中心点画布坐标；`layers` 数组顺序即 z 序（越后越上层）。

## 三、元素资产规格（统一标准，取代插件时代旧规格）

| 层 | 生成方式 | 规格 | 内容纪律 |
|---|---|---|---|
| 背景板 | `comfy_qwen_layer.py`（不加 --isolated） | 1664×928 opaque PNG | 纯纸底+网格+色块+环境氛围；**不含人物、道具、小字**；大标题文字可让 Qwen 直出（已验证可靠） |
| 元素层 | `comfy_qwen_layer.py --isolated` | 同尺寸出图 → SAM 抠图 → RGBA PNG | 纯色羊皮纸底上的孤立单主体；**保留撕纸白边**（VOX 拼贴感的来源） |
| 图表/文字/地图/标注 | 不生成图像 | Remotion React/SVG | 数字只来自剧本"关键数据清单" |

## 四、出图与拆分流程

1. **整帧定稿（可选但推荐）**：先出一版整帧关键帧确认构图与风格，
   用户确认后再拆层——避免 4 层全部返工。
2. **逐层出图**：背景板 + 各元素层（`--isolated`）。批量执行用
   `scripts/shot_batch.py`，不要逐张手动。
3. **抠图合成**：`scripts/composite_shot.py --shot-dir <镜头目录>`
   自动完成 SAM 抠图、按 `shot_layout.json` 合成 `composite.png` 预览，
   并在 `_check/` 留 mask 检查图。
4. **返修规则**：单元素不满意**只重出该元素**（换种子重跑该层），
   不重出整镜；背景板与元素的返修互不影响。

## 五、交接 Remotion

每个镜头目录的交付物（命名约定固定，LayeredScene 按此消费）：

```
shots/shot_01/
  background.png        背景板
  <element>.png         元素原图（隔离底）
  <element>_cut.png     抠好的 RGBA 元素层 ← Remotion 用这个
  shot_layout.json      布局事实源（位置/缩放/旋转/z 序/画布）
  composite.png         合成预览（验收用，不进 Remotion）
  _check/               mask 检查图
```

- LayeredScene / FloatLayer 按 `shot_layout.json` 逐项摆放，
  入场帧 = 该元素在 layers 中的序号 × 8–10 帧。
- 验收时对照 `composite.png` 与 Remotion 抽帧：位置、遮挡关系必须一致。
