# 高级质感顶级抖音短视频文案脚本 Skill

一个用于蒸馏高质感抖音短视频内容方法的 Codex skill。

当前版本以「叫我舒老师」账号为研究对象，沉淀出可迁移的：

- 账号定位拆解
- 选题生成
- 文案仿写与转化
- 口播脚本创作
- 视频拍摄脚本拆解
- 室内设计账号「大璞家居」迁移案例

## 目录

```text
.
├── SKILL.md
├── agents/
├── data/
├── outputs/
├── references/
├── reports/
└── scripts/
```

## 公开版说明

本仓库只包含 skill、分析框架、蒸馏结果和工具脚本。

未包含：

- 原始抖音视频
- 原始音频
- 完整 ASR 字幕
- 抖音详情 JSON
- 浏览器网络日志
- 带完整转写的工作样本表

这些材料可能包含版权内容、平台签名链接或私有采集信息，不适合放在公开仓库。

## 常用命令

初始化样本表：

```bash
python3 scripts/analyze_samples.py --init-csv data/samples.csv
```

从链接生成样本行：

```bash
python3 scripts/links_to_samples.py data/links.txt --out data/samples.csv
```

分析样本：

```bash
python3 scripts/analyze_samples.py data/samples.csv --out reports/sample-analysis.md
```

从本地详情 JSON 下载音频：

```bash
python3 scripts/download_audio_from_details.py 'reports/aweme-detail-*.json' --out-dir media
```

转写音频：

```bash
python3 scripts/transcribe_audio.py media/example.wav --out transcripts/example.small.txt --model small
```

## 主要产物

- [references/distilled-patterns.md](references/distilled-patterns.md)：舒老师内容方法蒸馏
- [outputs/shu-style-shooting-script-distillation.md](outputs/shu-style-shooting-script-distillation.md)：舒老师式视频拍摄脚本蒸馏
- [outputs/dapu-shooting-scripts-01.md](outputs/dapu-shooting-scripts-01.md)：大璞家居迁移脚本示范
- [reports/sample-analysis.md](reports/sample-analysis.md)：样本分析报告摘要

## 使用边界

这个 skill 只提取可迁移的方法，不复制原作者完整文案，不冒充原作者，不公开原始媒体素材。
