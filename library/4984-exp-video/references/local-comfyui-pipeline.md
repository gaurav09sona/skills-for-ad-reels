# 本地 ComfyUI 分层出图流水线（Qwen-Image-2512）

本地 RTX 4070 12GB 上已验证的出图路线，是阶段 3 风格锁定与关键帧的**首选方案**：不依赖图像插件的签名 URL 与安全策略，Qwen-Image 可直接生成清晰正确的中英文标题文字（相对 SDXL 的关键升级），配合 SAM 抠图做四层合成。无本地环境时退回 `style-lock.md` 的图像插件路线。

## 环境与模型清单

- ComfyUI 本地服务 `http://127.0.0.1:8188`，venv = `D:\ComfyUI\venv`，GPU RTX 4070 12GB，RAM 34GB。
- 必装节点包：ComfyUI-GGUF（city96/ComfyUI-GGUF，提供 `UnetLoaderGGUF`）。
- 模型文件：

| 文件 | 位置 | 大小 | ModelScope repo |
|---|---|---|---|
| `qwen-image-2512-Q4_K_M.gguf` | `models\diffusion_models\` | 13.2GB | `unsloth/Qwen-Image-2512-GGUF` |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | `models\text_encoders\` | 9.4GB | `Comfy-Org/Qwen-Image_ComfyUI` |
| `qwen_image_vae.safetensors` | `models\vae\` | 254MB | `Comfy-Org/Qwen-Image_ComfyUI` |

- 下载用 ModelScope SDK 分块并发下载：`pip install modelscope` 后 `modelscope download --model <repo> <文件名> --local_dir <目标目录>`，8 线程分块聚合约 60–80MB/s。
- SAM 抠图权重：`D:\ComfyUI\models\sam\sam_vit_b_01ec64.pth`（vit_h 存在时优先）。

## 服务启动注意事项

- **必须加 `--disable-pinned-memory`**：否则 pinned memory 挤占页缓存，GGUF 权重每步从机械盘重读，单步 325s；加参数后 13s/步。这是 25 倍差距，启动命令里漏掉它整条流水线不可用了。
- 生图时系统 RAM 紧张：跑图前关掉浏览器等大内存程序。
- 单图 1664×928 / 50 步 ≈ 12.5 分钟（瓶颈是 D 盘机械盘换页）。赶时间可降到 25–30 步，或挂 lightx2v Lightning LoRA 提速。

## API 出图规范

工作流以 JSON 提交，范本是 `D:\ComfyUI\qwen2512_request.json`。节点结构（固定不动，只改文本/尺寸/种子）：

```
UnetLoaderGGUF(11) → ModelSamplingAuraFlow(12, shift=3.1) → KSampler(3)
CLIPLoader(10, type=qwen_image) → CLIPTextEncode(6 正向 / 8 负向) → KSampler(3)
EmptySD3LatentImage(5, 1664×928) → KSampler(3)
VAELoader(13) + KSampler(3) → VAEDecode(14) → SaveImage(15)
```

提交与取图模式（纯 `urllib`，不装依赖）：

1. `POST /prompt`，body = `{"prompt": <工作流 dict>}`，拿回 `prompt_id`。
2. 每 2 秒轮询 `GET /history/<prompt_id>`，直到 `status.completed`；`status_str == "error"` 立即报错退出。
3. 从 `outputs` 里取 `SaveImage` 节点的 filename/subfolder，拼 `GET /view?filename=...&subfolder=...&type=output` 下载到目标目录。

参数表（已验证值，勿随意改）：

| 参数 | 值 | 说明 |
|---|---|---|
| steps | 50 | 赶时间可 25–30，质量略降 |
| cfg | 4.0 | Qwen-Image 官方推荐区间 |
| sampler / scheduler | euler / simple | |
| shift | 3.1 | ModelSamplingAuraFlow，必须挂在 UNet 后 |
| 分辨率 | 1664×928 | 16:9 横屏；元素层可 1024×1024 |
| 负向提示词 | 中文负向块 | 见脚本常量，原样复用 |

通用脚本：`scripts/comfy_qwen_layer.py` 封装以上全部逻辑（风格后缀与中文负向为脚本常量），单层出图一条命令：

```
python scripts/comfy_qwen_layer.py --prompt "场景描述" --out-dir output/shot01 --out-name background [--isolated] [--seed N] [--steps 50]
```

## 分层出图策略

每镜头拆四层，分别生成、分别验收：

| 层 | 尺寸 | 内容要求 |
|---|---|---|
| background | 1664×928 | 纯场景底板（质感底/地图/建筑），**不含人物、道具**；可含标题文字 |
| environment | 1024×1024 + `--isolated` | 中景环境元素（钟楼、机房、山体），单一主体 |
| character | 1024×1024 + `--isolated` | 人物单主体，逐字复用人物描述块 |
| props | 1024×1024 + `--isolated` | 道具单主体（电路板、锤子、放大镜） |

- **元素隔离句式**：元素层加 `--isolated`，脚本自动在场景描述前拼隔离子句（单一主体居中、纯色羊皮纸底、留足边缘），保证 SAM 能干净抠出。
- **合成**：旧管线 `D:\ComfyUI\output\ken_thompson_storyboard_v2\composite_shot.py` 直接可用——SAM 点提示抠图（保留撕纸白边）+ PIL 按 `shot_layout.json`（canvas / layers: name, x, y, target_w, rotation_deg）合成；缺布局文件会自动生成默认值，改坐标重跑即可。抠图掩码细节参考 `D:\ComfyUI\output\ken_thompson_storyboard\extract_layers.py`。
- **阶段门（必须遵守）**：先试点 1 个镜头走通"四层生成 → 抠图 → 合成 → 用户确认"全流程，确认后再放量生成全部镜头。不要跳过试点直接批量。

## 角色一致性三防线

1. **固定人物描述块逐字复用**：把角色的年龄、眼镜、发型、服装写成一段英文描述块，所有镜头所有层原样复制，只换动作——与风格块同一纪律。
2. **Qwen-Image-Edit-2511 参考图编辑**：以首个确认镜头的人物图为参考，用 Edit 模型做"同人不同动作"生成。ModelScope repo `Qwen/Qwen-Image-Edit-2511`，GGUF 版 `unsloth/Qwen-Image-Edit-2511-GGUF`，配套 lightx2v Lightning LoRA 加速。
3. **角色 LoRA 微调兜底**：前两道仍漂移时，用已确认的角色图集微调 LoRA。

按顺序启用，不要一上来就微调。

## 风格块写法

纪律与 `style-lock.md` 相同：风格块逐字锁定、每镜头只换动作块。已验证的档案拼贴纪录片信息风（测试图 `D:\ComfyUI\output\qwen2512_test\qwen2512_test_00001_.png`，中英标题文字清晰正确）：

```
editorial paper collage infographic, archival documentary style: strict grid
modular layout, vintage kraft paper texture, halftone Ben-Day dots, limited
palette of mustard yellow, brick red, dark teal, black and parchment beige,
ripped paper edges, flat graphic design, no gradients
```

- Qwen 可以直接生成真实文字：标题层在提示词里用引号写明，如 `black bold condensed headline text 'KEN THOMPSON' at top and Chinese subheading '肯·汤普森：从伯克利到贝尔实验室'`。
- 但真实数据图表仍归 Remotion 代码渲染——核心原则 1 不变，模型只写标题类美术文字。
- 中文负向块（脚本常量，原样复用）：`低分辨率，低画质，肢体畸形，手指畸形，画面过饱和，蜡像感，人脸无细节，过度光滑，画面具有AI感。构图混乱。文字模糊，扭曲`

## 已知坑清单

- **忘加 `--disable-pinned-memory`**：单步 325s，见"服务启动注意事项"。
- **SDXL 写实微调底模不适合平面编辑风**：幻觉场景、文字乱码——这是弃用旧管线的根本原因，不要回退。
- **16 色 ImageQuantize 压垮简单图层**：旧 SDXL 管线的量化/锐化后处理在 Qwen 路线里已删除，直接保存 VAEDecode 输出。
- **生图时 RAM 紧张**：跑图前关大内存程序，否则换页进一步拖慢机械盘。
- **批量前不试点**：四层任何一层翻车都会污染合成，先 1 镜走通再放量。
