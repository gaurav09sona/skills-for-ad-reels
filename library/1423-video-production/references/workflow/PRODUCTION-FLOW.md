# AI 视频 Production 流程

本文件描述 `video-production` 的依赖驱动循环，不是固定阶段表。单个 Agent 连贯推进一支 V，专业 Skill 是方法，不是部门交接。

## 1. 恢复

读取当前 `Vxxx_中文描述/VIDEO.md`、`scenes/SCxx_中文描述/SCxx.md`、各 `SHxxx_中文描述/SHOT.md`、共享 / 本视频 Material、Material / Shot 的 Prompt 与 Take、已有 Batch 和正式剪辑记录，并核对真实文件。

## 2. 当前缺口决定下一步

- 整片表达 / 改编策略不清 → Director / Script；
- 人物 / 地点 / 道具 / 参考不足 → Visual Design；
- Scene / Shot 结构、动作衔接不足 → Storyboard；
- 机位 / 构图 / 运动 / 用光不足 → Cinematography；
- 声音身份 / 声音层设计不足 → Audio；
- Material 或 Shot Prompt 已齐全 → Generation；
- Take 返回 → Review；
- 已有可用素材 → Editing 可随时粗剪。

不同 Material 和 Shot 可以同时处于不同进度。只暂停依赖缺失输入的分支。

## 3. 常见循环

缺人物 / 环境参考 → 在 Material 目录编写生图 Prompt → Batch → Receive → Review → Material 记录采用 Take → 创建 / 完善 `SCxx_中文描述/SHxxx_中文描述` → 从 Shot 与 Material 编译 `prompt.md` → Batch → 用户生成视频 → Receive 到原 SH → Review → 下一 Shot 继承实际出口。

图片 / 视频结果暴露问题时只回修真实根因：设计 / Material、Scene / Shot、Cinematography、Prompt、模型能力或确定性后期。

## 4. Scene 与 Shot

一个 Scene 可以包含多个视频 Shot。每个 Shot 是一段内部不断开的连续画面，通常约 5–30 秒。发生切镜就建立下一个 Shot。

前一 Shot 的实际出口可以阻塞后一 Shot；不依赖实际出口的多个 Shot 可以进入同一个 B 批次。

## 5. 人工外部生成

生成由用户外部执行时，Agent 交付 `video/batches/Bxxx_中文描述/Bxxx_中文描述.tar.gz`。一个 B 可以混合多个 Material Prompt 与多个 Shot Prompt，共享参考只复制一次。只暂停依赖该返回结果的分支，其他独立工作继续。

## 6. 结束

一轮 Production 在用户限定范围完成、当前可做事项都推进到真实依赖边界、或需要等待用户 / 真实资料时自然结束。不要因为某个 Skill 调用完成就机械停下。
