# 视觉素材组件库 · 高频包（归藏家族）

讲解类视频常用的 13 个**内容形态**。它们是「简洁排版类·歸藏家族」的新成员——
不是新风格，是一批跨 clean 风格复用的「形」。视觉 DNA 抄自 v2.pdf（SPACE×GROK×X
视频设计系统），翻译进归藏纪律（字号字重耦合 + `--sp-*` 间距 + 预设调色板）。

> **何时读**：Step 6 给一张卡选内容形态时；Step 8 写这张卡前。
> **配套**：CSS 权威定义在 [`../styles/guizang-clean.css`](../styles/guizang-clean.css)；
> 渲染 demo + HTML 抬取源在 [`components-gallery.html`](components-gallery.html)（浏览器直接打开看效果）；
> 必须同时守 [`../styles/guizang-dna.md`](../styles/guizang-dna.md) 的铁律和
> [`../styles/guizang-checklist.md`](../styles/guizang-checklist.md) 的 P0。

---

## 一句话

过去卡片靠 agent 在 style DNA 里自由排内容形态，质量看发挥。这批组件把
「shape follows content」里的**形**做成了**有规格的成品**：内容命中某种形态
（趋势 / 占比 / 类比 / 对话…），直接抬一个组件进卡，质量地板锁死在 PDF 的硬规格上。

**只做 clean 家族（Swiss + Editorial 支柱）。** 组件只从归藏 token 上色，所以一个
折线图在 swiss 是 IKB 蓝、在 terminal 是磷光绿、accent 换 lemon 就是镉黄——自动同温。
要在 glass/nebula 等特效风格里用，是后续的事（本批不保证）。

---

## content → 组件 查表（按内容选形）

| 转录在讲… | 选这个组件 | key |
|---|---|---|
| 一个数随时间涨/跌（趋势） | 折线图 | `line-chart` |
| 几个离散量对比 / 谁是峰值 | 柱形图 | `col-chart` |
| 一个整体的占比构成（≤4 块） | 环形图 | `donut-chart` |
| 单个震撼数字（撑全屏的一个数） | 大数字 hero | `big-stat` |
| 「X 就像 Y」把陌生概念类比成熟悉物 | 类比框 | `analogy` |
| 「内部不可知 / 黑盒」input 进去 output 出来 | 黑盒图 | `blackbox` |
| 「A + B = C」概念由几部分组合而成 | 概念等式 | `concept-eq` |
| 「X 偏向 A 还是 B」一根轴两个极 | 光谱 | `spectrum` |
| 「看得见的只是一小部分」可见/隐藏比例悬殊 | 冰山 | `iceberg` |
| 两个方案 / 两个概念逐项对比 | 对照 | `versus` |
| 演示一条命令 / CLI 输出 | 终端 mock | `ui-terminal` |
| 展示一段 LLM 对话（问答） | 对话流 mock | `ui-chat` |
| 展示一段代码片段 | 代码 mock | `ui-code` |

> 找不到合适的形 → 回退到 clean fragment 自由排布（今天的默认行为）。别硬塞。

---

## 每个组件的规格 + 推荐动效

所有组件的 px 是 landscape 1920×1080 基准；竖屏按 card-contract 表缩放（标题 ×1.35 /
数字 ×1.40 / meta ×1.25），或用组件内已写好的 `clamp(min, Ncqi, max)` + 卡 `container-type:inline-size` 自适应。
推荐 `data-anim` 用现成 kinds（见 `card-contract.md` / `transitions-dev-motion.md`）；某 kind 未实现就退到 `settle`。

| key | 关键类（详见 guizang-clean.css） | 推荐 data-anim | 注意 |
|---|---|---|---|
| `line-chart` | `.line-chart` + 内联 SVG（`.lc-line/.lc-pt[.hot]/.lc-end`） | 线 `check-draw`（`.lc-line` 是 `<path>`）· 点 `fade-in` stagger · 末值 `digit-flip` | 1px hairline 轴 · 3px accent 线 round-join · 端点 r8 高亮 · mono 末端数字。每屏 1 主信息 + 2-3 数据点 |
| `col-chart` | `.col-chart/.col[.hot]/.bar/.cv/.clab` | 柱 `grow-y`（无则 `scale-pop`）stagger · 峰值 `digit-flip` | 柱高用内联 `height:NNpx`（按值/最大值 × 可用高度）· 峰值柱 `.hot` 上 accent · 顶 2px 圆角 |
| `donut-chart` | `.donut-chart/.dc-seg.s0-3/.dc-center/.dc-legend` | 环 `check-draw`（各 `.dc-seg` 是 circle，可 dash 绘入）· 中心 `digit-flip` · legend `lines-reveal` | ≤4 块，多了换柱 · 36px stroke · 中心 mono 800 accent · 段用内联 `stroke-dasharray`/`stroke-dashoffset` 排比例 |
| `big-stat` | `.big-stat/.bs-num/.u/.bs-cap` | 数 `digit-flip` · caption `settle` | 数字是「永远重 800」例外 · 巨号 accent + tabular-nums · 右 caption 左 2px accent rule |
| `analogy` | `.analogy/.an-card[.known]/.an-approx` | 左卡 `settle` · `≈` `scale-pop`/`blur-swap` · 右卡 `settle`（延迟） | 左未知（accent 边）右熟悉 · `≈` serif italic accent · 「就像」mono 副标 |
| `blackbox` | `.blackbox/.io-box/.bb-core/.br/.flow-arrow` | io `settle` · core `settle` · `?` `digit-flip`/`blur-swap` | 黑盒 dashed accent 边 + 四角 bracket（区别 hairline）· `?` 84px accent · 箭头 `.flow-arrow` 纯 CSS |
| `concept-eq` | `.concept-eq/.eq-term[.key]/.eq-op` | terms `settle` stagger · ops `fade-in` | 关键项 `.key` accent 边 · 运算符 serif italic accent · 横向居中等距 |
| `spectrum` | `.spectrum/.sp-axis/.tick/.sp-marker/.sp-pole.right` | 轴 `grow-x` · 极 `settle` · marker 顶部 `settle`（落下） | 1px 轴满宽 · 11 ticks · marker 倒三角 accent + mono 标签 · 右极 accent 强调 · marker 用内联 `left:%` |
| `iceberg` | `.iceberg/.ib-art`(SVG)`/.ib-row.vis/.hid` | tip `settle` · 水线 `grow-x` · 右行 `lines-reveal` | 水线 accent 虚线 · 上 10% 实 accent 尖 · 下 90% 虚线浅填 · 右栏可见(实点)/隐藏(空圈) |
| `versus` | `.versus/.vs-side[.b]/.vs-row/.vs-divider` | 两侧 `settle`（左右错峰）· `VS` `scale-pop` | 左右等宽 · 中竖线 + VS serif italic accent · 同序键值行行对齐 · 右方案 accent 边强调 |
| `ui-terminal` | `.ui-window.ui-terminal/.ui-bar/.prompt/.ui-cursor/.ui-meta` | 行 `fade-in` stagger · 光标静态 | 浅色面渲染（grey-1，IKB 蓝对比足）· 三灰点 + mono 标题 · `$` prompt accent · meta 尾 tokens/延迟/成本 |
| `ui-chat` | `.ui-window.ui-chat/.bubble.user/.bubble.ai` | 气泡 `settle` stagger（user→ai） | user 右对齐 accent 描边透明 · ai 左对齐 grey-1 填充无边 · 宽 ≤72% 留对侧呼吸 |
| `ui-code` | `.ui-window.ui-code/.code-line[.hot]/.tok-kw/.tok-str/.tok-com` | 行 `lines-reveal` · hot 行 accent 条 `grow-y` | 浅色面 · 行号 mono 右对齐 · keyword=accent / string=text-2 / comment=text-3 italic · 当前讲解行 `.hot` 左 2px accent |

---

## 怎么用（抬取工作流 —— 和 5 个 clean fragment 同一套）

1. **选形**：用上面查表，把组件 key 记到 storyboard 卡的 `componentKey` 字段（可选；缺省 = 不用结构组件，自由排）。
2. **抬 HTML**：从 [`components-gallery.html`](components-gallery.html) 复制该组件的 `<!-- COMP:<key> -->…<!-- /COMP:<key> -->` 块，换成本卡真实内容。
3. **嵌 CSS**：把 `guizang-clean.css` 里该组件用到的类规则**作用域化**进卡的 scoped `<style>`（即每条前缀 `.card[data-card-id="<id>"] `，和 swiss/minimal 等 fragment 完全一样的做法）。
4. **挂动效**：按上表给关键元素加 `data-anim-*`（一卡一个 crafted moment，别堆三个）。
5. **校验**：`node scripts/validate-clean-card.mjs <card.html>` 应 PASS；交付前对照 `guizang-checklist.md` P0。

## 人物安全（最高铁律，高于一切）

**卡片/组件只标注，永不盖住讲解人。** 人物在哪，组件就放到**互补空区**，并随段落
**动态变化**，绝不固定一个位置铺满全屏：

| 人物在 | 组件去 | zone |
|---|---|---|
| 右半屏（large/full-bleed PIP 偏右） | 左下 / 左侧 | `lower-third` / `side-panel`（左） |
| 左半屏 | 右上 / 右侧 | `side-panel`（右）/ 右上 |
| 不在画面（B-roll / 切素材） | 居中铺满 | `fullscreen` / `whiteboard-area` |
| 满屏讲解（强调脸） | **不放卡**，最多一条 `lower-third` 署名 | 留白 |

- 决策依据是 storyboard 的 `zone` + `videoTrack.bounds`（人物框）。组件 host 的 cardBounds
  **永远取人物框的补集**；同一支片子里这四态轮换 = 你看到的 `style-playground-dark.html` 的演示。
- 这条与 SKILL.md Step 6「Speaker presence」+ `card-contract.md`「keep the speaker's
  face clear」是同一条；组件不是例外——**任何组件叠在讲解人上时都必须先让脸**。
- 唯一可压到人物区的是刻意的「全屏 statement 拍」（极少用），且不能压脸。

## 护栏（这是「字体/间距不再出问题」的关键，必须守）

- **字号只走耦合带**：数字永远 800（tabular-nums）；mono 标签 ≥600 大写 + 字距 .18–.26em；巨标题细（Swiss 200/300）；正文 400–450。组件 CSS 已经写好，**别手动改 font 数值**。
- **间距只用 `--sp-*`**（8px 基线），禁手搓魔数 padding/gap。
- **配色只经 var**（`--accent`/`--ink`/`--text-2`…），禁内联自定义 hex；一卡一 accent 永不混。对比度：lemon/lime 底用黑字。
- **防溢出**：root `overflow:hidden + box-sizing:border-box`；文字块 `clamp()+max-width+overflow-wrap`；中文标题 ≤12 字/行。
- **纯 CSS + 线性 SVG，无 `<canvas>`/`<script>`**（动效全走 `data-anim`）。
