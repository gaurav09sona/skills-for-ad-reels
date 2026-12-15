# video-to-lottie

[中文说明](README.zh-CN.md) | [English README](README.en.md)

`video-to-lottie` 是一个 Codex skill，用来把 Seedance 或其他视频生成平台产出的短动作 MP4，批量转换成交付用的内嵌式 Lottie JSON。

它适合处理短动作视频，尤其是绿幕、蓝幕，或已经接入 AI 抠像服务的视频。默认输出为 `512x512` 画布、WebP alpha 帧、base64 内嵌图片资源，并附带本地预览页和体积报告。

## 功能

- 使用 ffmpeg 从 MP4 中抽帧。
- 按配置去除背景。
- 修正 Seedance 视频前几帧常见的曝光/亮度跳变。
- 根据透明 alpha 主体框，把角色统一缩放到接近 512x512 画布边缘，避免上线后看起来太小。
- 将透明帧编码为 WebP alpha。
- 将所有帧以内嵌 base64 图片资源写入 Lottie JSON。
- 生成 `preview.html` 和 `size-report.json`，方便本地验收。
- 支持两段式工作流：先抽帧和抠像到 `matted` PNG，再从透明 PNG 封装 WebP、Lottie、预览页和报告。

## 默认输出规格

```text
画布：512x512
时间轴：24 fps
图片格式：WebP alpha
WebP 质量：80
图片资源：data:image/webp;base64 内嵌
主体边距：默认约 18px
普通动作体积目标：每个 5-7 MB
```

## 仓库结构

```text
SKILL.md
README.md
README.zh-CN.md
README.en.md
scripts/
  video_to_lottie.py
references/
  manifest.md
  seedance-prompts.md
agents/
```

配套的 Hugging Face BiRefNet FastAPI 批量抠像服务放在同一个 GitHub 仓库的独立分支：

```text
hf-birefnet-fastapi-space
```

## 运行依赖

```text
Python 3.10+
Pillow
NumPy
ffmpeg
```

安装 Python 依赖：

```powershell
pip install Pillow numpy
```

## 基础用法

建议项目目录这样组织：

```text
inputs/
  default.mp4
  hungry.mp4
manifest.json
outputs/
```

运行命令：

```powershell
python scripts\video_to_lottie.py `
  --manifest manifest.json `
  --output outputs `
  --ffmpeg ffmpeg `
  --keep-work
```

`--keep-work` 是可选参数。调试抠像边缘、透明背景或 WebP 质量时建议开启，它会保留抽帧、抠像后 PNG 和 WebP 中间文件。

需要批量先抠像再人工审核时，把 action 的 `mode` 写成 `matte-only`。审核删除异常 PNG 后，再用 `mode: "package-from-matted"` 从当前 `matted` 文件夹重新封装。

## Manifest 示例

```json
{
  "canvas": [512, 512],
  "timelineFps": 24,
  "webpQuality": 80,
  "backgroundMode": "green-screen",
  "normalizeExposure": true,
  "fitSubjectToCanvas": true,
  "subjectMarginPx": 18,
  "defaultMaxSizeMB": 7,
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" },
    { "name": "hungry", "input": "inputs/hungry.mp4" }
  ]
}
```

完整 manifest 字段说明见：

[references/manifest.md](references/manifest.md)

## 抠像模式

```text
green-screen
blue-screen
direct-matting
external-matting-batch
```

`green-screen` 和 `blue-screen` 是本地快速色键抠像，适合标准纯色背景。

`direct-matting` 是本地边缘连通颜色抠像，适合非标准但明显偏绿的背景。它速度快，但不是 AI 模型级别质量，毛发和阴影边缘需要重点验收。

`external-matting-batch` 会调用外部批量抠像 API，例如配套的 BiRefNet FastAPI 或 Gradio 服务。脚本会上传帧 zip，并期待返回同名 RGBA PNG zip。

本地固定云端包装脚本会在云端抠像完成后打开 `matted` 透明 PNG 文件夹并暂停。删除频闪或异常帧后，回到终端按 Enter，脚本会用剩余帧继续封装；如果某次不需要暂停，可运行 `.\scripts\run-local-cloud.ps1 -Manifest manifest.json -ReviewMatted:$false`。

外部批量抠像配置示例：

```json
{
  "backgroundMode": "external-matting-batch",
  "mattingEndpoint": "https://your-space.hf.space",
  "mattingEndpointType": "gradio",
  "mattingApiName": "matte_zip",
  "mattingBatchSize": 8,
  "mattingTimeoutSec": 600,
  "normalizeExposure": true,
  "fitSubjectToCanvas": true,
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

如果云端服务设置了 API token，可以把 `mattingTokenEnv` 配成环境变量名。FastAPI 模式会以 `Authorization: Bearer <token>` 形式发送；Gradio 模式会把 token 作为 `matte_zip` 的第二个参数传入。本地调用 Gradio Space 需要安装 `gradio_client`。

## 输出文件

交付目录只保留用于验收和接入的文件：统一 demo 预览、每个动作的 Lottie JSON、每个动作最终嵌入 JSON 的首帧透明 PNG。

```text
outputs/
  preview.html
  default.json
  default_first_frame.png
```

中间文件、运行报告和体积报告会保留在源视频同级目录：

```text
<source-video-dir>/_spl_work/
  size-report.json
  run-report.json
  <outputName>/
    frames/
    matted/
    webp/
```

其中：

- `frames/` 是 ffmpeg 抽出的原始帧。
- `matted/` 是抠像后的透明 PNG。
- `webp/` 是最终写入 Lottie 的 WebP alpha 帧。

## 验收清单

- Lottie 的 `w` 和 `h` 是 `512`。
- Lottie 的 `fr` 是 `24`。
- 图片资源使用 `data:image/webp;base64,...` 内嵌。
- 背景已经透明。
- 主体角色足够大，接近画布边缘，但没有被裁切。
- 前几帧没有明显曝光跳变或闪烁。
- 毛发、下巴、脚边、尾巴等边缘没有明显绿边或灰边。
- JSON 体积在该动作的预算范围内。
