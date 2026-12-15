# 08 常见故障与解决

| 症状 | 原因 | 处理 |
|---|---|---|
| TTS 播放成旧教程 | active audio 目录仍指向旧目录 | 使用 `public/audio-novel`，重新生成并检查文件名 |
| JSON Unexpected BOM | PowerShell 写入了 UTF-8 BOM | 用 UTF-8 无 BOM 保存 JSON |
| 视频是粉色渐变 | 抓到的是 `uuu_265.mp4` 占位资源 | 检查真实 video duration，改用 blob video seek 截图 |
| 人物几乎透明 | 抠图 alpha 过低 | 提高 alpha/对比度，回看白底和透明 PNG |
| 中文太小 | 按网页设计字号制作 | 16:9 字号至少 70px，字幕固定底栏 |
| 箭头偏离目标 | 用了估计中心而不是 target box | 记录目标左上、右下，路径终点直接对准目标 |
| 角色挡住图解 | 角色没有独立安全边缘 | 预留左右 margin，禁止进入核心文字盒 |
| 语音与画面不齐 | 手工猜时长或只改了一侧速度 | 从 ffprobe 时长计算 beat，并同时设置 playbackRate |
| Remotion 内存错误 | 并发过高或长视频帧缓存 | `NODE_OPTIONS=8192`，`--concurrency=1` |
| 中文乱码 | 文件编码或终端编码不一致 | 源码统一 UTF-8，终端设置 `PYTHONIOENCODING=utf-8` |