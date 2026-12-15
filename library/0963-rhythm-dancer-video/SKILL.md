---
name: rhythm-dancer-video
description: 把一张角色定妆照做成“绿幕舞蹈 + 节拍可视化舞台”的网页和可发布 MP4（Claudia Explains / Rhythm Girl 那类帖子的做法）：图生视频模型（默认 muse2api，可换 Kling/Wan/Veo/Seedance 等任意支持首帧的模型）生成绿幕首帧和链式连续舞蹈，自动检测裁剪片尾推镜并消除接缝缓冲，WebGL 实时抠像，自动测速与节拍网格编曲或欧几里得节奏鼓组，表盘/灯光/粒子/镜头踩鼓点，支持 Playwright 逐帧导出与受限沙箱 Python 离线 1080p 回退渲染。用于“复刻那个跳舞+节奏表盘的视频”“让某个角色在舞台上跟鼓点跳舞”“换角色/换节奏/重新导出”。不用于纯代码画人物动画，也不用于普通短剧镜头生产。
---

# Rhythm Dancer Video

核心思路：**舞蹈交给视频模型，代码只做它擅长的**（抠像、节拍、HUD、灯光、镜头、导出）。不要尝试用 SVG/骨骼手写舞蹈，也不要为了卡点去变速/倒放舞蹈——那样会一顿一顿（已验证失败）。舞蹈原速连续播放，鼓点驱动的是灯光、表盘、光环、镜头和人物光晕。

## 视频模型：不绑定 Muse

流程对模型只有这几条要求，满足就能替换：

1. **图生视频且首帧可控**：能以给定图片作为第一帧（first frame / image-to-video）。只支持“参考图风格”而不锁首帧的模型做不了链式接缝。
2. **单段 ≥5 秒、全身入镜、静止机位**，并能保持纯绿背景（提示词里写明；生成后抽帧检查）。
3. **角色一致性**：多段之间人物不走样。弱的模型要在每段提示词里重复外观描述（`--look` 已自动做）。
4. 能拿到 mp4 文件。

不要求模型懂节拍：舞蹈本来就不踩点，鼓点由页面负责。

- 默认后端是 muse2api（`scripts/muse_client.py`）。
- 换模型：`chain_dance.py --generator '命令模板'`，每段调用一次，占位符 `{first}` 首帧图、`{prompt_file}` 提示词文件、`{out}` 输出 mp4、`{seconds}`、`{ratio}`；命令写出 `{out}` 并返回 0 即可。为新模型写个小包装脚本即可，其余步骤（拼接、抠像、导出）不变。
- 绿幕首帧同理：任何图生图/编辑模型都行（如原生生图工具或 `make_greenscreen.py`），只要产出全身、纯绿背景（`#00FF00`）、角色服装/配饰避开绿色的首帧图。

## 付费、安全与确认边界

- 每张绿幕首帧 1 次生图，每段新 clip 1 次生视频（Muse 用账号免费周额度；其他模型可能按次扣费）。**生成前告诉用户要生成几次并取得确认**；已有的 clip 会被复用，失败后重跑不会重复生成。
- 角色若有授权限制（例如非商用、需署名），交付时提醒。
- 任何后端的密钥都只从环境变量或本地 `.env` 读取（Muse：`MUSE2API_KEY` / `MUSE2API_ENV`），不得打印、写入代码、提示词文件或回复。
- 在桌面沙箱客户端中执行多段生成时，将整条链式提交与轮询合并进单次后台命令，避免拆成多次联网调用反复触发授权弹窗。

## 环境

- muse2api（默认后端）：设置 `MUSE2API_BASE` 与 `MUSE2API_KEY`（或 `MUSE2API_ENV`）。用前先 `GET /v1/models` 确认鉴权通。
- 本机需要 `ffmpeg`、Python3 + `opencv-python` + `numpy` + `scipy` + `pillow`、Node + `playwright` 包（浏览器优先复用 `~/Library/Caches/ms-playwright` 中已有的 Chromium）。
- 脚本都在 `scripts/`，用 `python3 <skill>/scripts/xxx.py` 调用（`muse_client.py` 与它们同目录，自动导入）。

## 流程

1. **建舞台目录**：`python3 scripts/new_stage.py OUT_DIR` 复制 `assets/stage/index.html` 和 `stage.json`（若做极简独舞舞台可再覆盖 `assets/stage-solo/index.html`）。修改 `stage.json` 的标题、BPM、段落与素材文件名，说明见 [references/stage-config.md](references/stage-config.md)。
2. **绿幕首帧**（1 次生图）：`python3 scripts/make_greenscreen.py 定妆照 OUT_DIR/poster.png --look "英文外观描述"`。必须看图确认：人物一致、全身含脚留有边距、背景纯绿无阴影、双手自然微张不交叉。
3. **链式舞蹈与防推镜裁剪**（N 次生视频）：`python3 scripts/chain_dance.py OUT_DIR/poster.png OUT_DIR/clips --look "同上" --move "第1段编舞" --move "第2段" ... [--generator ...]`。
   - **片尾推镜防拒答**：视频模型常在 10s 片段最后 1–2s（如 `8.8s` 附近）自动推镜跳切成半身特写；若直接抽末帧喂给下一段，会与 `Whole body including feet always fully in frame` 冲突导致模型连续只回文本拒答。`chain_dance.py` 已默认内置调用 `scripts/trim_pushin.py`：对**中间段**在脚底逼近底边（`ymax >= 98.1%`）或宽高突增前 3 帧自动裁断；对**收尾末段**（`--final`）仅在底边贴死且前景宽度放大 `> 1.30x` 时才裁，保留正常迈步。单段手工补裁可运行 `python3 scripts/trim_pushin.py CLIP.mp4 [--final]`。
4. **消除接缝停顿与拼接**：
   - 推荐（消除首尾缓冲顿挫）：`python3 scripts/smooth_dance.py OUT_DIR/clips/clips.json OUT_DIR/dancer.mp4 --length <循环秒数> --fps 30`（自动对齐轻微尺度漂移，并仅在每个接缝附近的低运动停顿帧做自适应提速）。
   - 常规交叉淡入拼接：`python3 scripts/join_clips.py OUT_DIR/clips/clips.json OUT_DIR/dancer.mp4 --length <循环秒数>`。核对报告的 `joint` 帧差是否低于或接近 `normal step`。
5. **自动测速与编曲（推荐）**：
   - `python3 scripts/detect_tempo.py OUT_DIR/dancer.mp4 OUT_DIR/tempo.json`：从角色动作估出自然 BPM 与第一拍相位 `phase`。
   - `python3 scripts/compose_song.py OUT_DIR OUT_DIR/tempo.json`：在固定节拍网格上生成完整编曲 `music.wav` 与驱动舞台灯光的 `cues.json`。
6. **预览**：在 `OUT_DIR` 起 `python3 -m http.server`，浏览器打开 `index.html`（不能 `file://`，WebGL 读视频会被跨域拦截；离线环境建议移除 `index.html` 顶部 `fonts.googleapis.com` 外链）。
7. **导出 1080p MP4（双通道）**：
   - **Playwright 逐帧渲染（默认）**：`node scripts/render.mjs OUT_DIR OUT.mp4 [--secs N] [--size 1920x1080]`（首次在 `scripts/` 里 `npm i` 安装 playwright）。先 `--secs 6` 试渲染抽帧检查，再导全长。
   - **受限沙箱 Python 离线回退渲染**：当 macOS Seatbelt / 容器沙箱拦截无头 Chromium Mach 端口（`bootstrap_check_in Permission denied (1100)` / `SEGV`）或禁绑 `127.0.0.1` 回环端口时，运行 `python3 scripts/render_offline.py OUT_DIR OUT.mp4 [--secs N] [--fps 30] [--size 1920x1080]`，零浏览器、零网络逐帧合成完整欧几里得表盘、16 格音序器、灯光倒影与立体声音轨。
8. **交付**：说明已验证项（跨接缝抽帧、接缝帧差、`volumedetect` 均值/峰值响度）与未验证项（是否人工完整外放试听）。

## 工作流变体：Video-First & 原生音视频联动

如果图生视频模型自身具备生成高质量原声音轨能力（例如 Google Veo 3.1 R2V 系列）：先生成连贯绿幕舞蹈 -> `ffmpeg` 提取原生音轨做频谱打击点检测生成 `cues.json` -> 按角色专属视觉符号定制舞台粒子与光效 -> 渲染输出 1080p 成片。

## 常见坑（遇到时读 references/pitfalls.md）

- 视频首帧走 multipart 时曾生成了完全不同的角色；`muse_client.video()` 已固定用 JSON `reference_image`。
- 区分两类“模型只返回文本”：偶发波动可自动重试；若提示**第一帧半身裁切与全身要求冲突**，需先用 `trim_pushin.py` 裁掉上一段末尾推镜再续接。
- “muse.ai 页面加载超时”连续出现时重试无用，需要重启服务器上的 muse2api。
- 详细排障、调参与已知限制见 [references/pitfalls.md](references/pitfalls.md)。
