[English](README.md) · **简体中文**

# Animated Sketch Diagram（手绘涂鸦风动画信息图）

> 开口要一张图，得到一段手绘动画——一个 HTML 文件，一张无缝循环 GIF。

<p align="center">
  <img src="examples/agent-loop.gif" alt="The Agent Loop" width="720">
</p>

一个 [Claude Code skill](https://code.claude.com/docs/en/skills)：像资深工程师在
牛皮纸上随手勾画那样画技术图——墨线、米色纸面、简笔涂鸦——再让流动本身把系统讲明白。

## 凭什么选它

- **动画是叙事，不是装饰。** 圆点沿真实拓扑流动——分叉、汇聚、回环——动线复述的
  就是架构本身。
- **一个文件，零运行时。** 纯 SVG + CSS（`@keyframes` + `offset-path`），双击即播，
  离线可开，无需起服务。
- **无缝循环 GIF。** 所有动画时长整除同一个全局循环，逐帧确定性定格，末帧严丝合缝
  接回首帧。
- **设计系统，不开盲盒。** 调色板、线宽、间距、节奏全是固定 token，每张图同墨同纸，
  张张一致。
- **交付前自检。** 渲染 GIF、把帧读回来、修掉问题、重渲——然后才给你。
- **中文开箱即用。** 捆绑 OFL 霞鹜文楷手写字体，按用到的字自动子集化——
  [中文示例](examples/loops-in-claude-code.zh-CN.gif)。

## 安装

在 Claude Code 里走插件市场：

```
/plugin marketplace add OLDyade/animated-sketch-diagram
/plugin install animated-sketch-diagram@animated-sketch-diagram
```

走 [skills.sh](https://skills.sh)（Codex / Cursor 也能用）：

```bash
npx skills add OLDyade/animated-sketch-diagram
```

或直接克隆进 skills 目录：

```bash
git clone https://github.com/OLDyade/animated-sketch-diagram.git ~/.claude/skills/animated-sketch-diagram
cd ~/.claude/skills/animated-sketch-diagram/scripts && npm ci   # 仅一次，启用 GIF 导出
```

然后在任意项目里开口即可：

> 帮我画一张 RAG pipeline 工作原理的手绘动画图。

## 示例

全部是真实、未修图的导出成品，旁边就是对应的单文件 `.html` 源码。

| 图 | 预览 |
|---|---|
| **The Agent Loop** —— 规划、执行、观察，直到目标达成 | ![agent-loop](examples/agent-loop.gif) |
| **Life of a Request** —— 一次点击在技术栈里的往返 | ![life-of-a-request](examples/life-of-a-request.gif) |
| **Loops in Claude Code** —— 四种循环，按放手程度递进 | ![loops-in-claude-code](examples/loops-in-claude-code.gif) |
| **Monolith vs Microservices** —— 同一个应用，两种形态 | ![monolith-vs-microservices](examples/monolith-vs-microservices.gif) |
| **RAG Pipeline** —— 离线建索引，在线做检索 | ![rag-pipeline](examples/rag-pipeline.gif) |

## 环境要求

画图只需 Claude Code。导出 GIF：Node.js、Chrome/Chromium（或设 `CHROME_PATH`）、
`ffmpeg`。中文标签：`pip3 install fonttools brotli`。

## 许可

[MIT](LICENSE)。捆绑字体（霞鹜文楷、Kalam、Patrick Hand、Caveat、Excalifont）为
OFL；[rough.js](https://roughjs.com/) 为 MIT。
