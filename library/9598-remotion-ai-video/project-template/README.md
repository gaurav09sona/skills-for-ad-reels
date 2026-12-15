# 学员项目模板

这是一个 Remotion 4 横屏手绘视频模板。它包含两个作品演示：

- `CodexNovelHorizontal` — 完整 39 段《用 Codex 写小说的六个 Skill》（约 130 秒）。
- `CodexSkillGuideHorizontal` — 精简 8 段《你的新主题》骨架（约 30 秒），展示"如何复用 CodexNovel 的原子写第二条作品"。

学员第一次跑模板可以两个都渲染出来对照；改文案时按 `scripts/generate_novel_tts.py` 同款模式生成 `audio-skill-guide/` 即可。

## 安装与运行

```powershell
cd project-template
npm.cmd install
$env:NODE_OPTIONS='--max-old-space-size=8192'

# 列出可用 composition
npm.cmd run compositions

# 渲染第一条（完整 39 段）
npm.cmd run build:novel

# 渲染第二条（骨架版，需要先生成 audio-skill-guide 音频）
python scripts\generate_skill_guide_tts.py
npm.cmd run build:skill-guide
```

## 两条作品的资源布局

```
project-template/
├── public/
│   ├── bgm/default-tutorial-bgm.mp3              # 固定 BGM
│   ├── audio-novel/beat-01..39.mp3               # 第一条示范语音
│   ├── audio-skill-guide/beat-01..N.mp3          # 第二条语音（学员生成）
│   └── presenter-minimax/*-strong2.png           # 第一条角色动作
├── src/
│   ├── index.ts
│   ├── Root.tsx                                  # 挂载两个 Composition
│   ├── compositions/
│   │   ├── CodexNovel.tsx                        # 完整作品 + 可复用原子
│   │   └── SkillGuide.tsx                        # 骨架，复用 CodexNovel 原子
│   └── data/
│       ├── novelBeats.ts / novelDurations.json
│       └── skillGuideBeats.ts / skillGuideDurations.json
└── scripts/
    ├── generate_novel_tts.py                     # 第一条 TTS
    └── generate_skill_guide_tts.py               # 第二条 TTS（学员参考改写）
```

## 换内容时只动这些

1. `src/data/novelBeats.ts`（或 `skillGuideBeats.ts`）改文案。
2. `scripts/generate_novel_tts.py`（或 `generate_skill_guide_tts.py`）改 `LINES`。
3. 跑脚本生成 `public/audio-*/beat-NN.mp3` 和 `src/data/*Durations.json`。
4. 只在需要新视觉结构时改 `src/compositions/CodexNovel.tsx`（导出原子已就绪）。
5. 按课程验收清单抽帧后再出完整 MP4。

## 关键约定（与课程包保持一致）

- 横屏 1920×1080，30fps，H.264 + AAC 48kHz。
- BGM 固定使用 `bgm/default-tutorial-bgm.mp3`，混音音量 `0.08`，带 24 帧淡入与 45 帧淡出。
- TTS 默认 `edge-tts` + `zh-CN-XiaoyiNeural`，可在脚本里改 `RATE` / `PITCH`。
- 角色名统一叫"小C"，并保留 1-2 个像素的位置抖动和呼吸动画。
- 不要把"制作提示、镜头说明、API 调用说明"放进画面字幕。

## 验证

渲染完成后用 `ffprobe` 抽帧 + `blackdetect` + `volumedetect` 做机器验收，详见 `course/06-hyperframes-validation.md`。