# distill-figure

**为任意主题绘制 Distill 级交互图 —— 并且自带"验证图真的能交互"的构建闭环。**

[English →](README.md) · [在线画廊 →](https://unumbrela.github.io/distill-figure/)

灵感来自 [Distill](https://distill.pub) 的交互式配图（如
[图神经网络导论](https://distill.pub/2021/gnn-intro/)、
[动量为什么有效](https://distill.pub/2017/momentum/)、
[高斯过程可视化](https://distill.pub/2019/visual-exploration-gaussian-processes/)）。
本仓库把这套视觉与交互语言打包成三件可复用的东西：

1. **零构建组件库**（`lib/`）—— d3 v7 ES 模块，一个 `<script type="module">` 即用，
   无打包器、无框架。联动高亮视图、图/矩阵/token 序列、等高线场、置信带、
   播放器、滑块、tab、tooltip、Vega-Lite 图表封装。
2. **设计参考**（`references/`）—— 让图"像 Distill"的设计原则、5 种可组合的图形原型、
   以及质量检查清单。
3. **验证工具链**（`tools/`）—— `render.py` 在三档宽度 + hover 状态下自动截图；
   `probe.py` 对真实标记驱动**真实的** hover/click/拖拽/控件事件，报告 DOM 是否响应。
   "只是看起来对"的图过不了关。

它同时是一个 [Claude Code](https://claude.com/claude-code) **skill**：验证闭环正是为
"看不见自己输出"的 AI agent 设计的，让它也能稳定产出精致、真正可交互的图。
人类用户获得同一套组件和同样的质量保证。

## 画廊

| | |
|---|---|
| ![动量](docs/shots/momentum.png) **最优化** —— 等高线地形上梯度下降 vs 动量赛跑，点击换起点（[html](examples/repro-momentum.html)） | ![高斯过程](docs/shots/gp.png) **高斯过程** —— 真实 Cholesky 数学，点击画布添加观测点（[html](examples/repro-gp.html)） |
| ![SIR 网络](docs/shots/sir-network.png) **流行病学** —— 接触网络上的 SIR 传播与曲线联动（[html](examples/sir-network.html)） | ![贝叶斯检测](docs/shots/bayes-test.png) **概率** —— 用 1000 个可点击的"人"讲基率谬误（[html](examples/bayes-test.html)） |
| ![马尔可夫链](docs/shots/markov-chain.png) **马尔可夫链** —— 图 ⇄ 转移矩阵联动高亮（[html](examples/markov-chain.html)） | ![文本即图](docs/shots/text-as-graph.png) **文本即图** —— 输入句子，邻接矩阵实时重建（[html](examples/repro-text-as-graph.html)） |

以上每张图都是确定性的（固定随机种子）、响应式的（380px → 1100px），并通过交互探测。

## 快速开始

图就是纯 HTML + ES 模块，只需要一个静态服务器：

```bash
git clone https://github.com/unumbrela/distill-figure
cd distill-figure
python3 -m http.server
# 打开 http://localhost:8000/ （画廊）或 /examples/<任意>.html
```

做自己的图：复制 `templates/figure.html`，把 `lib/` 放在旁边，组合组件即可。
最小的"图 ⇄ 矩阵"联动图约 30 行，见模板。

### 验证它（大多数图表库跳过的一步）

```bash
pip install playwright   # 复用系统 Chrome，无需下载浏览器

python3 tools/render.py examples/markov-chain.html --root .   # 三档宽度 + hover 截图
python3 tools/probe.py  examples/markov-chain.html --root .   # 驱动真实事件，报告 ✓/✗
```

`probe.py` 会悬停/点击真实标记（d3 节点、矩阵格、Vega 标记）、把每个控件翻转到
**不同的**值、编辑文本输入框、点击未激活的 tab——如果图上完全没有交互面，它会大声报错。

### 作为 Claude Code skill 使用

```bash
git clone https://github.com/unumbrela/distill-figure ~/.claude/skills/distill-figure
```

然后对 Claude Code 说"给我画一张关于 X 的 Distill 风格交互图"。skill（`SKILL.md`）
会指导 agent 用组件库构建、截图自评、对照质量清单迭代、并在宣称完成前跑交互探测。

## 组件一览

| 模块 | 提供什么 |
|---|---|
| `figure-kit.js` | 设计 token 与调色板、可种子化随机数、响应式 SVG 约定、d3-jetpack 式便捷 API |
| `linked-highlight.js` | 多视图联动高亮背后的共享 hover/select 状态 |
| `graph-view.js` | 节点-边图：环形/力导向布局、拖拽、邻居强调、tooltip |
| `matrix-view.js` | 邻接矩阵/热力图/图标阵列，联动高亮 + tooltip |
| `token-strip.js` | "句子变药丸"idiom，与矩阵联动 |
| `plot-view.js` | 连续数学：等高线场、置信带、轨迹、点击画布直接操纵 |
| `connectors.js` | 跨面板（甚至跨 CSS-3D 变换）的动画箭头 |
| `controls.js` | 播放/步进/拖动播放器、滑块、按钮、tab |
| `editable-input.js` | 输入 → 实时重算 |
| `charts.js` | Vega-Lite 散点/折线/柱状/箱线，默认可交互，带 brush/zoom/联动回调 |
| `annotate.js` | 手绘感弧线标注箭头 |
| `tooltip.js` | 全页共享的浮动详情卡 |

## 五种图形原型

1. **联动多视图** —— 同一对象的两种以上表示，同步高亮（*旗舰*）
2. **步进/播放/拖动** —— 让读者以自己的节奏看过程展开
3. **可编辑输入** —— 改变原因，观察结果
4. **统计面板** —— 散点/曲线 + 刷选驱动其他视图
5. **连续函数/场** —— 可以直接在图上操纵的地形与置信带

它们可以自由组合：最丰富的图 = #3 喂给 #1，上面再加一个 #2 播放器。
详见 [`references/archetypes.md`](references/archetypes.md)。

## 致谢

- 图形语言的灵感来自 [Distill](https://distill.pub)（CC-BY）；本仓库所有代码均为对其
  *idiom* 的独立从零实现。
- 基于 [d3 v7](https://d3js.org) 与 [Vega-Lite](https://vega.github.io/vega-lite/)。
- 标注箭头灵感来自 Adam Pearce 的 swoopy-drag（MIT）。

## 许可

[MIT](LICENSE)
