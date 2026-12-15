# 本地环境与可配置资源

## 1. 按制作阶段配置

先确认用户所在项目与当前故事目录。以下名称是供文档、调用命令和本地配置使用的约定占位符。调用前替换为实际文件路径或在调用进程中设置环境变量。各工具只读取表内明确说明的参数或环境变量。项目配置、模型、素材、历史目录和故事输出留在自己的工作区。

| 配置名称 | 用途 |
| --- | --- |
| `SKILL_DIR` | 含 `SKILL.md` 的技能根目录 |
| `SKILL_PYTHON` | 已有 Python，能导入 NumPy、Pillow、OpenCV、SciPy 和 fontTools；识别与对齐另需相应组件 |
| `TTS_PYTHON`、`QWEN_TTS_MODEL` | 已配置 MLX Audio 的 Python 与实际本地 Qwen3-TTS VoiceDesign 模型目录 |
| `SKILL_NODE`、`REMOTION_PROJECT` | 本地 Node 与可用的 Remotion 工程。使用工程内已安装的 CLI 和锁定依赖 |
| `REMOTION_BROWSER` | 已有 Remotion 兼容浏览器，CLI 使用 `--browser-executable`，Node API 使用 `browserExecutable` |
| `FFMPEG`、`FFPROBE` | 默认通过 PATH 调用 `ffmpeg`、`ffprobe`。绘制脚本可通过同名环境变量指定绝对路径 |
| `STORY_OUTPUT_ROOT`、`STORY_CATALOG` | 用户选择的输出根（默认当前工作区下的 `out/`）及可选的已发布/已制作选题清单 |
| `WAWATI_FONT`、`HANZI_WRITER_DATA` | 用户本机的 Wawati SC Regular 文件及 Hanzi Writer Data 数据根，后者含 `data/<汉字>.json` |
| `CHARACTER_STYLE_REFERENCE`、`COMPOSITION_REFERENCE` | 可选且有权使用的人物画风和构图图例。未设置时用文字画风档案和本期设计 |
| `BGM_LIBRARY`、`FOOTER_IP_REFERENCE`、`FOOTER_IP_LIBRARY` | 可选的本地配乐、底部角色原图和动作库。没有相应素材时，可设计无配乐或不启用底部角色 |

## 2. 模型、数据与字体

G3 使用本地 Qwen3-TTS VoiceDesign BF16 模型与 speech tokenizer。生成参数只取[配音附录](qwen3-tts-longform.md)。裁切需要新语音定位时优先用已有的 faster-whisper large-v3 本地模型，G4 用 WhisperX 与本地中文强制对齐模型（如支持中文的 wav2vec2）。确认所选版本所需的配置、词表、权重和可解析快照。所需 NLTK `punkt_tab` 预先配置在本地；具体目录以对齐实现为准。

现行正式成片使用真实 Wawati SC／娃娃体-简 Regular，PostScript 名为 `DFWaWaSC-W5`。在生产清单与 Remotion 字体加载处明确绑定同一合法本地文件。先验证字形与已加载状态。公开仓库不分发字体、模型和笔顺数据。

### 汉字笔顺数据的本机优先复用

G4–G6 先查本故事已有、来源明确的逐字笔顺数据。缺字时从已配置的 Hanzi Writer Data `data/<汉字>.json` 读取，确认 `strokes` 与 `medians` 非空且一一对应。可将所需字复制至本故事 `assets/stroke-source/`，并在素材映射记录来源和对应许可。调用 Hanzi Writer 时显式绑定本地数据，关闭隐式 CDN 回退。确缺数据时先说明具体缺项与存放位置，取得下载授权后再处理。

## 3. 按阶段检查

| 阶段 | 实际必需资源 |
| --- | --- |
| G1/G2 | 事实资料与稿件，已有选题清单可用于排重 |
| G3 | Qwen 推理入口与模型、FFmpeg；新定位才需要 faster-whisper |
| G4 | WhisperX、中文对齐模型、所需分句数据、实际字体与笔顺 |
| G5 | 实际视觉和声音文件，`scripts/render_draw_on.py --check` 所需绘制依赖 |
| G6 | 本地 Node、Remotion CLI、明确的浏览器路径、字体、FFmpeg 与当前故事资源 |

## 4. 离线调用与输出

- 本地模型调用用目录或明确解析的快照。支持时启用 `local_files_only` 等离线选项。WhisperX 对齐尽量使用已配置的本地缓存，并防止缺少分句数据时触发 NLTK 下载。尾部识别与强制对齐分别按配音附录调用。
- 不用会隐式取包或下载浏览器的回退。参数取自当前实际工程。缺失的依赖、模型、字体或素材在下载前汇总并取得用户授权。
- 公开演示可使用不同的演示字体和安全区以外的说明版式。它单独验证逐笔渲染，不改变正式故事的字体和时序校验。

## 5. 卡通逐步绘制依赖

`scripts/render_draw_on.py` 使用 NumPy、Pillow、OpenCV、SciPy 和 fontTools，编码调用 FFmpeg，校验调用 ffprobe。Python 入口接受当前故事资源根。手笔使用随包的原创无字透明 PNG，或者使用本期明确配置并锁定摘要的自有透明 PNG。合成层以实际 PNG 几何为准。
