# Technical Explainer Video Skill

一个用于 Codex 的 Agent Skill：把模型架构、算法、数学论文或技术文章制作成完整的原创动画讲解视频。

它关注的不只是“生成一些 Manim 动画”，而是一条可复现的制作流程：

- 从论文和材料中建立可追溯的事实清单；
- 把知识依赖重组成适合视频理解的教学路径；
- 以老师式口吻编写讲稿，并明确类比的适用边界；
- 用动画展示因果、变换、推导和数据流，而不是制作旁白幻灯片；
- 在编码阶段检查重叠、拥挤、越界、连线穿越和图层关系；
- 以真实旁白时长驱动动画和字幕；
- 对事件密集场景按命名语义片段生成逐句 cue，让动画、字幕和音轨共用同一时间源；
- 可按需部署项目内隔离的本地神经 TTS，并先试听再批量生成；
- 对最终成片执行解码、音轨、黑场、静帧、静音、关键帧与文件新鲜度检查。

## 安装

将整个仓库克隆或复制到 Codex 的 skills 目录中。目录名应保持为 `technical-explainer-video`。

```text
~/.codex/skills/technical-explainer-video/
├── SKILL.md
├── agents/
├── references/
└── scripts/
```

不同 Codex 环境的 skills 根目录可能不同；以该环境的技能安装说明为准。

## 使用

安装后可以直接提出类似请求：

```text
请使用 $technical-explainer-video，把这篇论文制作成一部中文动画讲解视频。
```

也可以用于：

- 只生成故事板或视觉脚本；
- 修改既有讲解视频中的布局、节奏或技术错误；
- 对成片执行视觉与技术 QA；
- 生成讲稿、分镜、字幕和可复现工程包。

## 依赖

核心 Skill 文档本身没有 Python 第三方依赖。附带脚本按用途需要：

- Python 3.10 或更高版本；
- FFmpeg 与 FFprobe：音频组装、视频验证和抽帧；
- Pillow：生成联系表；
- NumPy：使用 Manim 布局断言辅助函数；
- Manim Community：仅在实际制作 Manim 动画时需要。
- `uv`：仅在使用自动化 Kokoro MLX 本地部署时需要。

示例安装：

```bash
python -m pip install -r requirements.txt
```

FFmpeg 通常通过系统包管理器单独安装。

## 验证

仓库自带一个不依赖第三方 Python 包的结构检查：

```bash
python scripts/check_skill_package.py
python -m compileall -q scripts
```

`.github/workflows/validate.yml` 会在 push 和 pull request 时自动执行这两项检查。

## 目录说明

- `SKILL.md`：Codex 使用的主入口与制作原则。
- `references/`：来源核查、教学叙事、布局、制作 QA 与发布流程。
- `scripts/manim_layout.py`：Manim 场景的边界、间距、密度、连线和图层断言。
- `scripts/assemble_audio.py`：按显式时间线组装逐章旁白。
- `scripts/setup_local_tts.py`：规划或部署 Apple Silicon 上的 Kokoro MLX 本地语音环境。
- `scripts/synthesize_local_tts.py`：使用项目内 TTS 环境批量生成逐章 WAV。
- `scripts/build_synced_narration.py`：逐语义片段生成 TTS，裁剪首尾静音，并输出动画 cue、字幕、场景音轨和同步报告。
- `scripts/make_sync_review.py`：为关键 cue 生成“开口前／开口时／开口后”三帧同步检查表。
- `scripts/validate_video.py`：检查视频流、音频流、解码、黑场、静帧和静音。
- `scripts/make_contact_sheet.py`：按时间间隔抽取全分辨率帧并生成联系表。
- `scripts/verify_release.py`：核对成片是否晚于权威源文件并记录 SHA-256。

## 设计原则

1. 技术正确性优先于表面风格相似。
2. 动画必须承担解释工作。
3. 不用无条件结论掩盖论文或实现的适用边界。
4. 无重叠不等于美观；还必须检查视觉间距与同时出现的信息密度。
5. 最终验收必须针对实际交付的带字幕、带音轨文件。

## 可选的本地神经 TTS

在 Apple Silicon Mac 上，可以选择项目内隔离的 Kokoro MLX 后端。先查看部署计划：

```bash
python scripts/setup_local_tts.py \
  --backend kokoro-mlx \
  --runtime-dir .local-tts/kokoro-mlx
```

确认模型下载、许可证和资源需求后，再执行安装：

```bash
python scripts/setup_local_tts.py \
  --backend kokoro-mlx \
  --runtime-dir .local-tts/kokoro-mlx \
  --execute
```

先用代表性中文讲稿生成短试听，再决定是否批量生成：

```bash
python scripts/synthesize_local_tts.py script/preview.txt \
  --output-dir audio/preview \
  --runtime-dir .local-tts/kokoro-mlx \
  --voice zf_xiaoxiao \
  --allow-download
```

首次模型权重和所选音色文件下载完成后，去掉 `--allow-download` 即可强制离线运行。更换未缓存的音色时可能需要再次授权下载。更完整的选择、许可、试听和回退规则见 [`references/local-tts.md`](references/local-tts.md)。

更完整的执行规范请阅读 [`SKILL.md`](SKILL.md)。

## 发布到 GitHub

在该文件夹中初始化仓库，提交后推送到你创建的 GitHub 仓库即可：

```bash
git init
git add .
git commit -m "Initial release of technical-explainer-video skill"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```

## 许可

本项目使用 MIT License，详见 [`LICENSE`](LICENSE)。
