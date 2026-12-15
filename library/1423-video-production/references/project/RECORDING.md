# 视频项目记录规则

## 1. 正文和事实只维护一处

- 当前视频概要 / 当前状态：`VIDEO.md`；
- Scene 正文 / Shot 顺序：`SCxx_中文描述/SCxx.md`；
- Material 设计、Prompt、Take 与当前采用：对应 Material 目录；
- 视频 Shot 意图、当前 Prompt 与候选：对应 `SCxx_中文描述/SHxxx_中文描述/`；
- 正式剪辑建立后的最终采用：剪辑记录；
- 外部生成执行：`video/batches/Bxxx_中文描述/` 快照。

同一 Prompt、对白、Material 定义或最终采用关系不要在多个正式位置同步维护。

## 2. VIDEO.md 当前摘要

适合记录当前目标 / 限制、当前阻塞、待用户执行的 Batch、正在推进的主要事项、下一步和导航。

不适合记录所有 Prompt 历史、每个 Take、模型 UI 参数或完整生成日志。

## 3. Material

Material 目录直接保存对象记录、`*.prompt.md` 与 Take。Material 记录说明当前采用哪条 Take。Prompt 文本修订由 Git 保存；真正执行的 Prompt 副本由 Batch 保存。

## 4. Shot

视频 Shot 目录直接保存 `SHOT.md`、`prompt.md` 与 Take。`SHOT.md` 记录制作事实与候选 / 当前来源；Prompt 不复制进 `SHOT.md`。

正式剪辑时间线建立后，最终用了哪条 Shot Take、哪段时间只由剪辑记录维护。出现可见切镜时应建立新的 Shot。

## 5. Batch

Batch 只保存一次真实外部执行的 Prompt 副本、共享参考、返回位置与 tar.gz。它不是长期事实源，也不自动删除。

## 6. Blocker 必须真实

真实 Blocker 包括：缺用户必须决定的高影响分叉、缺必要正式素材 / 授权、某分支依赖尚未返回的外部结果、关键事实冲突。Agent 普通待办不是 Blocker。

## 7. 会话结束前

检查：重要决定是否进入唯一正式归属；`VIDEO.md` 当前摘要是否准确；待用户执行的 B 是否清楚；Receive 是否把结果写回原 Material / Shot；正式剪辑存在时采用关系是否只在剪辑记录。
