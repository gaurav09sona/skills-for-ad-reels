# stickman-video-director · 火柴人视频导演 Skill（16 画风版）

给 Muse 用的火柴人视频生产技能：装上它，Muse 就能自己分场、生成、配音、配乐、剪辑出一条完整的火柴人短片。

An agent skill for making stickman story videos with Muse — scene-by-scene generation, voiceover, BGM and editing, end to end. Now with all 16 styles: A1–A8 Model Engine + B1–B8 Code Engine.

## 2026-11-27 更新：16 种画风齐了

- **A8 吉卜力 Studio Ghibli（新）**：手绘水粉背景（深蓝天海、塔状积云）+ 赛璐珞平涂细线人，适合旅行、日常小冒险、工作生活与奇想寓言。生产指南与双角色固定提示词见 `references/a8-production-guide.md`、`references/a8-summer-two-roles-prompts.md`
- **B8 希腊神话 Greek Mythology（新）**：暖金绘画卡通、神庙宫殿场景，代码分层动画，适合神话、传说与权力/命运题材；做片前先过分镜导演提案板。规格与验收见 `references/b8-greek-mythology.md`、`references/b8-approved-standard.md`、`references/b8-visual-quality-gates.md`
- **B7 像素剧场**：已补完整规格 `references/b7-pixel-theater.md`，不再只有名字

全画风目录见 `references/style-catalog.md`。

## 它做出来的片子

- 《伊卡洛斯：第一个不听爸爸话的人》（2026-11-27，demo/icarus-b8.mp4）：59 秒横版，B8 希腊神话题材 + 暖金画风，6 场分场真动态生成 → 中文配音（Aria，112 速）→ 逐段字幕对齐 → ffmpeg 拼接。老爸造蜡翅膀、叮嘱别飞太高、儿子羽落下坠、落海被捞起，金句收尾。
- 《电梯总停在没人的楼层》58 秒横版故事片：深夜写字楼的电梯每晚自停在封了 6 年的 7 楼，恐怖开局，温暖收尾。6 场分场生成 → 中文配音 → 代码合成背景音乐（悬疑转温暖）→ ffmpeg 拼接、字幕、响度归一。
- 《潘多拉魔盒 / Pandora's Box》（demo/pandora-b8.mp4）：B8 希腊神话题材实测成片，见 `demo/pandora-b8.mp4`。

## 核心方法

- **双引擎分工**：A 模型引擎（视频模型分场直出，丝滑、适合成品）/ B 代码引擎（分层素材 + 代码动画，便宜可控、适合打样），先分清再动手
- **四段式提示词**：固定角色 + 固定画风逐字复用，只换场景与分时动作，角色不漂移
- **长片必须分场**：单条整片只适合 10 秒以内；长片按节拍拆场生成再拼接
- **节奏定版**：配音 0 秒起、文案写满、每场画面变速对齐配音时长、段段首尾相接零静默
- **爆款 5 拍脚本法**：20–30 秒 Shorts 先按冷开场 / 一场景一规则 / 递进三次 / 反转 / 循环扣写脚本（原文存 `references/viral-5beat-prompt.md`）
- **验收看真片**：抽帧逐场查角色一致性、节拍顺序、接触关系，不过关就返修
- **现代故事风**：精细插画背景 + 大头角色 + 电影感打光，适合恐怖/情感叙事（《电梯》用的就是这套，含返修与配乐全流程记录）

## 安装

把整个文件夹放进你的 Muse skills 目录，例如：

```
~/.claude/skills/stickman-video-director/
```

或你的 agent 框架对应的 custom skills 目录。之后让 Muse 做火柴人视频时，它会自动按 SKILL.md 的规范执行。

也可以直接把本仓库链接发给你的 AI Agent，说一句「帮我装这个 Skill」。

## 文件结构

- `SKILL.md` — 主技能文件（菲菲适配版，含实测记录与定版规则）
- `UPSTREAM-SKILL.md` — 上游完整技能原文（2026-11-27 同步版）
- `references/` — A7 提示词契约与验收、A8 生产指南、B7/B8 规格与质量门、风格目录、分镜模板、爆款 5 拍与生存系列提示词等参考文档
- `references/a7-kitchen-ref.jpg` — A7 橡皮管风定身份参考图
- `demo/icarus-b8.mp4` — B8 题材实测成片《伊卡洛斯》（59 秒）
- `demo/pandora-b8.mp4` — B8 题材实测成片《潘多拉魔盒 / Pandora's Box》

## 来源与许可

基于 [kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director)（MIT）适配，增加了 Muse 本机生产管线、现代故事风分场工作法与多部实测片的返修经验。MIT 许可，见 `LICENSE`。
