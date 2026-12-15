<div align="center">

# 家乡圆弧宣传片 · hometown-arc-film

**用 AI 给你的家乡做一支 20 秒、37 个镜头、每一镜都在动的城市宣传片。**

<img src="assets/opening.gif" width="49%"> <img src="assets/ending.gif" width="49%">

《吉林·咫尺万象》—— 冷是底色，暖是吉林

[📽 成片预览（带配乐）](assets/jilin_preview.mp4) · [🗂 37 镜分镜](assets/storyboard.jpg) · [📝 全部提示词](examples/jilin/提示词.md)

</div>

---

## 这是什么

一套可以直接交给 AI agent（Claude、Codex、Antigravity……）执行的 **skill**，也是一份人能照着做的完整工作流。

它把一座城市拆成 **37 个"本地人一眼认出"的物件**：东北虎、雾凇、查干湖冬捕、延边冷面、二人转手绢……全部用同一道**大圆弧**构图拍出来，按一条精确到帧的 20 秒节奏硬切，每镜配上中文名和英文副标题，开场盖一枚朱红印章，结尾从"冷"转到"暖"，再回到开场的那只老虎。

吉林这支的制作过程：

| 步骤 | 工具 | 产出 |
|---|---|---|
| 创意、选题、37 镜提示词、选片、剪辑、字幕动画 | Claude Opus 5.5 | 场景库 + 成片 |
| 第一版静帧打样 | GPT-6.3 Astra | 37 张草图 |
| 2K 定稿静帧 | Google Flow · Nano Banana 3 | 37 × 2 张，挑 1 |
| 图生视频 → 4K 放大 | Google Flow · Gemini Omni 1.2 Flash | 37 段 4K 视频 |
| 4K 批量下载 | Antigravity 智能体 | 自动重命名入库 |

一个晚上做完，约 2,200 Flow 点数。

> 画面全部由 AI 生成。

## 为什么好看（精华）

1. **一眼认出是这里**：标签写"地名 + 物件"（延边冷面、集安高句丽壁画），不写泛泛的"雪花""木头"。吃的、手艺、动物、历史各占一部分。
2. **同一道圆弧**：每镜都是下半部一道巨大的凸弧（毛背、碗沿、屋脊、切面），上半部干净留白给标题。37 种材质，同一个形状，这就是"咫尺万象"。
3. **每一镜真的在动**：图生视频只写一句具体的物理动作（一滴水落进砚池、渔网从冰里拽起、手绢甩成圆盘），机位锁死，不加新东西。
4. **卡点是固定的**：502 帧、38 镜、全部硬切，镜头最短 5 帧。节奏本身就是风格，不要改。
5. **字幕是设计出来的**：逐字墨晕显现、英文小字、朱红阴刻印章、结尾一个强调字用朱红。字幕永远交给渲染脚本，不让模型在画面里写字。
6. **首尾同一主体**：开场的"后脑勺"在结尾从雪地里升起来，片子就闭环了。

## 快速开始

### 交给 agent（推荐）

1. 先装依赖 skill [circular-world-film](https://github.com/Kevin-730325/Opus5.5-Promo-skill)（提供 20 秒时间线和配乐）。
2. 把本仓库放进 agent 的 skills 目录（如 `~/.claude/skills/hometown-arc-film`、`~/.codex/skills/hometown-arc-film`），或者直接把 `SKILL.md` 给它读。
3. 跟它说：

> 用 hometown-arc-film 给 **成都** 做一支宣传片。开场用 **熊猫后脑勺**，结尾两句 **少亦入川 / 老不出蜀**。我有 Google AI Ultra。

agent 会按 `SKILL.md` 走完：选 37 个物件 → 出图 → 图生视频 → 放大下载 → 逐镜挑窗口 → 渲染 → 写发布文案。

### 自己跑脚本

```sh
pip install -r requirements.txt          # 另需 ffmpeg

# 1) 写场景库和片头片尾配置（照 examples/jilin/ 改）
#    P/scene-bank.json  P/film.json

# 2) 生成全部出图/图生视频提示词
python scripts/build_prompts.py --project P

# 3) 去你的模型里出图、出视频，存成 P/clips/scene01.mp4 … scene37.mp4
#    （没有视频模型：存 P/images/sceneNN.png，再跑 stills_to_clips.py）

# 4) 检查每段视频，给每镜选 offset
python scripts/clip_sheet.py --project P --out P/sheet.jpg

# 5) 渲染（先看关键帧，再出全片）
python scripts/render_film.py --project P --out P/out/film.mp4 --frames 31,140,470,501
python scripts/render_film.py --project P --out P/out/film.mp4     # 2560×1440 · 25fps · 20.08s
```

## 没有这些配置也能做

| 你手上有的 | 怎么做 |
|---|---|
| Google AI 会员 | 照吉林版：Flow 里 Nano Banana 3 + Omni + 4K 放大 |
| 只有 ChatGPT / Midjourney / 即梦 / 可灵 | 用它们出图和图生视频，提示词通用（英文写法，括注中文物件名） |
| 只能出图，没有视频模型 | `scripts/stills_to_clips.py`：代码做落雪、水面折射、光扫、蒸汽、光尘 + 推镜 |
| 不会 Python | 照 [`docs/cut-list.md`](docs/cut-list.md) 在剪映 / Premiere 里手剪，帧数和字幕位置都写好了 |
| 以后有更强的模型 | 换掉"怎么拍"那一步就行，"拍什么"和"怎么剪"不变；详见 [`docs/providers.md`](docs/providers.md) |

## 仓库结构

```
SKILL.md                     agent 读的完整流程
scripts/
  build_prompts.py           场景库 → 出图 / 图生视频提示词
  clip_sheet.py              视频检查表，挑运动窗口
  stills_to_clips.py         没有视频模型时：静帧 → 代码动效片段
  render_film.py             渲染成片（标签、印章、冷暖结尾、颗粒）
references/
  subject-selection.md       怎么挑 37 个物件、开场主体
  flow-playbook.md           Google Flow 实操与坑（限流、4K 一次一个、下载）
  prompt-recipes.md          提示词结构 + 吉林实测翻车与改法
  typography.md              字幕、印章、结尾的设计参数
  publishing.md              视频号 / 朋友圈 / 小红书 / X 文案模板
docs/
  providers.md               平替与未来模型
  cut-list.md                38 镜精确卡点表（手剪用）
examples/jilin/
  scene-bank.json            吉林 37 镜：名字、英文、出图提示词、运动提示词、窗口
  film.json                  片头片尾、印章、字体配置
  提示词.md                   可以直接分享的全部提示词
assets/                      成片预览、分镜、动图
LICENSE                      MIT（代码、文档、提示词）
```

## 发出去之前

- 国内平台发 AI 内容要打开"AI 生成"声明。正文里大方写出来，比如"画面由 AI 生成，想家是真的"。
- 模型署名只写真正用到的，按分工写清楚。
- @ 官方文旅号前先搜准名字，比如吉林省文旅叫"悠游吉林"。
- 配乐来自 circular-world-film 自带的参考曲（装好那个 skill 后渲染脚本会自动使用），原作者没有说明音乐来源和授权，所以本仓库不单独提供音频文件。商用或平台提示侵权时，换成你有授权的音乐（`film.json` 里填 `audio`）。

更多文案模板见 [`references/publishing.md`](references/publishing.md)。

## 协议

代码、文档、提示词和示例数据采用 [MIT](LICENSE)，随便用、随便改，保留署名即可。预览视频里的配乐属于第三方，不在 MIT 范围内。

## 致谢

- 剪辑节奏、配乐与圆弧构图方法来自 [circular-world-film / Opus5.5-Promo-skill](https://github.com/Kevin-730325/Opus5.5-Promo-skill)。
- 灵感对标：X 上的《中国·成都》圆弧片。
- 吉林版由 [@luvio-arlan](https://github.com/luvio-arlan) 与 Claude 一起完成。

欢迎用它给你的家乡做一支，发出来的话 @ 我看看。
