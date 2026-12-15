# video-parse-transcribe

一个适用于各类 AI Agent 的视频解析与文案提取 Skill。

无论你使用的是 Codex、Claude Code，还是其他支持 Skill / 工具调用的 Agent 产品，都可以通过这个 Skill 解析常见自媒体平台的视频链接，并提取视频口播文案。

## 它能做什么？

### 1. 解析视频链接

输入一个视频分享链接，Agent 可以帮你提取：

- 视频直链
- 封面图
- 标题
- 作者信息
- 图集 / LivePhoto 信息，视平台支持情况而定

### 2. 提取视频文案

输入一个视频链接，Agent 可以自动完成：

- 解析视频地址
- 下载视频
- 抽取音频
- 使用 Whisper tiny 本地转写
- 对明显错别字进行 AI 校正
- 输出可读的口播文案 / 逐字稿

## 支持平台

支持常见的 20+ 自媒体平台，包括：

- 抖音
- 小红书
- B站
- 快手
- 等常见视频 / 图文平台

实际可解析效果会受到平台页面结构、链接时效、访问限制等影响。

## 安装方式

在你的 Agent 产品里，直接告诉 AI：

```text
帮我安装：https://github.com/YT-smart/video-parse-transcribe.git
```

例如你可以对 Codex、Claude Code 或其他 Agent 说：

```text
帮我安装这个 skill：https://github.com/YT-smart/video-parse-transcribe.git
```

安装完成后，重启或刷新你的 Agent 环境，让它重新加载 Skill。

## 使用案例

### 解析视频

```text
帮我解析这个视频：
https://v.douyin.com/xxxxxx/
```

AI 会返回类似：

```text
标题：xxx
作者：xxx
视频链接：xxx
封面图：xxx
```

### 提取视频文案

```text
帮我提取这个视频的文案：
https://www.xiaohongshu.com/discovery/item/xxxxxx
```

AI 会自动解析视频、转写音频，并输出整理后的口播文案。

### 提取逐字稿

```text
帮我提取这个视频的逐字稿：
https://www.bilibili.com/video/BVxxxxxx
```

AI 会尽量保留原视频的表达顺序，并对明显识别错误进行修正。

## 依赖说明

本 Skill 使用：

- `parse-video-py` 作为视频解析底层能力
- `ffmpeg` 抽取音频
- `Whisper tiny` 进行本地快速转写
- AI Agent 对转写结果进行错别字校正

建议本机环境具备：

- Python 3.10+
- ffmpeg
- openai-whisper

常用依赖安装：

```bash
pip install -r requirements.txt
```

## 说明

Whisper tiny 的优势是速度快，但原始识别结果可能会出现错别字。因此本 Skill 的推荐流程是：

```text
视频解析 -> 音频转写 -> AI 校正错别字 -> 输出文案
```

常见校正示例：

- `等于` -> `抖音`
- `克服` -> `客服`
- `利益变` -> `裂变`
- `富盘` -> `复盘`

## 适合场景

- 批量拆解短视频文案
- 提取竞品视频脚本
- 保存优秀口播稿
- 将视频内容转成文字笔记
- 从自媒体视频中提取选题和表达结构
