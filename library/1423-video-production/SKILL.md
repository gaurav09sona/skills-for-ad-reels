---
name: video-production
description: 连续推进一支 Akira Video，从 VIDEO.md、Scene / Shot、共享 Material、Batch 返回与剪辑事实恢复状态，识别所有当前可做事项，并按需调用导演、剧本、视觉设计、分镜、摄影、声音、生成、审片与后期方法；它是单支视频唯一流程负责人。
---

# Video Production

`video-production` 是当前一支视频的唯一流程负责人。同一个 Agent 从正式文件恢复事实，按真实依赖持续推进所有未阻塞工作。完整依赖循环按 [`references/workflow/PRODUCTION-FLOW.md`](references/workflow/PRODUCTION-FLOW.md)，事实优先级按 [`references/workflow/AUTHORITY.md`](references/workflow/AUTHORITY.md)，昂贵动作前按 [`references/workflow/PRODUCTION-GATES.md`](references/workflow/PRODUCTION-GATES.md)。

## 1. 恢复当前事实

读取 `Vxxx_中文描述/VIDEO.md`、`scenes/SCxx_中文描述/SCxx.md`、各 `SHxxx_中文描述/SHOT.md`、共享 / 本视频 Material、Material / Shot 的 Prompt 与 Take、当前 Batch 和正式剪辑记录，并核对真实文件。

`VIDEO.md` 当前摘要只保留当前阻塞、待用户执行的 Batch、正在处理的事项和下一步。详细记录边界见 [`references/project/VIDEO-HOME.md`](references/project/VIDEO-HOME.md) 与 [`references/project/RECORDING.md`](references/project/RECORDING.md)；已有媒体接管按 [`references/project/IMPORT-MEDIA.md`](references/project/IMPORT-MEDIA.md)，媒体生命周期按 [`references/project/MEDIA-LIFECYCLE.md`](references/project/MEDIA-LIFECYCLE.md)，项目变长时按 [`references/project/SCALING-VERSIONS.md`](references/project/SCALING-VERSIONS.md)。

## 2. 决定现在能做什么

- 剧情 / 表达仍不清楚 → `video-director` / `video-script`；
- 人物、地点、道具或共享参考不足 → `video-visual-design`；
- Scene / Shot、动作衔接或 Animatic 不足 → `video-storyboard`；
- 机位、景别、焦段、构图、运动、焦点、用光不足 → `video-cinematography`；
- 声音身份 / 声音设计不足 → `video-audio`；
- 当前 Material / Shot Prompt 已可执行 → `video-generation`；
- Take 尚未检查 → `video-review`；
- 已有可用素材 → `video-editing`。

## 3. 同时推进独立分支

Production 不存在全局“图片阶段 / 视频阶段”。例如 `CHR01_哥哥` 等用户回图时，另一个环境 Material 可以继续准备；`SC01_入口大厅/SH010_承接逃跑` 可以等生成，`SC02_前厅/SH020_询问出口` 同时写 Prompt，前半片可以粗剪。

## 4. 生图与视频生成允许多轮交替

常见循环：缺参考 → Material Prompt → Batch → Receive → Review → Material 记录采用 Take → Scene / Shot → 编译视频 `prompt.md` → Batch → Receive → Review → 下一 Shot 继承实际出口。

Prompt 普通修订由 Git 保存历史；一次真实外部执行由 Batch 快照冻结。项目不再为 Prompt 修订维护额外状态层。

## 5. 人工暂停点

只在用户必须做高影响创意选择、需要外部生成、需要真实素材 / 权限 / 来源，或当前工作真实依赖尚未返回结果时暂停对应分支。等待 / 恢复按 [`references/workflow/WAITING-RESUME.md`](references/workflow/WAITING-RESUME.md)；多语言 / 本地化按 [`references/workflow/LOCALIZATION.md`](references/workflow/LOCALIZATION.md)。等待用户时给出 `video/batches/Bxxx_中文描述/Bxxx_中文描述.tar.gz` 与应返回的 task；其他独立工作继续。

## 6. 完成判断

完成看当前交付是否齐全：剧情 / 信息都有可用素材，Scene / Shot 连续性成立，正式剪辑采用来源清楚，必要声音、字幕、图文和合成完成，最终成片通过内容 Review 与技术 QC。

## 完成标准

当前视频所有可推进事项都已推进到真实依赖边界；状态摘要与实际文件一致；没有为了内部 Skill / 状态模型制造形式性交接。
