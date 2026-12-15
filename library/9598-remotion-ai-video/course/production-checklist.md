# 生产验收清单

## 内容

- [ ] 主题和原视频/文案一致
- [ ] 角色名字统一为小C或完全不命名
- [ ] 所有制作提示已从字幕和旁白中移除
- [ ] 工具名、英文大小写、数字和专有名词正确

## 动画

- [ ] 每个 beat 都有新增元素或明确角色动作
- [ ] 同一 chapter 的旧元素不会消失
- [ ] 画圈、划线、箭头准确贴合目标
- [ ] 人物没有挡住核心文字、标记和字幕
- [ ] 角色不会超出画面边界
- [ ] 过渡没有突然整屏闪白或黑帧

## 音频

- [ ] 使用本次文案新生成的 MP3
- [ ] 音频数量、时长与 beat JSON 一致
- [ ] BGM 使用 `public/bgm/default-tutorial-bgm.mp3`（已 loudnorm I=-30 LUFS）
- [ ] 音频数量、时长与 beat JSON 一致；`mean_volume ≤ -25 dB`，`max_volume ≤ -3 dB`
- [ ] 旁白清楚，BGM 不盖人声
- [ ] AAC 音轨存在且没有削波

## 工程

- [ ] `remotion compositions` 成功
- [ ] 代表帧已经人工查看
- [ ] 1080p 完整渲染成功
- [ ] ffprobe 尺寸、帧率、时长和音轨正确
- [ ] 黑帧扫描通过
- [ ] 8-10 秒间隔接触表通过
- [ ] final 目录只保留验收后的成片

## Pipeline integrity (post-render sanity checks)

- [ ] Open the MP4 and listen end-to-end. Every narration must finish before the next beat starts; no mid-sentence cutoffs.
- [ ] If you hear cutoffs, the SPEED math is broken. Run `python -c "import json; print(sum(json.load(open('project-template/src/data/<name>Durations.json'))))"` and compare to the video duration via `ffprobe`. They must be equal within 1 s.
- [ ] Confirm the middle of every frame is filled. Look at the contact sheet tile-by-tile. If any tile shows only a headline + the presenter character with empty middle, that beat is missing its chapter visual - check that the chapter component for that `chapter` number renders at `at={0}`, not `at={1}`.
- [ ] Confirm the character looks the same in every chapter. If the watercolor girl changes pose or outfit between chapters, an image asset was regenerated instead of being reused from `public/presenter-minimax/`.
- [ ] Confirm BGM mean volume ≤ -25 dB and max volume ≤ -3 dB. If mean is closer to -15 dB the BGM is too loud; re-run `normalize_bgm.py` on the file instead of raising the multiplier in the composition.
