# Manifest 参考

Manifest 用来描述本次要转换的动作列表。动作名、输入文件、体积限制都放在这里，避免把动作清单写死在 `SKILL.md` 或脚本里。

## 顶层字段

```json
{
  "schemaVersion": 2,
  "outputDir": "outputs",
  "workDir": "_workfiles",
  "canvas": [512, 512],
  "timelineFps": 24,
  "webpQuality": 80,
  "backgroundMode": "green-screen",
  "normalizeExposure": true,
  "exposureWarmupFrames": 12,
  "fitSubjectToCanvas": true,
  "subjectMarginPx": 18,
  "subjectAlphaThreshold": 16,
  "defaultMaxSizeMB": 7,
  "actions": []
}
```

- `schemaVersion`：推荐新任务写 `2`；旧 manifest 不写也能继续运行。
- `outputDir`：可选，交付物输出目录；写了以后命令行可以省略 `--output`。脚本会在这里保留 `preview.html`、每个动作的 JSON 和首帧透明 PNG。
- `workDir`：可选，中间文件根目录。默认不写，脚本会按源视频同级目录创建 `_spl_work/<outputName>/matted`、`webp` 等目录；如果显式写到 `outputDir` 下面，脚本会自动改用源视频同级的 `_spl_work`，避免污染交付目录。
- `canvas`：输出画布，默认 `[512, 512]`。
- `timelineFps`：Lottie 时间轴帧率，默认 `24`。
- `webpQuality`：WebP 压缩质量，默认 `80`。
- `backgroundMode`：`green-screen`、`blue-screen`、`direct-matting` 或 `external-matting-batch`。
- `normalizeExposure`：是否在抠像前做整段曝光归一化，默认 `true`，用于修正 Seedance 前几帧亮度/曝光跳变。
- `exposureWarmupFrames`：曝光归一化重点处理的开头帧数，默认 `12`；后续帧只作为亮度参考，不强行改动。
- `exposureMaxGain`：可选，单帧最大亮度增益，默认 `1.18`。
- `exposureMinGain`：可选，单帧最小亮度增益，默认 `0.84`。
- `fitSubjectToCanvas`：是否根据透明 alpha 主体框统一缩放，让角色贴近 512x512 画布边缘，默认 `true`。
- `subjectMarginPx`：主体缩放后距离画布边缘的目标边距，默认 `18`。
- `subjectAlphaThreshold`：计算主体框时使用的 alpha 阈值，默认 `16`。
- `mattingEndpoint`：`external-matting-batch` 时使用的批量抠像 API。FastAPI 通常写完整 `/matte/batch` URL；Gradio 通常写 Space 根地址。
- `mattingEndpointType`：可选，`auto`、`fastapi` 或 `gradio`，默认 `auto`。
- `mattingApiName`：可选，Gradio Space 的 API 名称，默认 `matte_zip`。
- `mattingTokenEnv`：可选，从环境变量读取 API token，例如 `BIRFNET_MATTING_TOKEN`。
- `mattingBatchSize`：可选，每批上传帧数，默认 `32`。
- `mattingTimeoutSec`：可选，单批请求超时秒数，默认 `300`。
- `reviewMatted`：可选，云端抠像结束后打开 `matted` 文件夹并等待人工审核，默认 `false`。
- `defaultMaxSizeMB`：没有单独指定时的体积目标，默认 `7`。
- `actions`：动作数组。

## v2 分组字段

新任务建议使用分组结构，减少顶层字段拥挤。旧的平铺字段仍兼容。

```json
{
  "schemaVersion": 2,
  "outputDir": "D:/Codex project/交付/tiger/虎2",
  "workDir": "D:/20260611单词王宠物更新/虎png/2/_workfiles",
  "matting": {
    "mode": "external-matting-batch",
    "endpoint": "https://your-space.hf.space",
    "endpointType": "gradio",
    "apiName": "matte_zip",
    "tokenEnv": "BIRFNET_MATTING_TOKEN",
    "batchSize": 32,
    "timeoutSec": 300,
    "reviewMatted": true
  },
  "postprocess": {
    "normalizeExposure": true,
    "exposureWarmupFrames": 12,
    "exposureMinGain": 0.84,
    "exposureMaxGain": 1.18,
    "fitSubjectToCanvas": true,
    "subjectMarginPx": 18,
    "subjectAlphaThreshold": 16,
    "singleActionPreview": true
  },
  "actions": []
}
```

- `matting.mode`：等同旧字段 `backgroundMode`，可写 `green-screen`、`blue-screen`、`direct-matting`、`external-matting-batch`。
- `matting.endpoint` / `endpointType` / `apiName`：等同旧字段 `mattingEndpoint` / `mattingEndpointType` / `mattingApiName`。
- `matting.reviewMatted`：云端抠像完成后暂停，打开透明 PNG 文件夹供人工删除频闪帧；按 Enter 后继续封装。
- `postprocess.singleActionPreview`：默认 `true`，为每个动作生成 `<outputName>_preview.html`。

## 动作字段

```json
{
  "name": "eating",
  "outputName": "tiger_2_eating",
  "input": "inputs/eating.mp4",
  "mode": "full",
  "maxSizeMB": 8,
  "durationSec": 3,
  "backgroundMode": "green-screen",
  "normalizeExposure": true,
  "fitSubjectToCanvas": true,
  "subjectMarginPx": 18
}
```

- `name`：输出文件名主体，例如 `eating` 会输出 `eating.json`。
- `outputName`：可选，实际输出文件名主体；例如 `tiger_2_eating` 会输出 `tiger_2_eating.json`。不填则等于 `name`。
- `input`：MP4 路径，相对 manifest 所在目录解析。
- `mode`：可选，默认 `full`。支持 `full`、`matte-only` 和 `package-from-matted`。
- `maxSizeMB`：该动作的体积目标；不填则使用顶层 `defaultMaxSizeMB`。
- `durationSec`：可选，指定只截取前几秒。
- `backgroundMode`：可选，覆盖顶层背景模式。
- `normalizeExposure`：可选，覆盖顶层曝光归一化开关。
- `fitSubjectToCanvas`：可选，覆盖顶层主体贴边缩放开关。
- `subjectMarginPx`：可选，覆盖顶层主体贴边边距。
- `subjectAlphaThreshold`：可选，覆盖顶层主体框 alpha 阈值。
- `workDir`：可选，覆盖顶层中间文件根目录。
- `mattedDir`：可选，`package-from-matted` 时直接指定要读取的透明 PNG 文件夹。

## 动作 mode

### `full`

默认完整流程：

```text
阶段 1：MP4 -> 抽帧 -> 曝光处理 -> 抠像 -> matted PNG
阶段 2：matted PNG -> 主体贴边 -> WebP -> Lottie JSON -> preview/report
```

如果使用 `--keep-work`，中间文件会保留到 `<workDir>/<outputName>/`；没有写 `workDir` 时，保留到 `<outputDir>/_workfiles/<outputName>/`。

### `matte-only`

用于批量执行第一阶段，停在透明 PNG 审核状态：

```json
{
  "name": "hungry",
  "outputName": "tiger_2_hungry",
  "mode": "matte-only",
  "input": "inputs/hungry.mp4",
  "backgroundMode": "external-matting-batch"
}
```

这个模式会抽帧、调用外部抠像并把结果保留在 `<workDir>/<outputName>/matted`。它不会生成 WebP、Lottie 或预览页，适合大批量素材先统一抠像，再人工删除频闪/异常帧。后续用 `package-from-matted` 完成第二阶段。

`run-report.json` 会记录：

- `mattedDir`：可人工审核的透明 PNG 文件夹。
- `sourceFrames`：源视频抽出的帧数。
- `readyForReview`：为 `true`。
- `packaged`：为 `false`。

### `package-from-matted`

用于用户人工删除 `matted` 里不稳定帧之后重新合成：

```json
{
  "name": "hungry",
  "outputName": "tiger_2_hungry",
  "mode": "package-from-matted",
  "mattedDir": "D:/20260611单词王宠物更新/虎png/2/_workfiles/tiger_2_hungry/matted"
}
```

这个模式只读取当前 `mattedDir` 中剩余的 PNG，按原始文件名排序后连续重编号为 WebP，再封装成 JSON。脚本不会重新请求云端抠像，也不会补回被删除的帧。

`run-report.json` 会记录：

- `mattedSource`：使用的 matted 文件夹。
- `sourceFrameRange`：剩余帧的原始帧号范围，例如 `40-97`。
- `sourceFrameNumbers`：实际使用的原始帧号。
- `missingFrameNumbers`：范围内缺失的帧号。
- `deletedFramesDetected`：检测到起始帧不是 1 或中间有缺帧时为 `true`。

## 当前宠物项目示例

```json
{
  "schemaVersion": 2,
  "outputDir": "outputs",
  "canvas": [512, 512],
  "timelineFps": 24,
  "webpQuality": 80,
  "backgroundMode": "green-screen",
  "defaultMaxSizeMB": 7,
  "actions": [
    { "name": "default", "outputName": "tiger_2_default", "input": "inputs/default.mp4" },
    { "name": "hungry", "outputName": "tiger_2_hungry", "input": "inputs/hungry.mp4" },
    { "name": "eating", "outputName": "tiger_2_eating", "input": "inputs/eating.mp4", "maxSizeMB": 8, "durationSec": 3 }
  ]
}
```

## 非标准绿背景示例

如果视频背景不是纯绿幕，而是偏橄榄绿的自然背景，可以先试：

```json
{
  "backgroundMode": "direct-matting",
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

这种模式只做快速颜色抠像，不保证毛发级边缘质量。输出后必须检查 `workfiles/<action>/webp/` 中的帧。

## 批量外部抠像服务

复杂边缘或毛发质量要求高时，使用 `external-matting-batch` 接入 BiRefNet / InSPyReNet 等开源模型服务。服务应批量处理帧，避免一帧一次请求：

```json
{
  "backgroundMode": "external-matting-batch",
  "mattingEndpoint": "https://your-space.hf.space",
  "mattingEndpointType": "gradio",
  "mattingApiName": "matte_zip",
  "mattingTokenEnv": "BIRFNET_MATTING_TOKEN",
  "mattingBatchSize": 32,
  "mattingTimeoutSec": 300,
  "normalizeExposure": true,
  "fitSubjectToCanvas": true,
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

推荐 API 约定：

```text
POST /matte/batch
Authorization: Bearer <token>     # 如果配置了 mattingTokenEnv
Content-Type: multipart/form-data

fields:
  frames: zip 文件，内部为 frame_00001.png ...
  output: rgba_png_zip

response:
  zip 文件，内部为同名 RGBA PNG
```

外部服务必须保持输入输出文件名一致。脚本应在收到透明 PNG 后继续执行主体贴边、WebP 压缩和 Lottie 封装。

如果使用 Hugging Face ZeroGPU，优先使用 Gradio Space。此时本地运行脚本需要安装 `gradio_client`，manifest 可以写成：

```json
{
  "backgroundMode": "external-matting-batch",
  "mattingEndpoint": "https://your-space.hf.space",
  "mattingEndpointType": "gradio",
  "mattingApiName": "matte_zip",
  "actions": [
    { "name": "default", "input": "inputs/default.mp4" }
  ]
}
```

### 命令行覆盖

本地调用固定云端服务器时，可以把 endpoint、token 环境变量和批处理参数交给包装脚本或命令行覆盖，manifest 只保留任务本身：

```powershell
python scripts\video_to_lottie.py `
  --manifest manifest.json `
  --matting-endpoint http://127.0.0.1:7860/matte/batch `
  --matting-endpoint-type fastapi `
  --matting-token-env BIRFNET_MATTING_TOKEN `
  --matting-batch-size 8 `
  --matting-timeout-sec 900 `
  --review-matted
```

日常推荐使用：

```powershell
.\scripts\run-local-cloud.ps1 -Manifest D:\path\to\manifest.json
```

`run-local-cloud.ps1` 默认开启人工审核暂停。云端抠像完成后会打开源视频同级 `_spl_work/<outputName>/matted`，删除频闪 PNG 后回到终端按 Enter，脚本会用剩余帧继续生成 Lottie。某次不需要审核时可加 `-ReviewMatted:$false`。
