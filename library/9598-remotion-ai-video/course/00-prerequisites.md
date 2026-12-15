# 00 环境与依赖

## 推荐环境

- Windows 10/11 64 位
- Node.js 22 LTS。Remotion 4 可在较低版本运行，但 HyperFrames CLI 要求 Node 22 或更新版本。
- Python 3.10 或更新版本
- FFmpeg，确保 `ffmpeg` 和 `ffprobe` 在 PATH 中
- Chrome 或 Chromium，用于抖音页面检查、Remotion 截图和 HyperFrames 检查
- 8 GB 以上可用内存；1080p 长视频建议 16 GB
- 5 GB 以上磁盘空间；渲染时会产生临时帧

## 安装

```powershell
node --version
python --version
ffmpeg -version
npm.cmd install
python -m pip install edge-tts playwright pillow requests
python -m playwright install chromium
```

Minimax 生图不是必需依赖。需要生成自定义人物时，准备本机 `MINIMAX_API_KEY`，或使用 Codex 已配置的安全认证。不要把密钥粘贴到课程文件。

## 技能与插件

- `reference-driven-handdrawn-video`：本课程的端到端工作流
- `hyperframes`：视频任务入口与工作流路由
- `hyperframes-core`：时间、媒体、确定性和可寻址动画约束
- `hyperframes-animation`：逐步出现、路径绘制、弹簧入场和转场规则
- `hyperframes-cli`：lint、check、snapshot、preview、render 验证循环
- `hyperframes-creative`：色板、排版、节奏和画面密度
- `media-use`：音频、BGM、TTS、转写和媒体资产管理
- Remotion：本项目的实际 MP4 渲染框架

## Windows 常见问题

PowerShell 自带的 `Set-Content -Encoding utf8` 可能写入 BOM。JSON 读失败时，使用 UTF-8 无 BOM 保存。Remotion 内存不足时设置：

```powershell
$env:NODE_OPTIONS='--max-old-space-size=8192'
```