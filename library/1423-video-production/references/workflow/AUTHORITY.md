# 视频制作权威来源

本文件只规定“哪个文件 / 来源拥有哪类决定”，不建立额外状态数据库。

## 1. 用户明确要求与上游事实

最高优先级是用户明确确认的要求，以及小说 / 章节、客户 brief、官方产品资料、平台要求和素材使用限制。

## 2. 视频脚本层

`VIDEO.md` 或 `SCxx_中文描述/SCxx.md` 拥有改编范围、事件顺序、角色行为、对白与场景级叙事。正文只维护一处。

## 3. 视觉 / 声音设计

`video-visual-design` 和 `video-audio` 拥有人物身份、地点空间规则、整体视觉语言、声音身份等稳定设计。

## 4. Material

`video/shared/` 与 `Vxxx_中文描述/materials/` 中的 Material 目录拥有：

- 对象设计记录；
- 生图 / 声音生成 Prompt；
- 返回 Take；
- 当前正式采用的参考；
- 必要外部来源与使用边界。

Material Prompt 与返回结果直接共置。Prompt 不是设计本身，生成结果也不能反向改写设计。

## 5. Shot

进入正式视频生成后，每个 Shot 的唯一制作记录是 `SCxx_中文描述/SHxxx_中文描述/SHOT.md`。它拥有：

- 镜头目的；
- 角色站位与场面调度；
- 摄影；
- 动作与表演；
- Continuity In / Out；
- 当前引用 Material；
- 硬性约束。

## 6. 正式生成 Prompt

Material 的 `*.prompt.md` 与 Shot 的 `prompt.md` 是执行文本。提示词不是新的事实源；它们从正式设计 / Shot 事实编译而来。

如果 Prompt 与 Material / Shot 正式记录冲突，应修 Prompt，不让执行文本反向覆盖上游。

## 7. Batch

`video/batches/Bxxx_中文描述/` 只保存本次实际外部执行的 task Prompt 副本、共享参考、返回目录和同名 tar.gz。Batch 是执行快照，不是第二套权威状态。

Batch build 后发现输入错误时，先修正式 Material / Shot Prompt，再建立新的 B；旧 B 继续保留真实历史。

## 8. 生成结果

生成结果是模型执行产物，不天然拥有项目事实。经过 Review 后，它的实际可见出口可以成为后续 Shot 的连续性依据，但错误身份、产品结构、剧情事实或模型随机新增内容不能自动升级为正式事实。

## 9. 后期工程

`Vxxx_中文描述/edit/` 拥有整片剪辑、合成、声音混合、字幕、图文和最终导出。正式时间线建立后，它也是最终 Shot Take / 时间范围采用关系的唯一来源。

## 10. 冲突处理顺序

```text
生成结果
→ 对应 Material / Shot Prompt
→ Material / SHOT.md
→ 视觉 / 声音设计与视频脚本
→ 用户 / 上游事实
```

在第一个真正错误的归属层修复，不在下游打补丁掩盖上游错误。

## 完成标准

每个制作决定有清楚归属；Material、Shot、Prompt、Batch 和后期之间没有第二份竞争状态。
