# Remotion 组装指南

## Windows 环境

- `node` 通常可用但 `npm` 不在 Git Bash PATH。两种解法：
  - `export PATH="/c/Program Files/nodejs:$PATH"` 后正常用 npm/npx
  - 或全路径调用：`"/c/Program Files/nodejs/npm.cmd" install`、`"/c/Program Files/nodejs/npx.cmd" remotion ...`
- 安装慢时切换镜像：`npm config set registry https://registry.npmmirror.com`
- 首次渲染需下载 Chrome Headless Shell，卡住时跑 `npx remotion browser ensure`

## 模板工程（assets/remotion-template/）

复制到目标目录后 `npm install`。组件说明：

| 文件 | 用途 |
|---|---|
| `theme.ts` | 复古配色（牛皮纸米 #E9DFC9 / 砖红 #B23A2E / 芥末黄 #E8B931 / 深青 #2E6E6A / 墨黑 #1A1A1A）与定格量化函数 |
| `TornCard.tsx` | 撕纸卡片：不规则 clip-path、白色模切描边、半调网点、±2° 旋转、12 帧定格弹出 |
| `WatermarkTape.tsx` | 芥末黄胶带，盖生成图左下"AI生成"水印 |
| `LayeredScene.tsx` / `FloatLayer.tsx` | 分层场景：背景板 + 透明元素层，视差与微颤 |
| `HammerSmash.tsx` | 复杂动作示例（锤击+碎片） |
| `Subtitle.tsx` | 字幕条：读 subtitles.json，芥末黄撕纸卡定格弹入（见下文「字幕」） |
| `LlmmExplainer.tsx` / `LlmmExplainer30s.tsx` | 两个成片实例：旁白版（平铺 Ken Burns）与 30 秒分层版，改编对象 |
| `overlays.tsx` / `overlays30.tsx` | 图表叠加层实例（大数字、对比条、双线收敛图、排名卡） |

`package.json` 必须保留 `"dev": "remotion studio"`（预览用，可转发端口参数）。

## 时间轴

- 场景时长 = 旁白实测时长 + 1.5s（音频延迟 0.3s 进入，尾部留 1.2s）；音频时长用 `scripts/media_probe.py` 实测，禁止估算。
- 无旁白版：5s/场景。BGM 默认用 `assets/bgm_user.mp3`（用户指定曲目）：长于成片则从头播放截断、不循环，短于成片则循环铺满；音量 0.12 避让口播（无口播 0.25），结尾 1s 淡出；音频插件生成配乐仅作兜底（英文描述，最长 22s）。
- 场景间硬切；规格 1920×1080 @30fps。

## 分层动画规范

- 背景板：缓推 1.0→1.02（或 ±2% 横移），ease-in-out。
- 元素层：定格弹入（`steps()` 缓动，间隔 8–10 帧依次入场）；前景视差 1.0→1.05 + 轻微漂移；关键元素 ±4px 上下微颤（剪纸感）。
- 整体克制：无快速运镜、无弹性过冲。
- 定格降帧三档(完整规则见 `references/collage-rules/01-核心运动规则.md`):装饰层 `posterize: 3`(10fps 采样)、主体与数据 `posterize: 2`(15fps);整棵子树降帧用 `<StopMotion>` 组件包装。
- 纸张弹簧两档:飘落入场 `damping:12 / stiffness:80 / mass:1.2` + 微旋转;拍贴入场 `damping:18 / stiffness:260 / mass:0.8`、`overshootClamping:false`;禁止无阻尼弹跳与 bounce/elastic easing。
- 手工微颤统一为每 2 帧 ±1.5px / ±0.3°(`random(seed + Math.floor(frame/2))` 或 60 项抖动查表,同一工程只选一种);数据轴与数字不抖。
- 铁律:一切动画 `useCurrentFrame()` 驱动,禁 CSS animation/transition/@keyframes/setTimeout,禁 `Math.random()`;闪烁节奏用量化帧查表,不用 @keyframes。

## 图表规则

- 所有真实数据用 React/SVG 代码渲染，数字来自剧本的"关键数据清单"。
- 卡片底部标注来源（如"来源：斯坦福 HAI《2026 年 AI 指数报告》"）。
- 风格化趋势图必须带"示意图"角标。
- 中文用系统字体（Microsoft YaHei），数字超大粗体。
- 图表动画一律 `posterize: 2~3` 保持定格感;动画总时长 1.5~3 秒,数据停留阅读 ≥2 秒。
- 强调系列用复古红橙 #f04a3d / 信号黄 #e8d100,其余降为灰纸色;图表区域用胶带"贴"在背景纸上;严禁 3D/渐变/彩虹配色。
- 柱/折/饼/计数器/比例条/手绘坐标系的帧编排与实现模板见 `references/collage-rules/05-数据动画图规则.md`。

## 撕纸拼贴动画规则库(references/collage-rules/)

2026-07-24 并入的完整规则手册,做原理动画/数据动画图前按主题阅读:

| 文件 | 何时阅读 |
|---|---|
| `00-总纲.md` | 总是先读:三条最高原则、风格速查卡、术语对齐 |
| `01-核心运动规则.md` | 写任何动画前:帧驱动铁律、定格降帧、弹簧参数、抖动、闪烁、撕纸转场、循环留白 |
| `02-撕纸视觉语言.md` | 做纸面视觉前:撕边算法、毛边、纸纹、五层视差、胶带装饰、TornPaper 等基础组件 |
| `03-复古色彩与材质系统.md` | 定色与字体前:60s 色板 token、配色纪律、中文字体系统、颗粒/半调/双色调 |
| `04-原理动画规则.md` | 做原理讲解段落前:8 种讲解模式的帧编排与 TSX 模板 |
| `05-数据动画图规则.md` | 做图表段落前:6 类图表的帧编排与撕纸化实现 |
| `06-组件模板与工程规范.md` | 搭工程/交付前:项目结构、组件模板、性能规则、交付检查清单、翻车案例表 |

色板关系:模板 `theme.ts` 现役复古配色(牛皮纸米 #E9DFC9 / 砖红 #B23A2E / 芥末黄 #E8B931 / 深青 #2E6E6A / 墨黑 #1A1A1A)仍是模板默认;规则库 03 章的 60s 色板(暖奶油 #f8e6c7、暖黑 #1a1712、信号黄 #e8d100、红橙 #f04a3d 等)为新场景扩展 token。同一支视频只用一套色板,不混用;新工程默认推荐 03 章色板。

## 字幕

- 数据源：`reviewed_narration`（逐字原文，**绝不可用 tts_narration**）按旁白分块切成
  `subtitles.json`：`[{"start": 0.3, "end": 4.1, "text": "..."}]`，起止时间 =
  该块在场景时间轴上的实测进入点与结束点（media_probe 实测 + 0.3s 前置规则）。
- 渲染：`<Subtitle segments={subtitles} />` 加在每个场景组件最上层；
  跨场景的字幕在场景边界切断，不悬空。
- 字幕面向观众，不得出现制作标签（tts-rules 已禁）；字幕条样式改动只动 `Subtitle.tsx`。

## 验收清单（渲染前必过）

1. `npx remotion render <Comp> out/preview.mp4 --frames=0-150` 预览验证。
2. 每场景抽帧目检：① 水印被胶带盖严（**每个场景都查**，胶带曾被 background 简写覆盖导致失效）；② 文字卡不溢出（标签过多时检查裁切）；③ 无违禁元素（军事装备等）。
3. 分层动画专项检查：抽帧对照 `composite.png` 核对元素位置与遮挡关系；抠图白边完整无残缺、无背景残留碎块；同角色跨镜头形象一致。
4. 字幕与 `reviewed_narration` 逐字一致，无悬空、无跨场景溢出。
5. 全量渲染后用 media_probe 确认时长与音轨（AAC）。
6. 交付母版 + `--crf=23` 紧凑版；拼贴半调纹理吃码率，母版偏大属正常。
