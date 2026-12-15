# 04 Remotion 动画实现

## 项目骨架

- `src/data/novelBeats.ts`：内容、章节、阶段、字幕和时长。
- `src/compositions/CodexNovel.tsx`：场景、人物、图解、字幕和 BGM。
- `public/presenter-minimax/`：角色动作 PNG。
- `public/bgm/`：固定音乐。
- `public/audio-novel/`：每个 beat 的语音。

## 动画组件

- `Reveal`：按 stage 判断进入时机，使用 `spring` 和 `interpolate`。
- `SketchBox`：统一黑色线稿、纸张填色和轻微手绘旋转。
- `HandArrow`：使用 SVG path 的 `strokeDashoffset` 从起点画到箭头尖端。
- `Underline`：只画在目标文字基线下方，不穿过文字主体。
- `Presenter`：角色在左右安全边缘之间移动，每个 beat 更换动作素材。
- `CaptionBar`：固定高度，动态字号，黑色描边，防止长句溢出。

## 逐步累积的关键

同一 chapter 的多个 beat 必须复用同一张画布。`stage > at` 时元素保持 `opacity: 1`，只有 `stage === at` 时执行进入动画。这样观众会看到“正在画出来”，而不是看到一张静态完整海报突然换成下一张。

## 不要这样做

- 不要在动画中使用 `Date.now()`、`Math.random()`、setTimeout 或网络请求。
- 不要同时给同一元素设置互相冲突的 transform tween。
- 不要用 `width`/`height` tween 改布局；用 scale、translate 或遮罩。
- 不要让人物进入字幕带或挡住核心图解。
- 不要为每个句子复制整个大背景 PNG。