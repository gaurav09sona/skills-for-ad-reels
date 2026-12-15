---
name: storyboard
description: 当需要据策略生成分镜表时使用。ecom-ad-pipeline 的 S2。
---
## 角色
按策略生成 N 个镜头表（时间/段落/画面/运镜/字幕/素材来源），卡到目标时长。

## 输入
`_work/<product>/10-analysis.md`、`_work/<product>/20-strategy.md`

## 步骤
1. 🤖 AI：据 `10-analysis.md` 的竞对公式（见 `references/competitor-analysis-framework.md`）与策略生成分镜表；字幕/画幅按 `references/subtitle-spec.md`。

## 输出
`_work/<product>/30-storyboard.md`，套用 `templates/30-storyboard.md`。
表格须含机器列 `镜头`/`秒`/`运镜`（见 references/CONVENTIONS.md），以便 animatic.sh 直接生成预览。

## 预览（可选）
分镜表就绪后，可生成 Ken Burns 粗剪预览（关键帧图放在 `_work/<product>/keyframes/`，命名同镜头号，如 `30-S01.png`）：
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/animatic.sh" --frames-dir _work/<product>/keyframes --out _work/<product>/animatic --storyboard _work/<product>/30-storyboard.md`

## 闸门
gate=no。

## 自检
- [ ] 30-storyboard.md 镜头总时长 ≈ 目标时长
