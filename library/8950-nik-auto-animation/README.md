# **Nik-auto animation**

[中文](#中文) | [English](#english)

## **中文**

**把各类文稿，自动转化成专业的讲解动画。**

> Agent 负责理解文稿、拆分语义分镜、选择视觉隐喻、生成动画与 GSAP 时间线，并通过定格截图检查错位和遮挡。

## **成品示例**

https://github.com/user-attachments/assets/1686146e-f48d-4587-8394-216fb165cfd6

## **它解决什么问题**

普通“文生动画”容易把逐字稿直接变成字幕卡，或者生成一组好看但与口播时间不一致的画面。Nik-auto animation 把工作拆成可检查的生产流程：

```text
粘贴 SRT 或文稿
→ AI 拆分语义分镜
→ 时间与顺序校验
→ 选择视觉隐喻和画面模板
→ 生成 SVG 与 GSAP 时间线
→ 自动截图检查错位和遮挡
→ 预览、对话修改、保存版本
→ 导出 HTML / MP4
```

## **输入什么，得到什么**

| 你提供 | Skill 可以交付 |
|---|---|
| SRT 字幕 | 严格匹配时间码的分镜、HTML 和静音 MP4 |
| 逐字稿或口播稿 | 语义分镜方案；有时间信息时可继续生成成品 |
| 修改意见 | 只修改指定镜头，并自动保留旧版本 |
| 数据、地图或流程内容 | 适合该含义的图表、地图、流程或结构动画 |

动画里不显示整句字幕，只保留少量关键词。完整字幕和原视频声音由剪辑软件负责。

## **13 类动画语言**

- 理工科科普、地图动画、数据可视化、3D 动画
- 手绘动画、文字动画、产品演示、流程图
- 加载动画、火柴人动画、交互式动画
- 线条绘制、网页小游戏式动画

数据场景还包含 Lieflat Charts 的图表选型与 GSAP 动效适配规则。

## **默认输出规格**

- 2048 × 1536，4:3 横屏
- 30fps
- 深色科技图解风格；也支持浅色主题
- 静音 H.264 MP4，`yuv420p`
- 始终保留可离线打开的单文件 HTML
- 严格跟随 SRT 起止时间
- 不生成配音、完整字幕或 GIF

## **三种使用方式**

### **直接生成完整 B-roll**

```text
使用 $nik-auto-animation，把这份 SRT 制作成全屏 SVG B-roll 动画。
严格跟随时间码，不显示完整字幕，只保留少量关键词。
按默认规格完成分镜、校验、截图检查、HTML 和 MP4 导出。
```

### **先看分镜，不生成动画**

```text
使用 $nik-auto-animation，先分析这份逐字稿并输出语义分镜。
列出每一幕的时间、核心意思、视觉隐喻、动画类别和关键词，先不要生成 HTML 或 MP4。
```

### **对话修改已有项目**

```text
使用 $nik-auto-animation，修改这个项目的第 3 幕：把深色主题改成浅色地图动画。
修改前保存版本，完成后重新做时间校验和截图检查。
```

## **安装**

需要本机已有 Node.js、Chrome 或 Chromium，以及 FFmpeg。

### **Windows**

```powershell
git clone https://github.com/WangYihao-Nik/Nik-auto-animation.git "$HOME\.agents\skills\nik-auto-animation"
```

### **macOS / Linux**

```bash
git clone https://github.com/WangYihao-Nik/Nik-auto-animation.git ~/.agents/skills/nik-auto-animation
```

安装后重新打开支持 Agent Skills 的 Codex 或其他兼容客户端。调用名称为：

```text
$nik-auto-animation
```

## **仓库内容**

```text
nik-auto-animation/
├── README.md
├── SKILL.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── agents/openai.yaml
├── assets/                 # HTML 壳与动画助手
├── examples/               # 成品示例视频与封面
├── references/             # 分镜、视觉、主题、动画类别与验收规则
└── scripts/                # SRT、校验、截图、版本与导出工具
```

## **准确度从哪里来**

- 先按完整含义分镜，不按固定时长机械切段。
- 每条 SRT 只映射一次，场景不能重叠、遗漏或提前泄露后文信息。
- 先选择表达含义的视觉隐喻，再选择动画类别和模板。
- 所有运动进入同一条 GSAP 主时间线，可在任意毫秒确定性还原。
- 导出前对关键时间点截图，检查文字、遮挡、越界、对比度和数据真实性。

## **使用边界**

- 这是本地 B-roll 动画生产工作流，不是在线 SaaS，也不包含外部 AI API。
- SRT 能提供最可靠的精确时间；只有无时间码的逐字稿时，需要先确定时长或补充时间轴。
- 自动截图能发现明显的版式问题，但专业事实、数字、地图边界和最终剪辑仍需使用者核对。
- 第一次离线打包可能需要联网下载 GSAP、ECharts 或 Chart.js；打包后的 HTML 可离线使用。

## **使用许可**

本项目采用 [PolyForm Strict License 1.0.0](LICENSE)，与 Nik趣味配图项目保持一致。

你可以免费将本项目用于个人学习、研究和其他非商业用途。未经作者书面许可，不得修改、复制发布、二次分发、转售、再授权，或用于任何商业产品和服务。

这是一项“源码公开、仅限非商业使用”的项目，不属于 OSI 定义下的开源软件。第三方材料另受 [第三方声明](THIRD_PARTY_NOTICES.md) 中所列许可证约束。

如需商业使用或其他授权，请通过 GitHub 联系作者。

---

[中文](#中文) | [English](#english)

## **English**

**Automatically turn all kinds of scripts and documents into professional explainer animations.**

> The Agent interprets the source, splits it into semantic scenes, selects visual metaphors, generates the animation and GSAP timeline, and uses fixed-time screenshots to catch overlaps and layout errors.

## **Example**

https://github.com/user-attachments/assets/1686146e-f48d-4587-8394-216fb165cfd6

## **What it does**

Nik-auto animation turns a transcript into a verifiable production pipeline:

```text
SRT or transcript
→ semantic scenes
→ timing and order validation
→ visual metaphors and templates
→ SVG and GSAP timeline
→ deterministic screenshot QA
→ preview, revision, and versioning
→ standalone HTML and MP4
```

It supports STEM explainers, maps, data visualization, 3D-like scenes, hand-drawn motion, kinetic type, product demos, flowcharts, loading motion, stick figures, scripted interactions, line drawing, and deterministic mini-game visuals.

## **Default output**

- 2048 × 1536, 4:3 landscape
- 30fps
- Dark technology-infographic style, with an optional light theme
- Silent H.264 MP4 in `yuv420p`
- A retained standalone HTML source file
- Exact SRT cue boundaries
- No generated voice-over, full subtitles, or GIF

## **Quick use**

```text
Use $nik-auto-animation to turn this SRT into full-screen SVG B-roll.
Follow every timestamp exactly, show only a few keywords, and complete storyboard validation,
screenshot QA, standalone HTML, and H.264 MP4 export.
```

## **Installation**

Node.js, Chrome or Chromium, and FFmpeg are required locally.

### **Windows**

```powershell
git clone https://github.com/WangYihao-Nik/Nik-auto-animation.git "$HOME\.agents\skills\nik-auto-animation"
```

### **macOS / Linux**

```bash
git clone https://github.com/WangYihao-Nik/Nik-auto-animation.git ~/.agents/skills/nik-auto-animation
```

Restart a client that supports Agent Skills, then invoke:

```text
$nik-auto-animation
```

## **Limitations**

- This is a local B-roll production workflow, not an online service, and it does not call an external AI API.
- SRT provides the most reliable timing. A plain transcript needs duration or timing information before frame-accurate export.
- Automated screenshots catch visible layout defects, but users remain responsible for domain facts, figures, map boundaries, and the final edit.
- The first bundling run may need network access to fetch runtime libraries; the resulting HTML works offline.

## **License**

This project uses the [PolyForm Strict License 1.0.0](LICENSE), matching the Nik趣味配图 project.

It is source-available for noncommercial use and is not open-source software as defined by the OSI. Third-party material remains subject to the licenses listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

For commercial use or other licensing requests, contact the author through GitHub.
