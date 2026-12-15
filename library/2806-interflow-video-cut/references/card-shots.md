# Card Shots（卡片分镜库）— whole-card choreography as compiler presets

从 pr-to-video 的 blueprint 层移植的"形状层"：**一张卡的整段多幕编排**（不是单元素
入场）做成 `build-timeline.py` 的编译预设。卡在 storyboard 里声明
`"shot": {key, slots, params}`，编译器展开成确定性 GSAP 多幕序列——丰富度锁在
预设里，不赌临场发挥，输出字节可复现。实现：`scripts/card_shots.py`。

**shot 与 beat 的关系**：shot 声明时接管该卡的 enter/life（beat 忽略并 WARN）；
exit 仍由 `transition` 管。shot 校验失败（未知 key / 缺必填槽）→ WARN + 回落 beat，
绝不打断构建。卡内其余元素仍可用 `data-anim-*`（含 `at-word`）叠加。

**三条烧进每个 shot 的纪律**（对应 card-contract 动效哲学）：
- **后 50% 揭示**：payoff 槽默认落在卡的后半；任何槽可用 `atWord` 改为踩说话人词时。
- **稳过弹**：power3/expo 为默认；每个 shot 至多一处 back.out 认可重音。
- **落定长读**：无 drift 尾巴，静止即结尾（呼吸帧是设计，不是缺陷）。

## 槽位语法（storyboard.json 内）

```json
"shot": {
  "key": "number-landing",
  "slots": {
    "number": "big-stat",                                  ← 元素 id
    "detail": { "id": "d1", "atWord": "自动化" },           ← 揭示踩词时
    "chips":  { "id": "c1", "atWord": "证据", "offset": -0.2 }
  },
  "params": { "from": 0, "to": 4118, "fmt": ",d" }
}
```

子元素型槽（items/chips/nodes/tokens/beats）作用于 `#id > *`（直接子元素）。
`atWord` 在**该卡窗口内**（允许 0.5s slip 前摇）解析第一次出现；找不到 → WARN +
用默认时刻。`offset` 秒级偏移（负值 = 提前起手，词点落定）。

## 七个分镜（key · 意图 · 签名动作 · 槽位）

| key | 用在 | 签名动作 | 必填槽 | 可选槽 | params |
|---|---|---|---|---|---|
| `number-landing` | 一个数字是主角（数据/规模/结果） | count-up **同时** scale 0.82→1 长大落位（value-scaled landing） | `number` | kicker/label/underline/detail/chips | `from`/`to`/`fmt`（count-up 数值） |
| `list-cascade` | 清单/证据/枚举 | 子项 stagger 自组装，**默认压中后段**（不开场倾倒） | `items` | kicker/title/badge | `stagger`(0.35) |
| `quote-hold` | 金句/留白——**呼吸帧** | 唯一一次克制入场（blur 1.1s）→ 长时间死静读 | `quote` | attribution | — |
| `compare-split` | 左右对比/前后对照 | 镜像开书：左右带 rotationY ±16° 从两翼合入，verdict 最后落 | `left`,`right` | verdict | — |
| `mechanism-draw` | 机制图/结构讲解 | **画线连点**：edges stroke 先画，nodes 逐拍 spring，label 后半读入 | `nodes` | center/edges(svg)/label | `edgesAt`(0.7) |
| `token-cycle` | 固定句式换词 hook（"动效可以是 __"） | 固定行不动，变量槽硬切换词，末词驻留+下划线 accent | `tokens` | line/accent | **`count`（必填=子元素数）**、`cadence` |
| `headline-stack` | 多拍宣言/递进主张 | 逐拍飞入→硬清场→下一拍，末拍驻留，payoff 弹出 | `beats` | payoff | **`count`（必填=子元素数）**、`cadence` |

## 卡片 HTML 侧的配合（每个 shot 的 DOM 契约）

- **通用**：槽元素只需要 id；入场态由 fromTo immediateRender 兜住（无需 CSS 藏）。
- `token-cycle` / `headline-stack`：tokens/beats 容器内子元素**绝对定位堆叠**
  （`position:relative` 容器 + 子元素 `position:absolute; inset:0`），`params.count`
  必须等于真实子元素数（编译期读不到 DOM）。
- `compare-split`：left/right 必须是**同一父元素**的两个孩子（编译器给父级设
  perspective）。
- `mechanism-draw`：edges 槽是 `<svg>` 容器，内含 `<path>`（stroke 必须设）。
- `number-landing`：number 元素文本会被 count-up 重写（`__fmt` 格式化，shell 自带）。

## 内容 → 分镜 默认表（进 storyboard 时查）

| 卡片内容是… | 用 |
|---|---|
| 一个数字/规模/增长 | `number-landing`（chips 装佐证） |
| 3-6 条并列证据/要点 | `list-cascade` |
| 金句 / 需要喘息的节点 | `quote-hold`（同时登记进 `direction.heldCards`） |
| 新旧对比 / A vs B | `compare-split` |
| 原理 / 流程 / 结构 | `mechanism-draw` |
| 开场 hook 的句式游戏 | `token-cycle` |
| 递进式三连主张 / 收尾宣言 | `headline-stack` |

普通叙述卡不需要 shot——beat（settle/hold/…）就够；shot 留给**值得编排的节点**，
一片 2-4 个为宜（其余用 beat，节奏才有对比）。

## 导演块（direction · opt-in 全片呼吸检查）

storyboard 顶层可加：

```json
"direction": { "seam": "slip", "heldCards": ["card-03"] }
```

存在 direction 块时 `build-timeline.py` 追加 stderr 提醒（不硬失败）：
- **前铺后冻**：≥4s 的卡把全部揭示挤在前 30% → WARN（用 at-word 或 shot 摊到后半）；
- **构图轮换**：相邻两卡 beat+zone 完全相同（且都无 shot）→ WARN（≥3 种构图轮换，
  相邻永不重复）；
- **呼吸帧**：≥5 卡的片没有任何 hold / quote-hold / heldCards → WARN；
- **heldCards 纯度**：登记为呼吸帧的卡带冲击动效或 >2 个 anim → WARN。

## 词时触发（data-anim-at-word · shot 之外也可用）

任何 `data-anim` 元素都可加 `data-anim-at-word="短语"`（+ 可选
`data-anim-at-word-offset="-0.4"`）：编译器从 `transcript.json` 词级时间戳解析
**该卡窗口内**该短语第一次被说出的时刻，覆盖 `data-anim-at`。这是 pr-to-video
只能靠 TTS 估算的"读到即出"，我们用真实 ASR 词时做到帧级精确。找不到 → WARN +
回落 `data-anim-at`。同理 `videoPunch` 接受字符串条目（`"videoPunch": ["私信"]`）
——镜头推近落在说话人说出该词的瞬间。

**前提**：Step 5 修 transcript 时**words[] 也要修**（不只 segments）——词级索引
读的是 words[]；一对一错字（如 私您→私信）必须同步改，否则词时解析找不到。
