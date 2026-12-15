# 抖音故事化知识视频 · Codex Skill

**给 AI 一个想讲清楚的问题，做成一条边讲边画的中文竖屏视频。**

你可以从一个历史疑问、一个生活现象，或一份已经写好的配音稿开始。AI 会核对资料、写成适合口播的故事，把人物、路线、结构和关键词安排到真实配音时间轴上。讲到哪儿，白板就画到哪儿。已经画过的内容留在原位，后面可以接着对照和指认。

环境准备好后，**制作步骤由 AI 操作，你负责选题和关键验收。** 从合成旁白、对齐字幕、处理图层到输出 MP4，都能在 Codex 对话中推进。字幕的位置和时序、图层排布及笔尖轨迹都由工具按本期设计生成。成片交付后，还能按需准备封面和发布文案。

## 先看实际成片片段

[观看《迁都北京后，两京官署怎么分？》演示（MP4）](demo/whiteboard-showcase.mp4)

<a href="demo/whiteboard-showcase.mp4"><img src="demo/whiteboard-showcase.png" width="360" alt="淡彩线描展示奉天殿和两方官印，说明北京和南京官署如何区分"></a>

这段 33 秒演示选自《明成祖朱棣 年号永乐》正片中段。它讲清了朱棣迁都北京、南京保留官署，以及新铸官印为何带有“南京”字样。奉天殿、公印和文字标注随旁白依次画出，相关图解留在同一张画布供观众比较。下文另有可复现的小型绘制示例。

## 它适合做什么

| 你手头有什么 | 可以让 AI 做什么 |
| --- | --- |
| 有个想讲的历史问题，例如「朱棣迁都后，南京的官署怎么保留？」 | 从史料里找依据，沿着人物选择和事件推进写旁白，再用地图、建筑和官印把前后关系画清楚 |
| 有个生活问题，例如「同一根杆子的影子为什么早晚更长？」 | 先讲清要比较的条件，再让两种情况在同一画布上依次出现，方便观众一眼看出差别 |
| 有一份稿子、参考图或自己的配音 | 从已有内容接着做，明确哪些文件可直接使用，再按真实配音时间安排字幕、画面与标注 |
| 想做一组风格统一的知识视频 | 沿用同一套白板画风、手笔和字幕样式，把选题、旁白、画面和成片分别保留，后续单独修改更方便 |

**每个阶段都保留可继续编辑的文件。** 事实依据、配音稿、WAV、字幕时间轴、实际素材、分镜和动画文件都按阶段保存。改一张图时能找到它的源图和轨迹，改了旁白时也能按新音频重新对齐。机械校验会检查字幕、图层和渲染参数，事实和最终观感由你在对话中确认。

## 可以免费在自己的电脑上部署吗？

**这个 Skill 免费开源。已有合适的电脑、可用的 Codex 环境和素材时，配音、字幕对齐、逐笔动画和 MP4 渲染可以本地运行，无需另买剪辑软件或云渲染套餐。**

- **配音和对齐跑本机。** 正式配音可以用 [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 和 [MLX Audio](https://github.com/Neywa-Labs/mlx-audio)，当前提供的配音脚本适用于 Apple Silicon Mac。WhisperX 与中文对齐模型也可以提前准备在本机。
- **合成和导出跑本机。** FFmpeg 负责媒体处理，Remotion 负责最后的合成。个人和符合条件的团队可免费用 Remotion，组织请按实际情况核对 [Remotion 免费许可](https://www.remotion.dev/docs/license/faq)。
- **素材可以用你已有的。** 手笔随仓提供。正文插画可以使用自己的图或有使用权的素材，配乐和音效也可按需要选择。使用图像生成服务、付费素材或云端工具时，费用取决于你的方案。Codex 的可用额度由你使用的账户决定。

第一次使用时，可以请 AI 先检查本机环境，列出缺少的工具、模型、字体和存放位置。你同意后再让它配置。之后做新一期，在同一个对话流程里给题目、确认关键结果就行。如果先做选题和稿件，可以直接开始。

## 开始使用

1. 将整个本仓库目录放到 Codex 能发现的技能目录，例如当前项目的 `.agents/skills/douyin-science-video/`。目录根应直接包含 `SKILL.md`，保留 `steps/`、`references/`、`scripts/` 和 `assets/`。
2. 在项目中打开 Codex，输入下面这类请求：

   > $douyin-science-video，做一期「为什么太阳越低，影子越长」。先评估选题，再按阶段继续。

3. 只要选题或稿件时，直接说明范围。要做成片，可以先发一句「先检查这台电脑能否本地制作，告诉我缺什么，再从选题开始」。Codex 会在交付各阶段结果后等待你人工确认。

| 阶段 | 交付 | 如何确认 |
| --- | --- | --- |
| G1 选题 | 候选题、观看理由与待确认主题 | `确认主题` |
| G2 配音稿 | 事实依据、故事设计、全文稿件 | `确认配音稿`，同时选择本期声线和片尾两行文字 |
| G3 配音 | 正文 WAV、配音方案和必要剪辑参数 | `确认配音` |
| 统一标题 | 3～5 个视频、封面与发布共用的标题候选 | 指定一个具体标题 |
| G4 视听设计 | 强制对齐字幕、逐笔事件、构图、素材计划和混音设计 | `确认G4设计` |
| G5 素材 | 实际图层、mask、手笔、声音文件及带字幕完成态 | `确认素材` |
| G6 高清成片 | 可编辑工程和成片 MP4 | `确认成片`，之后生成已授权的发布素材 |

发布素材包含封面和发布文案。作品由使用者在平台自行发布。每个阶段的具体规则见 [SKILL.md](SKILL.md)。

## 运行依赖

按要做到的阶段准备。公开仓库不包含模型权重、第三方字体、浏览器或 `node_modules`。

| 用途 | 需要准备 |
| --- | --- |
| 选题、查证、配音稿 | Codex 和可用于查证的资料。需要排重时可以指定自己的历史选题清单 |
| 复现无声演示、处理素材和绘制 | Python、NumPy、Pillow、OpenCV（`opencv-python`）、SciPy、fontTools、FFmpeg 和 ffprobe。演示可使用本机任何覆盖简体中文的字体 |
| G3 正式配音 | Apple Silicon Mac、独立 Python 环境、`mlx`、`mlx-audio`、已准备好的本地 Qwen3-TTS VoiceDesign BF16 模型目录，包含对应 speech tokenizer。使用 [本地配音入口](scripts/generate_voice.py) 或参数兼容的入口 |
| G3 尾部识别及后处理 | FFmpeg。需要重新定位尾部保护句时，使用 `faster-whisper` 和可解析的本地 large-v3 模型 |
| G4 正式字幕强制对齐 | `whisperx`、可离线加载的中文对齐模型（如中文 wav2vec2）及实际实现所需的 PyTorch/torchaudio、NLTK `punkt_tab` 等依赖与本地数据 |
| G4–G6 正式排版和写字 | Wawati SC／娃娃体-简 Regular（PostScript 名 `DFWaWaSC-W5`）、逐字笔顺数据。可用 Hanzi Writer Data 的 `data/<汉字>.json`，文件须含 `strokes` 与 `medians` |
| G6 高清合成 | Node.js、可运行的 Remotion 工程（含 React、Remotion CLI 和项目所需模块）、Remotion 兼容浏览器、FFmpeg 和 ffprobe。渲染时显式指定已有浏览器路径 |

公开版的本地验证环境使用 Python 3.13.2、Node.js 24.11.1、Remotion 4.0.518、FFmpeg 8.1.2、WhisperX 3.8.6、MLX Audio 0.5.0。这些是验证环境记录。正式全流程的其他平台组合尚未验证。模型目录、依赖隔离及离线调用见 [本地环境与可配置资源](references/local-environment.md)。

### 配置演示环境

已有可用环境时可直接使用其中的 Python。需要单独配置时，可以在项目中创建一个虚拟环境，仅为它安装基础绘制依赖。FFmpeg 和 ffprobe 由各系统的安装方式提供，下面的版本命令用于确认它们已在 PATH 上。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install numpy pillow opencv-python scipy fonttools
ffmpeg -version
ffprobe -version
```

使用单独环境时，把后面演示命令的 `python` 换成 `.venv/bin/python`。正式配音和对齐可以分别使用已配置的解释器，依赖通过上表按阶段选择。

### 常用路径和配置

| 名称 | 填入的内容 |
| --- | --- |
| `SKILL_DIR` | 技能根目录，即 `SKILL.md` 所在目录 |
| `SKILL_PYTHON`、`TTS_PYTHON` | 绘制／对齐和 Qwen MLX 配音各自的 Python 解释器路径 |
| `QWEN_TTS_MODEL` | 本地 VoiceDesign 模型目录 |
| `SKILL_NODE`、`REMOTION_PROJECT`、`REMOTION_BROWSER` | Node 入口、可用 Remotion 工程根目录、用于合成的浏览器可执行文件 |
| `WAWATI_FONT`、`HANZI_WRITER_DATA` | 实际字体文件和逐字笔顺仓库根目录 |
| `FFMPEG`、`FFPROBE` | 默认从 PATH 查找。可通过同名环境变量覆盖绘制工具使用的入口 |
| `STORY_OUTPUT_ROOT` | 故事输出根目录。默认可用当前项目的 `out/` |
| `STORY_CATALOG` | 可选，历史选题清单路径 |
| `CHARACTER_STYLE_REFERENCE`、`COMPOSITION_REFERENCE` | 可选，有使用权的人物画风参考图和构图图例 |
| `BGM_LIBRARY`、`FOOTER_IP_REFERENCE`、`FOOTER_IP_LIBRARY` | 可选，有使用权的配乐目录、底部角色原图和动作库 |

这些名称供命令和本地配置引用。配音脚本通过 `--model-dir` 接收模型，绘制脚本通过 `--root` 接收故事资源根，Remotion 通过自己的入口和配置读取资源。字体路径应写入生产清单和对应加载设置。

## 素材准备

| 素材 | 仓库自带 | 每期如何准备 |
| --- | --- | --- |
| 卡通手笔 | [透明手笔 PNG](assets/drawing-tool/pen.png) | 可直接按 G5 复制到故事目录。自有手笔需要透明 PNG、资产 ID、尺寸、笔尖锚点和 SHA-256 |
| 正式演示图、演示 MP4 | [完成态图片](demo/whiteboard-showcase.png)和[成片选段](demo/whiteboard-showcase.mp4) | 可作展示参考。其他题目按内容制作自己的画面 |
| 正文插画与 mask | 随包有画布和逐笔组件 | 在 G4 规划对象、比例和动作，G5 提供实际角色、道具和场景图。可用 ImageGen，也可使用有权使用的既有插画。准备透明裁切单图、同尺寸画布源层以及真实线稿和源色 mask |
| 图中标注、关系线、字幕和标题 | 随包有相关处理脚本 | G4 根据已确认旁白设置时间轴、原文映射和位置；实际字形由本地字体生成，汉字逐笔写入需要对应笔顺 |
| 旁白 | 演示 MP4 内附演示语音 | 正式故事由 G3 生成和处理正文 WAV，G4 对齐用户已确认的最终音频 |
| 背景配乐、环境及动作音效 | 由使用者提供 | 用有权使用的声音文件。G4 写明用途及触发时点，G5 记录源文件、起止帧、增益、淡入淡出和旁白 ducking。可设计安静段落 |
| 底部头像和动作 | 由使用者提供 | 可选。用户选用时提供有权使用的参考和动作素材 |
| 发布封面 | 由使用者按当期设计制作 | 成片确认后按模板生成两种画幅的封面，沿用已确认标题 |

图解默认使用浅纸色白板和中式淡彩线描。自行准备图片时，应保留原始可见像素与透明边界，给逐笔区域、标注和字幕留出空间。素材规格及交付位置见 [G5 素材步骤](steps/G5.md)。

## 在本地复现绘制小样

用 [绘制脚本](demo/render.py) 生成《影子为什么会变长？》小样。在已配置基础绘制依赖的 Python 环境中，从仓库根运行：

```bash
python demo/render.py --font "/path/to/chinese-font.ttf" --output out/shadow-demo
```

输出 `out/shadow-demo/shadow-demo.mp4` 和 `out/shadow-demo/shadow-demo.png`。这条命令生成无声版。要给小样加入语音，自己录制或合成以下四段对应音频，分别保存为 AIFF，再传入 `--voice-dir`。

| 文件 | 台词 |
| --- | --- |
| `intro.aiff` | 同一根杆子，为什么早晚的影子更长？ |
| `high.aiff` | 太阳高时，光线比较陡，影子只伸出去一小段。 |
| `low.aiff` | 太阳低时，光线变斜，同一根杆子就能挡出更长的影子。 |
| `summary.aiff` | 杆高不变。光线与地面的夹角越小，影子就越长。 |

```bash
python demo/render.py \
  --font "/path/to/chinese-font.ttf" \
  --voice-dir "/path/to/demo-aiff" \
  --output out/shadow-demo
```

## 正式配音、绘制与合成

G2 的配音稿和声线确定后，可用下列入口构造 Qwen 输入并生成原始旁白。这是 G3 的调用形状。执行前在变量中填入本期目录、实际环境、带原文范围的配音方案和确认过的完整声线描述。

```bash
"$SKILL_PYTHON" "$SKILL_DIR/scripts/build_tts_input.py" \
  --require-production-choices --root "$STORY_DIR" --output "$TTS_INPUT_FILE"

"$TTS_PYTHON" "$SKILL_DIR/scripts/generate_voice.py" \
  --model-dir "$QWEN_TTS_MODEL" --text-file "$TTS_INPUT_FILE" \
  --instruct "$VOICE_INSTRUCT" --output "$STORY_DIR/voice/旁白-原始.wav"
```

`TTS_INPUT_FILE` 使用位于故事目录之外且尚未存在的临时文件名。生成后按 [G3 配音步骤](steps/G3.md) 处理尾部保护句与必要静音，交付最终旁白。G4 对确认后的最终音频强制对齐，再安排字幕、图层和事件。Qwen 参数及映射规则见 [配音技术附录](references/qwen3-tts-longform.md)。

G4/G5 生成完整生产清单和素材后，可以先检查绘制输入。从 [逐笔绘制附录](references/draw-on-whiteboard.md#3-本地渲染与机械校验) 了解字段和检查范围。

```bash
"$SKILL_PYTHON" "$SKILL_DIR/scripts/render_draw_on.py" \
  "$STORY_DIR/assets/镜头图层清单.json" \
  --root "$STORY_DIR" --check
```

这里的 `STORY_DIR` 是本期故事目录。G6 获得素材确认后去掉 `--check`，生成各张画布的静音片段和对应笔尖轨迹。将 [Remotion 组件](assets/draw-on/) 接入自己的 Composition，以本期故事为资源根，合成画布、手笔、字幕与音频。渲染入口和音视频配置见 [Remotion 技术附录](references/local-remotion-visual-workflow.md#10-本地高清渲染入口) 与 [G6 高清渲染](steps/G6.md)。

按阶段用到的典型输出：

| 目录 | 主要内容 |
| --- | --- |
| `story/` | 故事设计、事实核验、配音稿、G4 设计与视听时间轴 |
| `voice/` | 原始和最终 WAV、实际配音方案与必要剪辑时间 |
| `captions/` | 字词时间轴、语义字幕 |
| `assets/`、`audio/` | 镜头图层清单、实际画面与 mask、完成态供确认、配乐和音效映射 |
| `animation/` | 可编辑合成文件、逐笔画布片段与笔尖轨迹 |
| `final/` | 1080 × 1920、30 fps、H.264/AAC 高清竖屏 MP4 |
| `publish/` | 成片确认后的封面和发布文案 |

## 许可

仓库采用 [MIT](LICENSE)。外部模型、字体、笔顺数据、音频及其他素材遵循各自的使用许可。
