# 配音、时间轴与本地提示音

本 Skill 不内置任何私有音色或免费替代 TTS，所有声音素材与 API 凭据均由使用者自行管理。每个 beat 代表一个自然意群；终稿写入项目 `src/film.json` 后，再生成或导入配音。

## 方式一：火山 TTS（自配 Key）

在运行环境中设置你自己的 `VOLC_TTS_API_KEY`，并指定账号有权使用的音色 ID、资源 ID 和模型名称（也可以通过环境变量 `VOLC_TTS_RESOURCE` 和 `VOLC_TTS_MODEL` 传入）：

```bash
export VOLC_TTS_API_KEY="你的火山语音API_Key"
python3 audio.py \
  --volc-speaker "你的音色ID" \
  --volc-resource "你的资源ID" \
  --volc-model "你的模型名称"
```

### 修正专名或符号读音

字幕显示读取 `beat.text`，语音合成优先读取 `beat.ttsText`。遇到英文缩写、代码符号或连字符（如 `rm -rf`、`AbortController`、`20G`），保持 `text` 为原文不变，只为该 beat 增加 `ttsText`（例如 `"R M 杠 R F"` 或 `"二十 G"`），再用 `--only` 局部重配受影响的 beat：

```bash
python3 audio.py \
  --volc-speaker "你的音色ID" \
  --volc-resource "你的资源ID" \
  --volc-model "你的模型名称" \
  --only 4 12
```

未列出的 beat 会复用已有音频文件，同时重新拼接主音轨并更新全片帧号。

## 方式二：导入自己的逐句录音

按全片 `src/film.json` 中的 beat `id` 顺序（从 1 开始）将录音文件命名为 `001.wav`、`002.mp3`、`003.m4a` 等，放入同一目录（每个序号保留一份文件），在项目目录执行：

```bash
python3 audio.py --recordings ./recordings
```

## 主音轨与时间轴同步

两种方式都会通过 FFmpeg 统一转为 48 kHz 单声道 16-bit WAV，按实际解码时长向上取整到 30 fps，并完成两件事：

1. 将所有 beat 按精确帧数拼接为单条主音轨 `public/audio/voiceover.wav`，并在 `src/film.json` 写入每个 beat 的 `frames`、`startFrame`、`endFrame` 以及 `masterAudioSha256`。
2. `src/Root.tsx` 会自动按章切片播放主音轨，并在 URL 上附带哈希参数，避免 Remotion Studio 缓存旧音轨。

若需要让句内动画精确对齐某个词头，请在 Remotion Studio 中试听该 beat，记录词头对应的相对帧数并写入本章事件常量；也可以自行接入本地 ASR / 强制对齐工具生成章节事件表。

## 本地算法合成提示音与混音

项目初始化时自带 `sfx_designs.py`、`mix_effects.py` 和空白 `sound-plan.json`。所有 9 种提示音均由本地数学波形实时合成，不含任何采样音乐或第三方版权素材。

查看内置提示音清单或导出试听 WAV：

```bash
python3 mix_effects.py --list
python3 mix_effects.py --export-samples ./build/sfx-preview
```

在项目根目录 `sound-plan.json` 中按 beat 相对帧配置事件：

```json
{
  "events": [
    {
      "beatId": 1,
      "offsetFrames": 6,
      "sound": "soft_pop",
      "peakDbfs": -33,
      "note": "首个节点入场"
    },
    {
      "beatId": 2,
      "offsetFrames": 0,
      "sound": "soft_whoosh",
      "peakDbfs": -34,
      "note": "切换到复用前缀"
    }
  ]
}
```

运行混音脚本：

```bash
python3 mix_effects.py
```

脚本会在保持原始配音采样与总时长不变的前提下，生成 `public/audio/voiceover-with-effects.wav` 并更新 `src/sound-mix.json`；若混音峰值接近削波会报错中断，提醒调低 `peakDbfs`。每当重新运行 `audio.py` 改变了配音时长后，都需要重新执行一次 `python3 mix_effects.py`。
