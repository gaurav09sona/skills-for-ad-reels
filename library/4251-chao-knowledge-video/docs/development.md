# 本地环境与 30 秒示例验证

本页用于验证本机运行环境，或二次修改模板组件。日常做视频只需把稿件路径发给已安装本 Skill 的助手即可。

## 运行环境

- Node.js 22+ 与 npm
- Python 3.9+
- FFmpeg 与 ffprobe（需在 `PATH` 中可用）
- 一组逐句录音文件，或已配置 `VOLC_TTS_API_KEY` 的火山语音账号

## 跑通 30 秒「前缀缓存」迷你示例

以下命令假设当前位于 `skills/chao-knowledge-video/` 目录：

```bash
# 1. 初始化示例工程
python3 scripts/init.py examples/prefix-cache.md /tmp/chao-cache-demo
cd /tmp/chao-cache-demo
npm ci

# 2. 接入配音（二选一：火山 TTS 或导入逐句录音）
export VOLC_TTS_API_KEY="你的API_Key"
python3 audio.py \
  --volc-speaker "你的音色ID" \
  --volc-resource "你的资源ID" \
  --volc-model "你的模型名称"
# 或者：python3 audio.py --recordings ./recordings

# 3. 可选：编辑 sound-plan.json 后合成提示音
python3 mix_effects.py

# 4. 启动第一章有声预览（回到 Skill 目录或传绝对路径）
python3 /你的路径/skills/chao-knowledge-video/scripts/preview.py \
  --project /tmp/chao-cache-demo \
  --chapter 1
```

`preview.py` 会在后台启动并复用本工程的 Remotion Studio，就绪后输出类似 `http://127.0.0.1:3000/Chapter1` 的地址，启动日志保存在工程 `build/preview/`。

## 导出 MP4

在示例工程目录运行：

```bash
npm run typecheck
npm run render
```

成片输出到工程 `output/video.mp4`。首次渲染时 Remotion 会准备渲染浏览器；若本机已有 Chrome，可通过环境变量 `REMOTION_BROWSER_EXECUTABLE` 指定浏览器路径以跳过下载。
