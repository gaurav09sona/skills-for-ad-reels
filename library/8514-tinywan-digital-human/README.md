# 数字人 Tinywan Digital Human

基于 **MiniMax 国内版声音复刻**与**阿里云百炼 EMO** 的数字人口播视频生产 Skill。

提供一张已获授权的人像、一段声音样本和一份口播稿，Agent 会先生成约 15 秒预览；只有在用户明确确认后，才继续生成完整视频。

> 本仓库是一套供 Codex/Agent 执行的工作流规范与辅助工具，不是托管服务，也不包含模型、API 额度或素材托管能力。

## 快速开始

1. 在 Codex/Agent 中安装 Skill：

   ```ts
   请从 https://github.com/Tinywan/tinywan-digital-human 安装 tinywan-digital-human Skill。
   ```

2. 配置 `MINIMAX_API_KEY` 和 `DASHSCOPE_API_KEY` 环境变量。

3. 初始化

   ```ts
   $tinywan-digital-human 我要制作一个数字人视频，先初始化项目。
   ```

4. 按提示准备素材，放入已确认的 `inputs/` 目录：

   ```text
   inputs/
   ├── script.md
   ├── portrait.jpg
   └── voice-source.mp3
   ```

5. 素材就绪后发送：

   ```text
   $tinywan-digital-human 使用这些素材生成约 15 秒数字人预览，完成后停止并等待我确认。
   ```

预览满意后发送：

```text
$tinywan-digital-human 预览已确认，请继续生成并质检最终视频。
```

Skill 默认不会隐式触发；未经确认不会创建目录、不会调用付费 API、不会生成成片。账号配置、素材规格和辅助脚本见下文。

## 核心能力

- 使用 MiniMax 国内版克隆音色并合成口播音频
- 使用百炼 `emo-detect-v1` 检测人脸区域
- 使用百炼 `emo-v1` 生成音频驱动的口播视频
- 强制执行“预览 → 人工确认 → 成片”的生产门控
- 使用 `work/job-state.json` 保存任务状态，支持轮询、恢复和避免重复提交
- 在付费 API 调用前完成素材预检
- 下载后执行完整视频解码检查
- 支持批量生成预览，以及可选的 ffmpeg 16:9 横版合成

## 工作流程

```mermaid
flowchart TD
    S[确认工作目录 · 询问是否创建目录] --> A[口播稿 + 人像 + 声音样本]
    A --> B[素材预检]
    B --> C[MiniMax：上传声音并复刻音色]
    C --> D[MiniMax：生成完整配音]
    D --> E[截取约 15 秒预览音频]
    E --> F[为人像和音频生成公网 URL]
    F --> G[EMO：检测人脸区域]
    G --> H[EMO：生成预览视频]
    H --> I[下载并解码质检]
    I --> J{用户是否确认？}
    J -- 否 --> K[调整素材或参数]
    K --> B
    J -- 是 --> L[复用完整配音生成成片]
    L --> M[下载、质检并归档状态]
```

预览门控是默认规则。即使直接要求生成完整视频，也会先生成预览，除非用户明确要求跳过该步骤。

## 服务与数据流

| 环节 | 服务/模型 | 输入 | 输出 |
| --- | --- | --- | --- |
| 声音复刻 | MiniMax `voice_clone` | 本地声音样本 | 可复用的 `voice_id` |
| 配音合成 | MiniMax `t2a_v2` | 口播稿 + `voice_id` | MP3 配音 |
| 人脸检测 | 百炼 `emo-detect-v1` | 公网人像 URL | `face_bbox`、`ext_bbox` |
| 视频生成 | 百炼 `emo-v1` | 公网人像 URL + 公网音频 URL | 1:1 或 3:4 MP4 |

MiniMax 可以直接接收本地声音文件；EMO 的人像与音频必须是可公开访问的 HTTP/HTTPS URL。因此，生成配音后还需要将音频上传到对象存储，或使用百炼提供的临时公网地址。

## 使用前准备

### 账号与密钥

需要自行准备并开通计费：

- [MiniMax 开放平台](https://platform.minimaxi.com/)，国内版 API
- [阿里云百炼](https://bailian.console.aliyun.com/)，华北 2（北京）地域 API Key

通过环境变量提供密钥，不要写入仓库、提示词或状态文件：

```bash
export MINIMAX_API_KEY="your-minimax-key"
export DASHSCOPE_API_KEY="your-dashscope-key"
```

PowerShell：

```powershell
$env:MINIMAX_API_KEY = "your-minimax-key"
$env:DASHSCOPE_API_KEY = "your-dashscope-key"
```

### 本地工具

- 支持 Skill 的 Codex/Agent
- Python 3，用于运行仓库内的辅助脚本
- `ffprobe`，可选；素材预检时读取音频时长
- `ffmpeg`，可选；视频解码质检和 16:9 横版合成
- 可生成公网 URL 的对象存储或临时文件服务

### 素材要求

| 素材 | 支持格式 | 主要限制 |
| --- | --- | --- |
| 口播稿 | `.md`、`.txt` | 建议先校对数字、英文缩写、品牌名和长句 |
| 声音样本 | `.mp3`、`.m4a`、`.wav` | 10 秒至 5 分钟，不超过 20 MB，建议单人、无背景音乐 |
| 人像 | `.jpg`、`.jpeg`、`.png` | 短边至少 400 px，长边不超过 7000 px，正脸且嘴部清晰 |
| EMO 配音 | `.mp3`、`.wav` | 单次不超过 60 秒和 15 MB，超长内容需要分段 |

API 限制可能变化。执行正式任务前，应以 MiniMax 与阿里云百炼的最新官方文档为准。

## 辅助脚本与目录

### 推荐目录结构

```text
project/
├── inputs/
│   ├── script.md
│   ├── portrait.jpg
│   └── voice-source.mp3
├── work/
└── outputs/
```

开始执行时，Skill 会先确认项目工作目录的绝对路径，并询问是否创建上述目录结构；未经确认不会静默创建或覆盖目录（见 [SKILL.md](SKILL.md) 的 Start Here）。

### 素材预检

在调用外部 API 前可运行：

```bash
python scripts/preflight_assets.py \
  --script inputs/script.md \
  --portrait inputs/portrait.jpg \
  --voice inputs/voice-source.mp3
```

脚本以 JSON 输出检查结果。没有安装 `ffprobe` 时仍会检查文件、扩展名和大小，但 `voice_duration_seconds` 会是 `null`。

### 初始化任务状态

```bash
python scripts/init_job_state.py \
  --project digital-human-demo \
  --out work/job-state.json
```

状态文件已存在时脚本会拒绝覆盖；只有确定不需要原任务数据时才使用 `--force`。

### 默认产物

```text
work/
├── voiceover-full.mp3
├── preview-15s.mp3
└── job-state.json

outputs/
└── preview-15s.mp4
```

确认预览后，默认成片保存为 `outputs/final.mp4`。

## 状态恢复与失败处理

`work/job-state.json` 记录声音 ID、人脸框、预览/成片任务 ID 和输出状态，用于断点续跑。

- 轮询超时不等于生成失败，应继续使用已有 `task_id` 查询
- 下载失败或 MP4 损坏时，应先重新下载，不要直接创建新的付费任务
- 临时下载 URL 过期时，应重新查询任务状态获取地址
- 输入素材未变化时，应复用已有的 `voice_id`、`face_bbox` 和 `ext_bbox`
- API 明确返回失败后，记录原因并在再次付费重试前征得确认

状态文件不得保存完整 API Key、Authorization 请求头或临时签名 URL。

## 批量预览

批量模式默认只生成预览：每条视频使用独立状态记录，预览写入 `outputs/previews/`，并生成包含路径、时长、任务 ID 和审核备注的预览清单。只有被明确批准的条目才会继续生成完整视频。

百炼 EMO 单账号并发能力和计费规则可能调整，开始大批量任务前请先核对最新配额与价格。

## 安全与合规

仅可处理已经获得合法授权的声音、人像、文案与使用场景。

- 声音复刻或视频生成前，确认已获得素材权利人的明确许可
- 不得利用本项目冒充未经授权的真实人物
- 发布时遵循目标平台对 AI 生成内容的标识要求
- 不要提交 `.env`、API Key、真实客户素材、生成视频、真实任务状态或签名 URL
- 安装本 Skill 不代表获得第三方服务权限、额度、法律许可或作者素材

具体说明见 [references/public-safety.md](references/public-safety.md)。本项目不提供法律意见；涉及合成媒体、广告、肖像、声音或生物识别数据时，请自行核对适用规则。

## 仓库结构

```text
tinywan-digital-human/
├── SKILL.md                    # Skill 的完整执行规范
├── agents/
│   └── openai.yaml             # 展示信息、默认提示词和调用策略
├── scripts/
│   ├── preflight_assets.py     # 素材预检
│   └── init_job_state.py       # 初始化任务状态
├── references/
│   ├── api-facts.md            # 当前工作流依赖的 API 事实
│   ├── checklists.md           # 状态模板、提示词和质检清单
│   └── public-safety.md        # 授权、披露与公开发布规范
├── .gitignore                  # 排除密钥、素材、任务状态和生成文件
├── LICENSE
└── README.md
```

## 进一步阅读

- [完整工作流规范](SKILL.md)
- [API 事实与官方文档入口](references/api-facts.md)
- [生产检查清单与可复用提示词](references/checklists.md)
- [授权和公开发布规范](references/public-safety.md)

## License

[MIT](LICENSE)

本项目基于 [rachel-digital-human-production](https://github.com/Jingyi-Wu-Richael/rachel-digital-human-production) 调整，面向 MiniMax 国内版与阿里云百炼服务。
