# AI 生图接入（本 lab 版新增，克制使用）

> Checkpoint Plan 第 4 问的选项 d。**默认不启用** —— 先问自己「这一屏
> 真的需要图吗」，多数教学 / 技术类内容答案是「不需要，需要的是图表和动画」。

---

## 什么时候值得用（白名单，超出这三类一律 placeholder）

1. **强隐喻章节的单张 hero 图**
   口播稿自己立了一个具象比喻（"缰绳" / "刹车" / "每天失忆着上班"），
   纯排版撑不住那个情绪时。**一讲最多 1~2 张**。
2. **抽象底纹 / 氛围背景**
   接主题 token 的 `--surface-pattern`。
   ⚠️ 先掂量：SVG 噪声 / 网格免费且更可控，多数情况不必生图。
3. **产品 / 场景实拍位**
   讲的东西本身就是实物或真实界面，而用户手里没素材。

## 什么时候一律不要

- 技术概念的"配图"（循环 / 上下文 / 预算 / 压缩）—— 用图表和动画演，不要配图
- 章节之间的装饰性插图 —— 直接触发原 skill 的「避免 AI 味」验收项
- 任何需要图里出图**文字**的场合 —— 生图模型写不对中文
- 人物肖像（gen-image skill 自身红线）

---

## 风格契约（必须写进提示词，否则图会跟画面打架）

生成前先读当前主题的 `themes/<id>/theme.json`，把 `preview` 里的色值和
`mood` 翻成英文塞进提示词。固定后缀模板：

```
<画面主体描述>,
flat vector illustration, minimal line art, generous negative space,
limited palette of <shell hex>, <surface hex>, <accent hex>,
soft even lighting, no text, no letters, no logos, no UI elements,
centered composition on plain <surface hex> background, wide 16:9
```

硬性要求：

- **`no text, no letters`** 必写 —— 生图模型的伪文字是最明显的 AI 味
- **锁死主题色** —— 只给 theme.json 里的 3~4 个色，不给"colorful"
- **`flat vector` / `minimal line art`** —— 跟本片的矢量排版语言对齐；
  除非白名单第 3 类（实拍位），否则**不要** photorealistic
- 深色主题加 `dark background`，浅色主题加 `light airy background`

## 落地流程

1. 按上面模板扩写英文提示词 → 走 `gen-image` skill（codex 后端，**串行 1~3 分钟/张**）
2. 出图后**目检三件事**：有没有混进文字 / 颜色是否跑出主题色板 / 风格是否和其它章节一致
3. 不合格就重开一次；**连续 2 次不合格就退回 placeholder**，不要死磕
4. 存到项目 `public/images/<chapter-id>/`，章节里用 `import.meta.env.BASE_URL` 拼路径
   （禁硬编码路径前缀）
5. 在 outline.md 末尾「素材清单」标注该图为 **AI 生成**

## 成本提醒

串行出图，一讲 3 张 ≈ 5~10 分钟纯等待，且风格一致性无法保证。
**先把动画和排版做到位，图是最后才考虑的补充** —— 不要用生图掩盖构图问题。
