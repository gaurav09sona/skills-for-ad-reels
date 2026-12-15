# 外部生成等待与恢复

用户外部生成是正常人工往返点，只阻塞依赖它的分支。

## 1. 交付前

确认 `video/batches/Bxxx_中文描述/` 与同名 `Bxxx_中文描述.tar.gz` 自包含：本批 task、Prompt、副本参考、返回目录都清楚。一个 B 可以包含多个 Material Prompt 与多个 Shot Prompt；同一参考只保留一份。

## 2. VIDEO.md 最短等待摘要

只写当前等待哪个 `Bxxx`、包含哪些 Material / Shot task、返回后要做什么，以及真正受阻的下游。不要复制 Prompt 正文。

## 3. 等待期间

不编造返回、Review、实际出口或采用结果；与该结果无关的其他 Material、Shot、设计、Storyboard 或剪辑继续推进。

## 4. 恢复

先看 `VIDEO.md` 当前摘要、当前 B 的 `returns/<task>/` 和原 Material / Shot 目录：

- 未返回 → 保持等待，不重复建立同一次执行批次；
- 部分 / 一批返回 → Receive 已有 task 并继续其他工作；
- 用户在平台临时改了 Prompt / 参考 → 先把真实 Prompt / 参考同步回正式 Material / Shot，再建立新的 B；
- Receive 中断 → 重跑，已完成 task 不重新分配 Take；
- 用户放弃 → Batch 仍保留为真实执行快照。

批次目录与 tar.gz 保留；Receive 不承担自动清理。

## 5. 不靠画面猜归属

返回结果必须有可靠 Batch task → Material / Shot 映射。平台改文件名没有关系；不能根据画面内容或上传顺序猜归属。
