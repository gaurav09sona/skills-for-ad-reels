# GSAP 动效层（本 lab 版新增）

> 这是 `web-video-presentation` 的**临时融合版**新增的一份参考。
> 原 skill 只允许 CSS keyframes；本版在**满足确定性契约**的前提下解锁 GSAP。
> 写章节时：先读 `CHAPTER-CRAFT.md`，需要用到下面四类效果时再读本文件。

---

## Part 0 · 为什么能用（确定性契约，先读这段）

这套流水线不是"录屏"，是**逐帧确定性渲染**：渲染器把动画暂停，逐帧 seek 到
指定时刻再截图。所以**任何动画都必须可被外部 seek**，否则画面不可复现。

**GSAP 默认不满足这个条件** —— 它不在 `document.getAnimations()` 里，靠自己的
ticker 跑。实测（2026-08-05）：

```
document.getAnimations() 看到: {"total":1, "names":["slide"], "gsapTweens":3}
只 pause+seek WAAPI 到 800ms 时，GSAP 元素停在 x=345.68（墙钟跑到哪算哪）
正确的 t=0.8s 应该是   x=312.52
```

**补上 `gsap.globalTimeline` 的 pause + time() 之后**：

```
t=0.8s → x=312.516     t=1.6s → x=396.678     再跳回 t=0.8s → x=312.516  ← 一字不差
同一时刻两次截图 md5 完全一致 → 确定性成立
gsap.globalTimeline.duration() = 2.005s → 可用来核对「动画 ≤ 音频」预算
```

渲染器（`render-video.mjs`）和质检脚本（`qa-shot.mjs`）已经打好这个补丁：

```js
// 冻结：WAAPI + GSAP 双轨
await page.evaluate(() => {
  document.getAnimations().forEach((a) => a.pause());
  if (window.gsap) window.gsap.globalTimeline.pause();
});

// 逐帧 seek：两条轨都要走
await page.evaluate((ms) => {
  document.getAnimations().forEach((a) => (a.currentTime = ms));
  if (window.gsap) window.gsap.globalTimeline.time(ms / 1000, true);  // 秒，suppressEvents
  return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
}, t);
```

**已知的无害偏差（实测，不用管）**：章节时间轴是在 React 挂载时创建的，
在 `globalTimeline` 上的起点不是 0 而是 **23~33ms**（`globalDuration = 起点 + 时长`）。
所以逐帧渲染时动画整体晚 ≤1 帧（30fps 下 33ms 正好 1 帧），跨次加载抖动约 10ms（0.3 帧）。
预算核对因此偏保守（把这 30ms 算进动画时长），是安全方向。**不需要修**。

---

## Part 1 · 三条硬约束（违反 = 画面不可复现，必须重写）

### 1. 只能用 GSAP 的时间轴，禁止一切自走时钟

- ✅ `gsap.timeline()` / `gsap.to/from/fromTo` / `tl.to(..., position)`
- ❌ `setTimeout` / `setInterval` / 自己写 `requestAnimationFrame` 循环
- ❌ `gsap.ticker.add(...)` 里干活
- ❌ `repeat: -1` 无限循环 —— 渲染器测不出时长，且违反「禁持续闪烁」

理由：只有挂在 `globalTimeline` 上的 tween 才能被 `.time(t)` 精确定格。

### 2. 必须挂在 `useGSAP` 里，scope 到本章根节点

章节是 `step` 的纯函数，App 每步 remount（`key={ch.id}:step}`），所以
每步的 GSAP 时间轴都是**新建的**，不需要手动清理——但仍必须用 `useGSAP`，
它负责 revert（尤其 SplitText 会改 DOM，不 revert 会残留）。

```tsx
import { useRef } from "react";
import { useGSAP } from "@gsap/react";
import gsap from "gsap";

export default function Chapter({ step }: ChapterStepProps) {
  const root = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    const tl = gsap.timeline();
    tl.from(".cd-title", { opacity: 0, y: 28, duration: 0.5 }, 0);
    // ...
  }, { scope: root, dependencies: [step] });   // ← scope 必须给，dependencies 必须带 step

  return <div className="cd-scene" ref={root}>…</div>;
}
```

- `scope: root` —— 选择器只在本章内匹配，天然满足「章节物理隔离」
- `dependencies: [step]` —— 换 step 重建时间轴
- **不要**在组件外调 `gsap.to()`（模块级副作用会在 seek 时错位）

### 3. 动画总时长仍必须 ≤ 该 step 的口播时长

规则没变，只是**测法多一条**。渲染器取：

```
maxEnd = max( WAAPI 各动画 delay+duration , gsap.globalTimeline.duration()*1000 )
```

写完自己心算一遍：时间轴上最后一个 tween 的 `position + duration` 是多少秒。
`qa-shot.mjs` 会逐 step 报「动画 X s / 音频 Y s」，超了会标 ⚠️。

---

## Part 2 · 四类用法 cookbook（只在这四类上用 GSAP）

> **简单入场继续用 CSS keyframes**（fade / rise / pop）。
> GSAP 只用来做 CSS 做不了或做得很别扭的四类。混用完全没问题——
> 两条轨渲染器都会 seek。

### A. DrawSVG —— 线条自绘（替代手写 stroke-dasharray）

**痛点**：手写 `stroke-dasharray: 900` 要猜路径长度，猜错线就画不出来／画一半。

```tsx
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
gsap.registerPlugin(DrawSVGPlugin);

tl.fromTo(".cd-arc",
  { drawSVG: "0% 0%" },
  { drawSVG: "0% 100%", duration: 0.64, ease: "power2.out" }, 0.3);
```

- 前提：路径必须有可见 `stroke` + `stroke-width`（token 走 `var(--accent)`）
- 值是**可见区段**不是进度：`"20% 80%"` = 两头留空
- 擦除反过来写：`{ drawSVG: "100% 100%" }`
- 多段路径优先拆成多个单段 `<path>`

> 🔴 **零长度起笔 + 圆头描边 = 画面上挂一个可见圆点**（实测，两章复现）
>
> 从**中心向两头**画（`drawSVG: "50% 50%"` → `"0% 100%"`）时，起笔前那段时间
> 路径长度为 0，而 `stroke-linecap: round` 会把它渲染成一个实心圆点，
> 就那么静静挂在画面正中好几秒。QA 只截终态，**看不出来**。
>
> 解法：CSS 基线 `opacity: 0`，时间轴上起笔那一刻 `tl.set(el, {opacity:1}, at)`：
>
> ```ts
> tl.set(".x-ray", { opacity: 1 }, 3.0)
>   .fromTo(".x-ray", { drawSVG: "50% 50%" }, { drawSVG: "0% 100%", duration: 0.32 }, 3.0);
> ```
>
> 从**一端**画（`"0% 0%"` → `"0% 100%"`）**不会**有这个问题，实测起笔干净，不用处理。
>
> ⚠️ 引申：**QA 脚本只截每步的动画终态**。凡是"过程中才会出现的瑕疵"
> （零长度圆点 / 飞行中被裁切 / 中途重叠 / morph 拧麻花）终态图一律看不见。
> 用了 GSAP 的 step **必须额外抽几张中途帧**目检，别只看终态就放行。

### B. SplitText —— 逐字 / 逐词 / 逐行揭示（本片最大的观感升级）

**痛点**：整块标题 fade 进场 = "像 PPT" 的头号来源。

```tsx
import { SplitText } from "gsap/SplitText";
gsap.registerPlugin(SplitText);

useGSAP(() => {
  const split = SplitText.create(".cd-hero", { type: "chars", aria: "auto" });
  gsap.from(split.chars, {
    opacity: 0, y: 24, stagger: 0.035, duration: 0.42, ease: "power3.out",
  });
}, { scope: root, dependencies: [step] });
```

**中文注意**：

- 中文没有空格，`type: "chars"` 直接按字拆，正好是想要的效果
- 拆 `lines` 时中文断行不稳，**优先 `"chars"` 或 `"words, chars"`**
- **必须等字体加载完再拆**，否则字宽变化导致跳动：本项目渲染器已 `await document.fonts.ready`，
  章节内再保一道：`autoSplit: true` + 动画写在 `onSplit()` 里
- stagger 别贪：**一屏标题 ≤ 12 字时 stagger 0.03~0.05；超过 12 字降到 0.015~0.025**，
  否则光揭示就吃掉 1s+ 预算
- 大段正文**不要**逐字，只对 hero 标语用

### C. MorphSVG —— 形状变形（讲"同一根骨架"类内容的杀手锏）

**痛点**：旧图淡出 + 新图淡入，观众看到的是"换了张图"；本该是"它变成了那个"。

```tsx
import { MorphSVGPlugin } from "gsap/MorphSVGPlugin";
gsap.registerPlugin(MorphSVGPlugin);

// 起止形状都放在 svg 里，目标形状 <path> 设 opacity:0 当模板
tl.to("#shape-from", { morphSVG: "#shape-to", duration: 0.8, ease: "power2.inOut" });
```

- `<circle>/<rect>` 先 `MorphSVGPlugin.convertToPath("circle, rect")`
- 变形出现拧麻花：加 `morphSVG: { shape: "#to", shapeIndex: N }`，
  先用 `shapeIndex: "log"` 跑一次看 console 给的值再写死
- 中途出现折角：试 `type: "rotational"` 或 `curveMode: true`

> 🔴 **DrawSVG × MorphSVG 冲突（实测踩到）**：DrawSVG 是靠往 path 上写
> `stroke-dasharray` / `stroke-dashoffset` 实现的。**同一条 path 先 draw 再 morph**，
> 变形后路径变长，而 dasharray 还是旧长度算的 → 线被切成虚线碎片。
>
> 解法二选一：
> - 要变形的 path **别用 DrawSVG**，入场改用 `scaleX` + `svgOrigin` 伸展
> - 或者 draw 和 morph 用**两条不同的 path**（一条画完淡出，另一条接手变形）
>
> 另外 DrawSVG 用圆头描边（`stroke-linecap: round`）时端点会溢出 viewBox，
> 给 svg 加 `overflow: visible`，否则端点被裁掉。

### D. Flip —— 布局状态迁移（做"上一步灰化保留 + 新项亮起"）

**痛点**：skill 要求的核心叙事手法，现在靠两套 class 硬切，位置是"跳"过去的。

```tsx
import { Flip } from "gsap/Flip";
gsap.registerPlugin(Flip);

const state = Flip.getState(".cd-item");
// 改 DOM / 换 class（缩小、移到侧边、灰化）
Flip.from(state, { duration: 0.6, ease: "power2.inOut", absolute: true });
```

- 本项目每步 remount，所以 Flip 更适合**同一 step 内**的位置迁移，
  或用 `data-flip-id` 在同章相邻元素间做视觉连续
- 跨 step 的连续感优先用「同一元素 + 不同 step 的不同 tween」实现，别硬上 Flip

> 🔴 **Flip 在这条流水线上的两个必死参数（实测踩到，两章独立复现）**
>
> 渲染器用 `globalTimeline.time(t, true)` —— 第二参 `true` 是 **suppressEvents**，
> 所有 GSAP 回调（`onComplete` / `onStart` / `onUpdate`）**永远不会触发**。
> 于是：
>
> | 参数 | 后果 |
> |---|---|
> | `Flip.from(state, { absolute: true })` | 它靠 `onComplete` 把元素从 `position:absolute` 收回正常流。回调不触发 → **元素被永久钉在起点**，且容器中途塌成 0 高、整屏内容上跳 |
> | `Flip.from(state, { paused: true })` 再 `tl.add(...)` | 子时间轴被 add 进父轨后**仍然是暂停的**，整段迁移根本不播 |
>
> 正确写法——直接把 Flip 返回的时间轴 add 进父轨，不传这两个参数：
>
> ```ts
> const state = Flip.getState(chip);
> // …改 DOM / 换 class…
> tl.add(Flip.from(state, { duration: 0.78, ease: "power2.inOut" }), 3.62);
> ```
>
> **推论（适用于所有插件，不只 Flip）**：任何**靠回调收尾**的写法在这条流水线上都不成立。
> 动画的每一个时刻都必须是 `time(t)` 的纯函数。需要"结束后置某个状态"就
> 在时间轴末尾再挂一个 `tl.set(...)`，不要写 `onComplete`。

> 🔴 **`Flip.from` 默认 `clearProps: true`**：跑完会抹掉行内 transform，
> 加上 `globalTimeline.autoRemoveChildren` 会摘掉跑完的子轴 —— 所以
> **"跨过时间轴末尾之后再往回 seek"** 会让 Flip 元素永久停在终态。
>
> 好消息：**渲染器是单调向前 seek 的**（每步 reload → 0 → end），
> 这条路径下 Flip 完全正常，实测 md5 一致。所以 Flip 可用，
> 但**别在自己的调试脚本里来回 seek** 然后误判它坏了。
> 拿不准就跑 `node scripts/qa-motion.mjs --chapter=<id>`（单调向前采样，与渲染器同款）。

> 🔴 **StrictMode 下 `useGSAP` 的 effect 会跑两次**，而 `classList.add()`
> 这类 DOM 改动**不会**被 gsap context 还原。于是第二次 `Flip.getState()`
> 拿到的已经是「改完之后」的布局 → 前后无差异 → **Flip 静默不播**，
> 而终态截图完全正常，QA 看不出来。
>
> 修法：**取 state 前先显式复位到起始状态**，让整段逻辑可重入：
>
> ```ts
> el.classList.remove("is-picked");      // ← 先复位
> const state = Flip.getState(el);
> el.classList.add("is-picked");
> tl.add(Flip.from(state, { ... }), at);
> ```

> ⚠️ **`flex: 1 1 0` 会让 Flip 的宽度动画完全失效** —— Flip 写的是 inline
> `width`，而 `flex-basis: 0` 时 width 被忽略。要 Flip 动宽度就改成
> `flex: 0 0 auto` + 显式 `width`。

> 🔴 **`fromTo` 默认 `immediateRender: true`** —— 起始态会在 **t=0 就被渲染**，
> 哪怕这个 tween 排在时间轴 3 秒处。于是「本该 3 秒后才出现的东西」从第一帧
> 就以起始态挂在画面上（半透明幽灵 / 已经亮着的光环 / 提前缩成 0 的元素）。
>
> **终态截图完全正常，只有中途帧看得出。** 排在 0 位置以外的 `fromTo` 一律加：
>
> ```ts
> tl.fromTo(el, {opacity:0}, {opacity:1, duration:.4, immediateRender:false}, 3.0);
> ```

> 🔴 **`.from()` 与 CSS 初始值撞车 = 动画根本不动**（实测一章里 7 条分割线全废）
>
> CSS 里写了 `transform: scaleX(0)`，时间轴又写 `.from(el, {scaleX: 0})` ——
> 那是从 0 到 0，什么都不会发生，而且**终态图正常**（终态本来就是 CSS 的值）。
>
> 规则：**元素的静止态由 CSS 定，入场用 `fromTo` 明确写清两端**，
> 不要让 `.from()` 去猜"终点是 CSS 里那个值"。

**其它已知交互坑**：

- Flip 起点元素若自带 CSS 入场位移（`translateY` 之类），飞行起点会偏移 → 起点元素改成纯 fade
- 容器有 `clip-path` / `overflow:hidden` 会把飞行中的元素裁掉 → 沿途容器显式 `overflow: visible`
- GSAP 要写 `y` / `scale` 的元素，别再用 CSS `transform: translateX(-50%)` 居中
  （两边抢同一个 transform）→ 改用 GSAP 的 `xPercent: -50` 统一管

### 其它顺手的（不额外读文档也能用）

- `CustomEase.create("brand", "M0,0 C0.2,0 0.1,1 1,1")` —— 主题级缓动性格
- `stagger: { each: 0.04, from: "center" }` / `{ grid: [3,3], from: "edges" }`
- `gsap.utils.mapRange / clamp / snap` —— 算位置比手写数字稳

---

## Part 3 · 反模式（本 lab 版新增的红线）

- ❌ 为了用 GSAP 而用 —— 简单 fade/rise 用 CSS 更省事，混用不扣分
- ❌ 一章 N 步全用 SplitText 逐字 —— 会变成新的"同一种入场动画"，
  照样触发 CHAPTER-CRAFT 的「不同 step 主导动作必须不一样」
- ❌ `repeat: -1` 呼吸 / 闪烁 / ken burns —— 原 skill 的反 AI 味条款依然生效
- ❌ 用 GSAP 改颜色去绕开 token 契约 —— 颜色仍然只能来自 CSS 变量，
  要动色写 `gsap.to(el, { "--local-x": ... })` 或直接切 class
- ❌ ScrollTrigger / ScrollSmoother / Draggable —— 本项目**没有滚动、不可交互**，
  用了必然出错

---

## Part 3.5 · 装配（新项目照抄）

```bash
npm i gsap @gsap/react
```

`src/lib/motion.ts`（插件集中注册 + 挂 window，**必须有**）：

```ts
import gsap from "gsap";
import { useGSAP } from "@gsap/react";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
import { Flip } from "gsap/Flip";
import { MorphSVGPlugin } from "gsap/MorphSVGPlugin";
import { SplitText } from "gsap/SplitText";
import { CustomEase } from "gsap/CustomEase";

gsap.registerPlugin(useGSAP, DrawSVGPlugin, Flip, MorphSVGPlugin, SplitText, CustomEase);

// 渲染器靠 window.gsap.globalTimeline 定格，不挂上去画面就不可复现
if (typeof window !== "undefined") {
  (window as unknown as Record<string, unknown>).gsap = gsap;
}

export { gsap, useGSAP, DrawSVGPlugin, Flip, MorphSVGPlugin, SplitText, CustomEase };
```

`App.tsx` 里 `import "./lib/motion";`（放在样式 import 之后）。
章节一律 `import { gsap, useGSAP, SplitText } from "../../lib/motion"`，
**不要**在章节里各自 `registerPlugin`。

> GSAP 3.13 起全部插件免费（含 SplitText / MorphSVG / DrawSVG），
> 直接走公共 npm 包，**不要**配 GreenSock 私有 registry 或 auth token。

---

## Part 4 · 完工自检增补项（并入 CHAPTER-CRAFT Part 7）

- [ ] 所有 GSAP 动画都在 `useGSAP` 里，带 `scope` + `dependencies: [step]`
- [ ] 没有 `setTimeout` / `setInterval` / `gsap.ticker` / `repeat: -1`
- [ ] `npx tsc --noEmit -p tsconfig.app.json` 通过
- [ ] `node scripts/qa-shot.mjs --chapter=<id>` 全 step 无 ⚠️ 超时
- [ ] 同一 step 连跑两次 QA 截图 md5 一致（确定性）
- [ ] **`node scripts/qa-motion.mjs --chapter=<id>` 无「中段疑似静止」** ——
      这一条专门抓终态截图看不出的问题（Flip 静默不播 / 零长度圆点 /
      飞行中被裁 / morph 拧麻花）。**只跑 qa-shot 不够。**
- [ ] 用了 Flip / MorphSVG / 位移飞行的 step，**额外抽几张中途帧 Read 目检**
- [ ] SplitText 用了的地方，中文没有出现断字错行
