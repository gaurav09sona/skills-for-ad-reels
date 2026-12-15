---
name: chao-knowledge-video
description: 把现成的中文 Markdown 知识稿件做成小超风格 Remotion 技术讲解视频，覆盖工程初始化、配音时间轴（自配 Key 火山 TTS 或导入录音）、本地合成提示音、逐章分镜动画、有声预览和 MP4 导出。适用于 Claude Code、Codex 和 Antigravity。不负责写口播稿、生成视频封面或制作截图占位符。
---

# 小超知识类视频 Skill

把用户提供的 Markdown 知识稿件做成 1920×1080、30 fps 的小超风格技术讲解视频。画面以暖米色 `#f7f2e8` 为底，蓝色 `#2150b4` 标出当前对象，铁锈橙 `#b8532a` 点出变化、风险或对比项，绿色 `#2f7d4f` 仅用于验证通过；顶部固定主题名与章节导航，底部固定单行字幕与分段进度条。详见[视觉规范](docs/style.md)。

本 Skill 仅针对知识原理、架构机制与工程概念类题材，以用户现成的 Markdown 稿件为起点：

- 不包含写稿脚本流程、视频封面生成（不要求首帧封面）和截图占位符流程。
- 稿件中若自带本地配图或架构图，复制到工程 `public/images/` 后用 `FigureFocus` / `FigureRings` 聚焦展示；无配图则全部用 Remotion SVG、卡片与机制动画表达。
- 不内置任何私有音色、读音词典或免费替代 TTS；配音由用户自配火山 TTS Key 或导入逐句录音完成。

所有命令中的脚本路径均相对于本 `SKILL.md` 所在目录解析；新建的视频工程与所有产物写入用户指定的独立项目目录，不写回源稿仓库或 Skill 目录。

## 制作流程

1. **读稿并初始化工程。**
   从本 Skill 目录运行：

   ```bash
   python3 scripts/init.py <稿件绝对路径> <新项目目录>
   ```

   随后在新项目目录运行 `npm ci`。源稿副本保存在 `<新项目目录>/source.md`，保留原稿不被修改。核对生成的 `src/film.json` 章节与意群划分，尤其是代码块、表格、公式读法和专有名词；初始化填入的 90 帧时长只作排版占位。

2. **生成或导入配音，锁定真实时间轴。**
   按[配音与音效说明](docs/audio.md)在新项目目录执行 `audio.py`：
   - 使用火山 TTS 时，用户自行在环境中配置 `VOLC_TTS_API_KEY`，传入自己的 `--volc-speaker`、`--volc-resource` 和 `--volc-model`。
   - 导入逐句录音时，按全片 beat 序号整理 `001.wav`、`002.mp3` 等文件并传入 `--recordings`。

   `audio.py` 会将每段语音转为 48 kHz 单声道 WAV，按实际解码时长向上取整到 30 fps，拼出帧精确的主音轨 `public/audio/voiceover.wav`，并同步回写 `src/film.json`。需要修正专名或符号读音时，只改对应 beat 的 `ttsText`（字幕 `text` 保留原稿字词），用 `--only <id...>` 局部重配。

3. **逐章设计分镜并编写机制动画。**
   每次只推进当前一章。写代码前先列出每一拍的触发词、画面对象、变化动作和落定状态，参照[视觉规范](docs/style.md)和[机制镜头参考](references/mechanism-patterns.md)编写本章 TSX：
   - 优先让同一个对象在同一空间里完成触发、传递、绕过、拦截或状态变更，不要把字幕整句塞进静态文字卡片。
   - 复用模板内 `ChapterShell`、`SceneChain`、`MotionSceneChain`、`Card`/`SegmentBar`/`RankTable`/`NoteCard`、`FigureFocus`/`FocusRing`、`Icons` 和 `Figures`。
   - 若稿件本身包含问答或常见误区引入，可选用脱敏版 `DialogueStage`（见[对话开场台说明](references/dialogue-opening.md)）；普通科普稿件不要强加对话剧情。
   - 需要轻微 UI 提示音时，按动作在项目 `sound-plan.json` 填写事件，再运行 `python3 mix_effects.py` 合成无削波的 `public/audio/voiceover-with-effects.wav`（自动更新 `src/sound-mix.json`）。

4. **做完当前章即交付有声预览。**
   当前章完成后，先在项目目录执行 `npm run typecheck`，再从本 Skill 目录启动或复用 Remotion Studio：

   ```bash
   python3 scripts/preview.py --project <新项目目录> --chapter <章号>
   ```

   脚本返回可访问的章节地址（`http://127.0.0.1:<port>/Chapter<N>`）。在 Claude Code、Codex 或 Antigravity 中，按当前环境能力打开预览页或将链接交给用户审片，核对画面起音、运动中段、落定状态、字幕间距和声音同步；启动失败时读取 `build/preview/` 下的日志排查。用户确认当前章后再推进下一章，不一次盲做全片。

5. **导出成片与验收。**
   全部章节确认、且用户明确要求出片时，在项目目录运行 `npm run render` 导出 `output/video.mp4`。使用 `ffprobe` 核对音视频轨、1920×1080 分辨率、30 fps 帧率和总时长，抽查首帧、章节衔接与片尾画面无异常后，将成片路径交付给用户。未获用户指令不自动执行 `git commit` 或 `git push`。
