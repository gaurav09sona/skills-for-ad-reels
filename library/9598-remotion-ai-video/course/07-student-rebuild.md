# 07 学员实操：从文案到 MP4

## 第一次练习

1. 复制 `project-template` 为自己的项目目录。
2. 只修改 `src/data/novelBeats.ts` 中的 6-10 个 chapter 和 beat 文案。
3. 为每个 beat 选择 stage、角色动作和画面目标框。
4. 运行 TTS 脚本，确认 MP3 数量与 beat 数一致。
5. 先渲染 chapter still，再渲染 10 秒预览。
6. 通过文字清晰、人物不遮挡、箭头准确三项检查后再渲染全片。

## 第二次练习

给一个抖音视频链接，先完成 `course/reference-analysis/` 里的分析表，再制作一个不复制平台 UI 的横屏复刻版。保留原视频的内容逻辑、节奏和逐步绘制方式，但重新生成角色和图形素材。

## 改主题的最小写集

- `src/data/novelBeats.ts`
- `scripts/generate_novel_tts.py` 的 `LINES`
- `CodexNovel.tsx` 中对应 chapter 的 Visual 组件
- 如需换角色，再替换 `public/presenter-minimax/`

不需要修改 Remotion Root、BGM 混音和验收命令。