# 05 旁白、BGM 与同步

## 生成旁白

每个 beat 单独调用 Edge TTS，默认：

- Voice：`zh-CN-XiaoyiNeural`
- Rate：`+8%`
- Pitch：`+8Hz`
- 输出：MP3，`public/audio-novel/beat-XX.mp3`

单独文件的好处是每句时长、字幕和画面 stage 都能追踪。脚本生成后必须使用 `ffprobe` 读取时长并写入 JSON，不能直接复制旧项目的 timing。

## 速度

参考视频节奏快时，选择一个全局倍率，例如 `1.48`。语音使用 Remotion `playbackRate`，场景时长使用 `audioDuration / speed`，两者必须保持一致。不要只压缩画面而让声音继续原速。

## BGM

固定使用项目里的 `default-tutorial-bgm.mp3`。旁白是前景，BGM 只做底。默认 `volume=0.08`，开头和结尾用 20-45 帧淡入淡出。完成后运行：

```powershell
ffprobe -v error -show_streams out\student-output.mp4
ffmpeg -i out\student-output.mp4 -af volumedetect -vn -f null NUL
```

峰值不能削波，BGM 不能盖住中文辅音。若听感不确定，先把 BGM 降到 0.05，而不是提高总音量。
## BGM 响度：物理文件决定，不靠渲染系数

`volume` 系数（如 0.08）在不同 Remotion 版本 / 渲染条件下不一定可靠。**可靠的做法是先把 BGM 文件本身处理到目标响度，渲染时用 `[0,1]` 的 fade 曲线**。

仓库里已经放好标准 BGM：

```
public/bgm/default-tutorial-bgm.mp3
```

已用 ffmpeg `loudnorm=I=-30:TP=-1:LRA=11` 处理到：

- `mean_volume ≈ -32 dB`
- `max_volume ≈ -17 dB`

`SkillGuide.tsx` / `CodexNovel.tsx` 中的 BGM Audio 只保留 fade in/out 曲线，不再乘 `0.08`。换 BGM 时新文件必须先同等处理再放进来。

## 验收标准

`ffprobe + volumedetect` 测出来的：

- `mean_volume ≤ -25 dB`（BGM 安静，不抢戏）
- `max_volume ≤ -3 dB`（不削波，保留 headroom）
- 语音峰值通常在 `-3 ~ -1 dB`，BGM 峰值在 `-15 dB` 左右，两者差 12 dB 以上即为合理。



## SPEED math gotcha (do not hardcode 1.0 in the generated TS)

`scripts/make_video.py` does the timing math in two places. They must agree.

1. `generate_tts()` writes `durationSec = probe_duration + 0.25` into `{name}Durations.json`. It does NOT pre-divide by `speed` - the raw + 0.25 s tail goes into the JSON.
2. `write_data_files()` emits the `{name}Beats.ts` with:
   ```ts
   const SPEED = script["speed"];                  // pulled from JSON, not hardcoded
   ...
   durationSec: Math.max(1.9, (durations[i] ?? 4) / SPEED),
   ```
   The beat allocation = `(raw + 0.25) / SPEED`. The `<Audio playbackRate={SPEED} />` plays the audio in `raw / SPEED` real seconds. Net padding: `0.25 / SPEED ~ 0.19 s` after audio ends.

If the generated TS hardcodes `const SPEED = 1.0` (a regression that once shipped in this repo) while the audio plays at `1.32x`, the beat allocation becomes `(raw + 0.25) / 1.32` but the audio still plays for `raw` real seconds. **Every beat gets cut off by ~30%.** Symptom in playback: narration feels rushed, last syllables are missing, the next beat starts before the sentence ends.

Verify after any pipeline edit:
```powershell
ffprobe -v error -show_entries format=duration -of default=nw=1:nokey=1 ^
       project-template\public\audio-<name>\beat-01.mp3
# should be 4.22 s for a typical 28-char Chinese sentence with +8%/+8Hz
# beat allocation then = (4.22 + 0.25) / 1.32 = 3.39 s
# audio played at 1.32x takes 3.20 s, beat has 0.19 s of breathing room
```
