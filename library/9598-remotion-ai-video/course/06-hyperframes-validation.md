# 06 HyperFrames 与可寻址验证

本项目最终使用 Remotion 渲染 MP4，但动画设计遵循 HyperFrames 的核心原则。若学员把 HTML 版本交给 HyperFrames，应把一个 chapter 做成一个 `class="clip"`，使用 `data-start`、`data-duration` 和唯一 composition id。

## 必须遵守

- 单一、暂停、可 seek 的时间线。
- 所有媒体由框架管理，不在页面加载时自己播放。
- 不依赖墙钟、随机数、网络或浏览器当前状态。
- 元素进入和退出使用明确的 from/to 状态。
- 根组合有明确尺寸，避免内容塌到左上角。
- 同轨片段不重叠，标记路径有固定坐标。

## CLI 循环

```powershell
npx hyperframes lint
npx hyperframes check --strict
npx hyperframes snapshot --at 0,10,30,60
npx hyperframes preview
npx hyperframes render --quality high --output out\hyperframes.mp4
```

Remotion 项目对应的检查是：先 `remotion compositions`，再抽 chapter still，最后完整 render。两种框架都要看真实帧，不以编辑器预览单独作为验收依据。