---
name: higgsfield-cinema-workflow
description: |
  Higgsfield / Open-Generative-AI Cinema Studio cinema-grade AI storyboard
  & image-to-video workflow. Use when generating cinematic shots, writing a
  shot list / shot sheet, using Cinema Studio camera/lens/focal/aperture
  controls to produce keyframes, or turning manga (Three Kingdoms /
  Water Margin) into image-to-video motion comics. Trigger words: 电影级分镜、
  Cinema Studio、镜头清单、shot list、图生视频、漫剧、Higgsfield、
  Open-Generative-AI、Muapi、nano-banana-pro、Seedance、Kling I2V、正子公也风、
  IP-Adapter.
argument-hint: "[scene-or-character] [--camera <name>] [--lens <name>] [--focal <mm>] [--aperture <f>] [--aspect 9:16]"
allowed-tools: Bash
---

# Higgsfield Cinema 电影级分镜工作流

## 1. 这个 skill 是什么

把 **Higgsfield / Open-Generative-AI**（社区开源的 AI 图像·视频·电影工作室，仓库 `Anil-matcha/Open-Higgsfield-AI`，可本地 `npm run setup && npm run electron:dev` 运行）的 **Cinema Studio 镜头控制体系** 封装成可复用的分镜方法论，用于：

- 用「相机 + 镜头 + 焦距 + 光圈」四维控制，生成**风格统一、电影感强**的关键帧
- 把关键帧喂给 **Image-to-Video (I2V)** 模型做成微动镜头
- 衔接「漫画→动漫」项目：用正子公也风素材训的 **风格 LoRA + 角色 LoRA + IP-Adapter** 产出关键帧，再 I2V 成 **9:16 竖屏短剧漫剧**

> ⚠️ 依赖说明：该工作室通过 **Muapi.ai** 付费 API 网关调用 420+ 模型（Flux/Kling/Sora/Veo/Seedance…），**需要 Muapi API key**（https://muapi.ai/access-keys）。所谓"本地部署"只是前端本地，模型推理仍走云端（桌面端 Electron 可接 sd.cpp/Wan2GP 本地引擎，但需自备 GPU 服务器）。

## 2. 核心工作流（漫画→电影级漫剧 5 阶段）

```
① 素材/设定  →  ② 关键帧生图(Cinema Studio)  →  ③ 图生视频(I2V)  →  ④ 对口型(Lip Sync)  →  ⑤ 合成竖屏漫剧
```

| 阶段 | 用什么 | 产出 |
|------|--------|------|
| ① 设定分镜 | 本 skill 的 shot-list 模板 + 角色 LoRA/IP-Adapter | 分镜脚本（场次/画面/镜头运动/时长） |
| ② 关键帧 | Cinema Studio（`nano-banana-pro`）或 Image Studio，叠加风格/角色 LoRA + IP-Adapter | 每镜头 1~3 张电影级静帧 |
| ③ 微动 | Video Studio → I2V（Seedance 2.0 I2V / Kling I2V） | 每镜头 5~15s 动态片段 |
| ④ 对白 | Lip Sync Studio（肖像图 + 音频 → 说话视频） | 角色口型同步片段 |
| ⑤ 合成 | 剪辑（CapCut/FFmpeg）→ 9:16 竖屏 + 字幕 + BGM | 成片短剧漫剧 |

## 3. Cinema Studio 镜头控制词表（直接用于 prompt）

Cinema Studio 把下列选择**自动拼进 prompt 的修饰词**，你只需选，不必手敲。完整映射如下：

### 3.1 相机 Camera（成像质感基底）
| 选项 | 拼入 prompt |
|------|-------------|
| Modular 8K Digital | modular 8K digital cinema camera |
| Full-Frame Cine Digital | full-frame digital cinema camera |
| Grand Format 70mm Film | grand format 70mm film camera |
| Studio Digital S35 | Super 35 studio digital camera |
| Classic 16mm Film | classic 16mm film camera |
| Premium Large Format Digital | premium large-format digital cinema camera |

### 3.2 镜头 Lens（光学味道）
| 选项 | 拼入 prompt |
|------|-------------|
| Creative Tilt Lens | creative tilt lens effect |
| Compact Anamorphic | compact anamorphic lens |
| Extreme Macro | extreme macro lens |
| 70s Cinema Prime | 1970s cinema prime lens |
| Classic Anamorphic | classic anamorphic lens |
| Premium Modern Prime | premium modern prime lens |
| Warm Cinema Prime | warm-toned cinema prime lens |
| Swirl Bokeh Portrait | swirl bokeh portrait lens |
| Vintage Prime | vintage prime lens |
| Halation Diffusion | halation diffusion filter |
| Clinical Sharp Prime | ultra-sharp clinical prime lens |

### 3.3 焦距 Focal length（透视/景别）
| 焦距 | 透视描述 | 典型景别 |
|------|----------|----------|
| 8mm | ultra-wide perspective | 大场面/环境史诗 |
| 14mm | wide-angle perspective | 战场全景 |
| 24mm | wide-angle dynamic perspective | 动作/冲锋 |
| 35mm | natural cinematic perspective | 标准叙事（人眼感） |
| 50mm | standard portrait perspective | 人物半身 |
| 85mm | classic portrait perspective | 特写/情绪脸 |

### 3.4 光圈 Aperture（景深）
| 光圈 | 效果 |
|------|------|
| f/1.4 | shallow depth of field, creamy bokeh（浅景深·虚化） |
| f/4 | balanced depth of field（均衡） |
| f/11 | deep focus clarity, sharp foreground to background（全清晰·大景深） |

### 3.5 画幅 / 分辨率
- 画幅 Aspect Ratio：`16:9` / `21:9` / `9:16` / `1:1` / `4:5`（漫剧用 `9:16`）
- 分辨率 Resolution：`1K` / `2K` / `4K`

## 4. Prompt 拼装公式（来自源码 buildNanoBananaPrompt）

```
{basePrompt}, shot on a {camera}, using a {lens} at {focal}mm ({perspective}), aperture {aperture}, {depthEffect}, cinematic lighting, natural color science, high dynamic range, professional photography, ultra-detailed, 8K resolution
```

- **模型**：`nano-banana-pro`（文生图）/ `nano-banana-pro-edit`（图生图，上传参考图时）
- **负向词**：`blurry, low quality, distortion, bad composition`
- **示例**（三国·长坂坡 赵云冲锋）：
  ```
  Zhao Yun in white armor charging on white horse through enemy lines, dust and arrows, war banner, shot on a premium large-format digital cinema camera, using a classic anamorphic lens at 24mm (wide-angle dynamic perspective), aperture f/4, balanced depth of field, cinematic lighting, natural color science, high dynamic range, professional photography, ultra-detailed, 8K resolution
  ```

## 5. 图生视频（I2V）模型速查（Video Studio）

| 用途 | 模型 | 要点 |
|------|------|------|
| 关键帧动画（首选） | **Seedance 2.0 I2V** | 最多 9 张参考图；画幅 16:9/9:16/4:3/3:4；时长 5/10/15s；质量 basic/high |
| 电影感强 | Kling I2V / Veo3 I2V / Runway I2V | 运动幅度大、镜头稳 |
| 本地/开源 | Wan I2V | 可接本地引擎 |
| 风格化 | Midjourney I2V / Grok Imagine I2V | Grok 支持 15s、fun/normal/spicy 模式 |

> 工作流：把阶段②的关键帧作为**首帧/参考图**上传到 I2V 模型，prompt 写"镜头运动"（缓慢推近 / 横移 / 环绕），时长先 5s 验证再上 15s。

## 6. 对口型（Lip Sync Studio）

| 模式 | 输入 | 模型 |
|------|------|------|
| 肖像 + 音频 | 一张人物图 + 一段音频 | Infinite Talk / Wan 2.2 Speech / LTX 2.3 Lipsync（480p~1080p） |
| 视频 + 音频 | 已有视频 + 音频 | Sync Lipsync / LatentSync / Creatify Lipsync |

## 7. 与「三国/水浒漫画动漫化」项目的衔接

用正子公也风插画（百花三国志 132 张 + 梁山 108 将 133 张 + 水浒三卷 764 张）训的 **风格 LoRA + 角色 LoRA + IP-Adapter** 是本工作流的上游：

1. **风格锁定**：训「正子公也厚涂」风格 LoRA（rank 32），所有关键帧自动统一画风。
2. **角色一致**：刘关张赵诸 / 宋江林冲武松 等 S 级角色各训 LoRA（rank 8~16）；配角用 IP-Adapter 推理时丢参考图。
3. **生图**：Cinema Studio 生成关键帧时，在 basePrompt 后追加风格/角色 LoRA 触发词 + 第 3 节镜头控制词。
4. **动态化**：关键帧 → Seedance 2.0 I2V / Kling I2V。
5. **成片**：9:16 竖屏 + 字幕 + TTS 旁白（可再走 Lip Sync 让角色"说话"）。

> 在本地算力到位前，可用 Muapi 的 `nano-banana-pro` + Cinema Studio 镜头控制**先出 MVP 关键帧**（不依赖本地 LoRA，靠 prompt 近似正子公也风），验证分镜与镜头语言。

## 8. 本地运行方式（Open-Higgsfield-AI）

```bash
git clone https://github.com/Anil-matcha/Open-Higgsfield-AI.git
cd Open-Higgsfield-AI
npm run setup          # 拉子模块 + 装依赖 + 构建 workspace（必需）
npm run dev            # Next.js 网页版 → http://localhost:3000
# 或桌面版：
npm run electron:dev   # Electron 桌面端（推荐，体验最佳）
```
- 首次使用填 **Muapi API key**（存在浏览器 localStorage）。
- 子模块 `packages/Vibe-Workflow`、`packages/Open-Poe-AI`、`packages/Open-AI-Design-Agent` 需 `--recurse-submodules` 或 `npm run setup` 拉取，缺失会报 "Couldn't find a 'pages' directory"。
- 桌面端可在 Settings → Local Models 配置 sd.cpp / Wan2GP 跑本地推理。

## 9. 注意与边界

- **版权**：正子公也原作仅用于个人研究/风格学习；商用需授权或仅作风格参考自绘。Higgsfield 的《Hell Grind》提示词可学习其镜头语言，不要直接搬运受版权素材。
- **成本**：Muapi 按调用计费，I2V/高清 4K 较贵，先 1K/2K + 5s 试片。
- 本 skill 是**方法论 + prompt 词表 + 衔接方案**，不替你付 Muapi 费用、不自动跑 `npm install`（重依赖装到 venv/本地，需你批准）。
