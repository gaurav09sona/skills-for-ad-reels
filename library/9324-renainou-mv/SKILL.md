---
name: renainou-mv
description: >-
  编辑、审片或导出 RenaiNou《恋愛脳》Remotion 手书 MV。用于本仓库的镜头、动字、字幕、封面、Studio Props、素材交接和渲染问题。
---

# RenaiNou 制作与交付

先看仓库 `AGENTS.md` 和工作区差异。按用户本次要求操作。给提示词、做画面修复、确认封面和导出全片各自有独立交付物。

| 当前任务 | 从哪里开始 |
| --- | --- |
| 镜头、笑点、字幕、踩拍 | `src/compositions/RenaiNouFull.tsx` → 对应 `acts/Act*Pop.tsx` → `src/components/pop/PopGraphics.tsx`。按帧号与原曲确认当前分支，再看 [审片与导出](references/render-and-review.md) 的动态抽检方法。 |
| 封面、出图提示词、抠底素材 | `src/compositions/RenaiNouCover.tsx` 和 [素材与封面](references/asset-model-policy.md)。正式 Still ID 是 `RenaiNouCover`。 |
| Studio Props、无声、预览与导出 | [审片与导出](references/render-and-review.md)。`src/Root.tsx` 负责本地媒体探测与合并 Props。 |
| 双机交接、缺素材、架构 | 仓库 README 和 [工程检查](references/architecture-checklist.md)。按实际症状到 [历史故障记录](references/pitfalls-log.md) 查找对应条目。 |

- 正片以 1920×1080、60 fps、11,280 帧为排版和时间轴基准。用 `--scale` 调输出尺寸。歌词弹出使用实测词轴，条目跨镜保持锚点，纯音乐段保留歌词留白。
- 审查新梗先对照当前镜头素材和真实词轴。确认动作所需的道具已经入镜，并给视觉信息留出阅读时间。对有进出场或缩放的元素，检查进入、可读峰值、退场与相邻镜头，兼查字幕避让和画幅裁切。
- 本地媒体缺失时会走占位预览。交付正片前确认实际原曲、原画、词轴与中文字幕已加载。原画、音轨、完整歌词与成片继续走 Git 忽略目录。
- 改源码后运行 `npm run typecheck` 和 `npm test`，再用证据验证本次变更。进度、时间戳与验收结论以实际输出为准。
