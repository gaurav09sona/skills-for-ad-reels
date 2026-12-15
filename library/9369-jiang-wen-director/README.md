<div align="center">

<br/>

<i>三方一桌酒，台词比子弹快。</i>

<br/><br/>

![Agent Skills](https://img.shields.io/badge/Agent_Skills-Standard-7CB342?style=flat-square&labelColor=424242)
![Runtime](https://img.shields.io/badge/Runtime-Codex_·_Claude_Code_·_OpenClaw_·_Hermes-8E24AA?style=flat-square&labelColor=424242)
![Models](https://img.shields.io/badge/Models-MiniMax_·_Kimi_·_GLM_·_Seedance-B71C1C?style=flat-square&labelColor=424242)

<br/>

**姜文Skill：把一句短剧灵感按姜文电影语言变成三方博弈剧本、台词金句、屋顶江湖分镜、3x3九宫格、Seedance视频Prompt和全模型适配。**

<br/>

基于公开作品、公开访谈和可观察影像语言，把三方博弈、错位身份、台词韵律、男性群像、屋顶江湖、政治隐喻、不可靠叙事，转译成短剧剧本、专业分镜、图片故事版、视频 prompt 和可执行生产清单。

<br/>

[完整图片案例](#-端到端案例) · [输出流程](#-输出流程) · [安装](#-安装) · [全模型适配](#-全模型适配) · [安全边界](#-安全边界)

</div>

<br/>

---

## 📐 输出流程

七步流程，按需启停。任一 Agent 输入一句题材，得到一整套可拍包：

| Step | 产物 | 关键文件 |
| --- | --- | --- |
| 1 | **规范剧本**（三方博弈 / 至少 3 条原创金句 / 反讽收尾） | `docs/01_规范剧本.md` |
| 2 | **镜头表 + 单元切分**（标注升格慢镜与突然静音） | `docs/02_镜头表与单元切分.md` |
| 3 | **人物站位图 / blocking** | `blocking/` |
| 4 | **彩色分镜故事版** | `storyboards/` |
| 5 | **3×3 九宫格** | `video_grids/` |
| 6 | **Seedance Prompt（逐单元）** | `docs/05_Seedance_Prompt_逐单元.md` |
| 7 | **多模型 adapter manifest + 自动剪辑工程** | `manifests/` · `adapters/` |

第 6/7 步默认会先询问你是否需要再执行。

<br/>

## 🧠 姜文 DNA 模块

| 模块 | 路径 | 你能拿到什么 |
| --- | --- | --- |
| 方法论总纲 | `references/director-system.md` | 阶段地图 + 9 大风格引擎 |
| 台词模式库 ⭐ | `references/dialogue-pattern.md` | 押韵对仗 / 反问自答 / 突然爆粗 / 三层意思 / 重复结构 / 文白混搭 / 物件主语 |
| 叙事原型 ⭐ | `references/narrative-archetypes.md` | 三方博弈节拍 + 5 大叙事原型 + 5 种姜文式收尾 |
| 视觉 DNA | `references/visual-language-library.md` | 色彩 / 构图 / 运镜 / 光影 / 声音 / 表演 |
| 阶段地图 | `references/filmography-style-map.md` | 阳光 → 鬼子 → 太阳 → 子弹飞 → 一步 → 邪不压正 → 你行 |
| 短剧 Playbook | `references/short-drama-playbook.md` | 60s / 90s / 广告骨架 + 12 题材清单 |

<br/>

## 🎬 端到端案例

📁 [`examples/complete-case/rooftop-baijiu/`](examples/complete-case/rooftop-baijiu/) —— 60 秒屋顶白酒广告完整产出：

- 三个老兄弟在天台用一瓶酒翻面"谁先变了"，最后只剩一个人站着
- 4 条原创金句，命中 3 种台词 Pattern
- 17 镜分镜 + 6 单元切分 + 6 条 Seedance prompt
- 北平冷蓝 + 黄昏暖橘色板，反讽收尾 + 2 秒突然静音

<br/>

## 🚀 安装

### 一键多端共享（推荐）

```bash
# 1. clone 到 Codex
git clone https://github.com/Ye-Zayne/jiang-wen-skill.git ~/.codex/skills/jiang-wen-director

# 2. 软链到其他 Agent（改一处，全端同步）
for DIR in ~/.claude/skills ~/.hermes/skills ~/.codeflicker/skills ~/.openclaw/skills ~/.glm/skills; do
  mkdir -p "$DIR"
  ln -sf ~/.codex/skills/jiang-wen-director "$DIR/jiang-wen-director"
done
```

### 单端使用

直接 clone 到对应 agent 的 `skills/` 目录即可。

<br/>

## 🎯 调用方式

任一 Agent 内：

```
用 $jiang-wen-director 帮我做一个 [题材] 的姜文式短剧/广告
```

自然语言触发关键词：**姜文风格 / 让子弹飞风格 / 邪不压正风格 / 屋顶江湖 / 三方博弈 / 9:16 竖屏爽剧广告 / Seedance prompt** …

<br/>

## 🔌 全模型适配

| 类别 | 适配 |
| --- | --- |
| **Agent 运行时** | Codex · Claude Code · OpenClaw · Hermes · GLM Desktop · CodeFlicker / MyFlicker |
| **文本模型** | OpenAI · Claude · MiniMax · Kimi · GLM · Qwen · Gemini · 豆包 |
| **图像模型** | Midjourney · ComfyUI · 即梦 · Replicate |
| **视频模型** | Seedance（即梦） · Kling · Runway · Pika · Dreamina |
| **剪辑工程** | 自动生成 Premiere / 剪映 / DaVinci 兼容的工程描述清单 |

详细 adapter manifest 见 [`references/model-provider-compatibility.md`](references/model-provider-compatibility.md) 与 [`references/agent-platform-compatibility.md`](references/agent-platform-compatibility.md)。

<br/>

## ⚠️ 安全边界

- **不冒充姜文本人**，只使用公开可观察的高层导演原则
- **不照抄具体电影中的完整台词或桥段**（如"让子弹飞一会儿"等经典原句一律改写结构而非套字）
- 涉及最新作品（如《你行！你上！》）的事实声明，**运行时需查证再使用**
- 政治隐喻使用民国 / 江湖 / 酒局壳子作为间离策略，平台合规审查时请按内容方政策再行打磨
- 涉及白酒 / 烟草 / 武器等管控品类的广告内容，由使用者承担合规责任

<br/>

## 🤝 关联 Skill

本 skill 与 [`zhang-yimou-skill`](https://github.com/Ye-Zayne/zhang-yimou-skill) 共享流程框架，互为补充：

- **张艺谋 skill**：仪式 / 色彩压迫 / 命运沉默
- **姜文 skill**：台词金句 / 三方博弈 / 屋顶江湖 / 反讽收尾

两者可混血使用：**张艺谋的颜色秩序 + 姜文的台词金句** = 国风高端短剧标配。

<br/>

## 📜 License

MIT · 详见 [LICENSE](LICENSE)

<br/>

<div align="center"><sub>Made with 🥃 by zhangye08 · 仅供短剧 / 广告创作参考</sub></div>
