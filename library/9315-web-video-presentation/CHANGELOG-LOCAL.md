# 本地补丁记录（CHANGELOG-LOCAL）

> **上游**：`ConardLi/garden-skills` 的 `web-video-presentation` **v1.2.2**
> **本仓库版本**：`1.2.2+local.3`（2026-08-05）
> **完整说明（含"可分享化"那批改动）**：见仓库根目录 `docs/PATCHES.md`
> 🔴 **上游若有更新，不能直接覆盖** —— 先 diff 备份与新版，再把下面每条补丁重新贴上去。

补丁来自 2026-08-05 用本 skill 重做《Agent Harness 第 01 讲》（15 章 81 步）+ 一轮
3 章对照实验的实测，每一条都有踩坑记录。

---

## A. 纯 bug 修复（无取舍，上游本身就是错的）

| # | 文件 | 问题 | 后果 |
|---|---|---|---|
| 1 | `templates/src/styles/base.css` | 圆角梯度缺 `--r-lg` 这一级 | `pastel-dream` 的 `--r-card: var(--r-lg)` 解析失败，卡片圆角回退 |
| 2 | `templates/src/App.tsx` | `tokens.css` 在 `base.css` **之前** import，两者都写 `:root` | 同优先级后者胜 → **主题的性格 token 被 base 默认值覆盖**。实测 13 个变量冲突，含 `--hero-num-weight`(800→400)、`--r-card`、`--shadow-stage`（浅色主题吃到深色主题的阴影） |
| 3 | `templates/src/App.tsx` | `key={ch.id}` 未带 step | 换 step 时子树不重挂载 → CSS 入场动画不重播（实时点击时画面是死的） |
| 4 | `templates/src/styles/fonts.css` | 只加载 13 个字体家族 | **17/23 个主题**的标题/正文字体从没被加载过，静默回退。已补 11 个（Plus Jakarta Sans / Space Grotesk / Caveat / Space Mono / Syne / Cormorant Garamond / EB Garamond / Outfit / Work Sans / Source Serif Pro）。剩 4 个（GT Sectra / Recoleta / Clash Display / Satoshi）不在 Google Fonts 上，属已知限制 |
| 5 | `references/CHAPTER-CRAFT.md` | 自检写的是 `npx tsc --noEmit` | 根 `tsconfig.json` 是 `files: []` + project references，该命令**检查 0 个源文件**。已改为 `npx tsc --noEmit -p tsconfig.app.json` |

## B. 契约补全

| # | 文件 | 内容 |
|---|---|---|
| 6 | 23 × `themes/*/tokens.css`、`base.css`、`references/THEMES.md`、`CHAPTER-CRAFT.md` | 新增**反相面**：`--surface-ink` / `--on-ink`（+ base 自动推导 `--on-ink-dim`）。原来主题只给 3 个浅色面，章节要做终端/代码块就去借 `--text` 当背景 → 浅色主题里砸出一块与主题无关的近黑。现在每个主题定义**自己色系的深色**（柔光梦=深鼠尾草 `#43564c`，牛皮纸=深棕 `#603d24`，深色主题直接用 `--shell`），对比度实测 7.0~19.8:1。并加了红线：**禁止拿 `--text` 当 background** |

## C. 纯增量（上游没有的东西）

| # | 文件 | 内容 |
|---|---|---|
| 7 | `templates/scripts/render-video.mjs` | **逐帧确定性渲染器**。上游只有录屏方案（RECORDING.md）。视口 2080×1280 时舞台 1:1，暂停动画→逐帧 seek→截图→ffmpeg 合成，帧率恒定与机器性能无关；音轨按「每步 mp3 + 200ms 尾距」拼接 |
| 8 | `templates/scripts/qa-shot.mjs` | 逐 step 定格**终态**截图 + 动画/音频预算核对 |
| 9 | `templates/scripts/qa-motion.mjs` | **中途帧探针**。每步采样 5 个时刻比 md5，抓「终态正常但中段根本没动」的动画。🔴 这条不是可选项 —— 实测至少 4 类缺陷终态完全正常：Flip 静默不播 / drawSVG 零长度圆点 / 飞行元素被裁 / morph 拧麻花 |
| 10 | `references/GSAP-MOTION.md` + `templates/src/lib/motion.ts` + `CHAPTER-CRAFT.md` 红线放宽 | **GSAP 动效层（可选）**，见下 |
| 11 | `references/ASSETS-GENIMAGE.md` + `SKILL.md` Checkpoint 第 4 问选项 d | AI 生图接入，白名单只有 3 类，带锁主题色的提示词模板 |

---

## 关于 GSAP 那一层（第 10 条）——**可选，别当成必须**

**能用的前提**：GSAP 不在 `document.getAnimations()` 里，渲染器必须**双轨 seek**
（`gsap.globalTimeline.pause()` + `.time(t, true)`）。实测只 seek 一条轨时 GSAP 元素
停在墙钟位置（`x=345.68`）而非目标时刻（`x=312.52`）。渲染器和两个质检脚本已打好补丁。

**它买到了什么**：DrawSVG 不用再猜路径长度（上游多章手写的 `stroke-dasharray` 与真实
路径长度差一个数量级 —— **那些线从来没"画"出来过**，是最后几帧整条突然冒出）；
SplitText 逐字揭示；MorphSVG 形变；Flip 布局迁移。

**它的边界（实测结论，别高估）**：2026-08-05 做过一次对照 —— 保持构图不变、只把 15 章
的动画从 CSS 换成 GSAP，成片逐帧比对**中位数差异 0.03/255，81 步里 42 步肉眼完全无法区分**。
**动画引擎不是观感的主要杠杆，构图才是。** 后来解除"不许改构图"重做 3 章，才出现一眼可辨的差别。

所以：**简单 fade / rise / pop 继续写 CSS，GSAP 只用在 DrawSVG / SplitText / MorphSVG /
Flip 这四类上。** 完整的确定性契约、四类 cookbook 和 **7 个实测踩过的坑**见
`references/GSAP-MOTION.md`。

---

## 验证记录

- 《Agent Harness 第 01 讲》15 章 81 步：真实 tsc 通过 · 81/81 步动画 ≤ 音频 ·
  **81/81 帧确定性双跑 md5 一致** · 81/81 步通过中途帧探针 · 15466 帧扫描无合成掉帧
- 3 章对照实验（第 1/6/15 章）：解除构图锁后重做，与原版并排可辨
- 工程留档：`~/aiProjects/程序员一人公司IP/05_工具制作/wvp-第01讲-柔光梦GSAP版/`、
  `wvp-lab验证3章/`
