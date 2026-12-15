# 贡献指南

> English: [CONTRIBUTING.md](./CONTRIBUTING.md)

谢谢考虑贡献。项目刻意保持小 —— 核心就是 ~70 行的 `record.mjs` 加两个模板。

## 可以做什么

- **新 example**。在 `examples/` 下加一个独立项目，展示可复用的新模式
  （比如地图动画、小票 mockup、股票行情条）。example 目录里加个简短
  `README.md`。
- **bug 修复 / 文档改进**。PR 欢迎，越小越好。
- **`overlay_slogan.py` 新预设**。如果你调出了某种常用场景的字体/颜色/布局
  组合，加一个 `make_*_png` 函数并通过 `--style` 接入。

## 底线

- **不要用真实品牌、客户或任何专有素材**。用占位名（`Alice` / `Bob` /
  `Acme Corp`）和公有领域或自作素材。
- **技术栈别扩**。Playwright + ffmpeg + Pillow。不加视频剪辑器、不加框架、
  不加构建步骤。项目的价值就在于小 + 本地跑。
- **每个 example 必须自包含**。`cd examples/my-example && npm install
  && node record.mjs` 应该能产出可播的 MP4，不需要别的配置。

## PR 自检清单

- [ ] `node record.mjs` 跑通，产出可播 MP4
- [ ] 除了你拥有版权的字体/图标，不要签入二进制文件
- [ ] example 目录有 `README.md`，写明用途、尺寸、时长
- [ ] `.gitignore` 覆盖 `node_modules/`、`out/`、`*.webm`

## 代码风格

跟现有代码一致。注释简短、英文、不争分号。改 `record.mjs` 时不要引入
`playwright` 之外的依赖。
