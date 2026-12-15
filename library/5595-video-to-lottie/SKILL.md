---
name: video-to-lottie
description: 将短视频动作 MP4 转成用于交付验收的内嵌式 Lottie JSON 和本地预览 demo，支持先抽帧抠像再封装、仅抠像待审核、从已审核透明 PNG 重新封装。Use when the user provides pet/action MP4 files, green-screen or blue-screen videos, wants 512x512 embedded JSON, WebP alpha q80 frame assets, subject fit-to-canvas sizing, per-action size budgets, preview.html, manifest-driven batch conversion, external matting, matte-only review, or package-from-matted workflows without Adobe After Effects.
---

# Video to Lottie

使用这个 Skill 时，目标是把短动作视频做成交付用文件：每个动作一个内嵌式 Lottie JSON，再附一个可本地查看的 `preview.html`。默认面向用户验收，不默认编写开发接入说明。

## 默认交付规格

除非用户明确覆盖，保持这些默认值：

```text
画布：512x512
主体：根据透明 alpha 主体框统一缩放，默认距离画布边缘约 18px
时间轴：24fps
图片格式：WebP alpha
WebP 质量：q80
图片资源：base64 内嵌到 JSON
背景：从视频中抠掉，不写入 Lottie
曝光：默认校正 Seedance 前几帧亮度/曝光跳变
default/hungry 等普通动作体积目标：每个 5-7MB
eating 或用户指定长动作体积目标：允许按 manifest 覆盖，例如 8MB
```

动作名不要写死在 `SKILL.md`。让用户提供 MP4 后，创建或更新 `manifest.json` 来描述动作列表、输入文件和个别体积预算。

## 工作流程

1. 确认输入 MP4 所在目录、输出目录、背景模式和动作列表。
2. 优先要求或使用纯绿幕素材；宠物本身含绿色时使用纯蓝幕。复杂背景只作为 AI 抠像或人工处理兜底。
3. 使用 `scripts/video_to_lottie.py` 读取 manifest 批量转换。
4. 第一阶段执行抽帧和抠像：`MP4 -> frames -> matted PNG`。`mode: "matte-only"` 只运行到这里，把透明 PNG 留给人工审核。
5. 第二阶段执行封装和交付：`matted PNG -> WebP -> Lottie JSON -> preview/report`。`mode: "package-from-matted"` 只运行这一段。
6. 验收时重点检查透明背景、边缘、动作是否完整、512x512 画布显示、JSON 文件大小。

推荐目录形态：

```text
outputs/
  preview.html
  default.json
  default_first_frame.png
  hungry.json
  hungry_first_frame.png
  eating.json
  eating_first_frame.png

<源视频同级目录>/_spl_work/
  size-report.json
  run-report.json
  <outputName>/frames/
  <outputName>/matted/
  <outputName>/webp/
```

## Manifest

最小 manifest：

```json
{
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" },
    { "name": "hungry", "input": "inputs/hungry.mp4" },
    { "name": "eating", "input": "inputs/eating.mp4", "maxSizeMB": 8 }
  ]
}
```

默认参数可以放在 manifest 顶层：

```json
{
  "canvas": [512, 512],
  "timelineFps": 24,
  "webpQuality": 80,
  "backgroundMode": "green-screen",
  "fitSubjectToCanvas": true,
  "subjectMarginPx": 18,
  "defaultMaxSizeMB": 7,
  "actions": []
}
```

推荐新任务使用 `schemaVersion: 2`。v2 仍兼容旧字段，但可以把输出目录、中间目录、抠像服务、后处理和动作执行模式写清楚：

```json
{
  "schemaVersion": 2,
  "outputDir": "outputs",
  "workDir": "_workfiles",
  "canvas": [512, 512],
  "timelineFps": 24,
  "webpQuality": 80,
  "matting": {
    "mode": "external-matting-batch",
    "endpoint": "https://your-space.hf.space",
    "endpointType": "gradio",
    "apiName": "matte_zip",
    "batchSize": 32
  },
  "postprocess": {
    "normalizeExposure": true,
    "fitSubjectToCanvas": true,
    "subjectMarginPx": 18,
    "singleActionPreview": true
  },
  "actions": [
    {
      "name": "hungry",
      "input": "inputs/hungry.mp4",
      "outputName": "tiger_2_hungry",
      "mode": "full"
    }
  ]
}
```

`mode` 默认是 `full`。需要先批量抠像并人工审核时，使用 `mode: "matte-only"`，脚本只输出 `matted` 透明 PNG 和报告，不生成 Lottie。用户已经人工删除了 `matted` 中不稳定的帧后，使用 `mode: "package-from-matted"`，脚本只用当前剩余 PNG 重新封装，不重新抠像、不补帧。

更多字段和示例见 `references/manifest.md`。

## 核心命令

从 Skill 目录或项目目录运行均可，但路径要写清楚：

```powershell
python scripts\video_to_lottie.py `
  --manifest manifest.json `
  --output outputs `
  --ffmpeg ffmpeg
```

如果 manifest 已经写了 `outputDir`，可以省略 `--output`。

## 本地调用云端抠像的固定入口

需要本地运行 video-to-lottie、但使用云端 GPU 抠像时，优先使用固定包装脚本，不要每次临时拼 SSH 隧道、token、Python 和 ffmpeg：

```powershell
.\scripts\run-local-cloud.ps1 `
  -Manifest D:\path\to\job\manifest.json
```

包装脚本会自动：

- 复用 `C:\Users\EDY\.ssh\spl_baota_nopass_ed25519` 连接 `root@118.178.173.16`。
- 保持 `127.0.0.1:7860 -> 云端 127.0.0.1:7861` 的 SSH 隧道。
- 从服务器 `/www/wwwroot/spl-birefnet/.env` 读取 `MATTING_API_TOKEN` 并写入本进程 `BIRFNET_MATTING_TOKEN`。
- 使用可用的 Python、Pillow、NumPy 和 ffmpeg 运行 `scripts/video_to_lottie.py`。
- 用命令行覆盖抠像参数：`--matting-endpoint http://127.0.0.1:7860/matte/batch --matting-endpoint-type fastapi`。

这种模式下 manifest 只需要写：

```json
{
  "schemaVersion": 2,
  "outputDir": "outputs",
  "matting": { "mode": "external-matting-batch" },
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

如果系统 Python 不可用，先使用 Codex 或环境提供的 Python 运行时。脚本需要：

```text
Python 3.10+
Pillow
NumPy
ffmpeg
```

## 抠像策略

默认优先级：

```text
green-screen：标准绿幕，默认选择
blue-screen：宠物含绿色或反绿明显时使用
direct-matting：非标准绿幕但背景偏黄绿/橄榄绿时的快速颜色抠像
external-matting-batch：复杂背景兜底，调用 BiRefNet/InSPyReNet 等开源模型批量服务
```

不要把纯黑背景作为宠物素材默认方案。黑底容易吃掉深色毛发、眼睛、阴影和边缘细节，只适合光效、粒子、火焰类素材。

`direct-matting` 是针对自然绿背景的兜底方案，不等同于 AI 抠像。验收时必须抽看 WebP 边缘；如果毛发、下巴、脚边出现明显残留，优先建议重新生成纯绿幕/蓝幕视频，或接入 rembg/SAM 类模型后再封装。

接入云端开源模型时，必须使用批处理接口（例如一次上传 zip 帧包并返回透明 PNG zip），不要一帧一次请求。Hugging Face 付费 GPU 可继续用 FastAPI；免费 ZeroGPU 优先用 Gradio，并在 manifest 中设置 `mattingEndpointType: "gradio"`。批处理前仍保留曝光归一化，避免 Seedance 前几帧与后续帧亮度差异导致抠像闪烁。

给 Seedance 或视频生成平台的提示词建议见 `references/seedance-prompts.md`。

## 验收规则

完成后至少检查：

- 交付目录只保留 `preview.html`、每个动作对应的 `.json` 和 `<outputName>_first_frame.png`。
- `preview.html` 能播放对应动作。
- 源视频同级 `_spl_work/run-report.json` 记录每个动作的 `mode`、输出路径、帧数、体积；`matte-only` 应记录 `mattedDir` 和 `readyForReview`；`package-from-matted` 还应记录 `sourceFrameRange`、`missingFrameNumbers` 和 `deletedFramesDetected`。
- Lottie JSON 的 `w/h` 是 `512/512`，`fr` 是 `24`。
- 图片 asset 使用 `data:image/webp;base64,...`，且 `e` 为 `1`。
- 主体应贴近 512x512 画布边缘，不能因为原视频留白而显得过小。
- 背景已透明，角落 alpha 应为透明。
- `default`、`hungry` 等普通动作尽量在 5-7MB；`eating` 若 manifest 写了 `maxSizeMB: 8`，按 8MB 验收。

如果超体积，先报告实际大小和超出比例。不要擅自改画布尺寸；优先建议清理 alpha 边缘、减少边缘噪声，最后才讨论资源帧复用或降低帧率。
