# LibTV 能力快照（2026-08-05）

【2026-08-05 实测】本快照记录本次审计可复核的当前能力；参考图语义顺序以 [AGENTS.md 的唯一槽位契约](../AGENTS.md#32-参考图槽位契约唯一准则) 为准。

【2026-08-06 发布前复核】重新查询同一实时 schema，保存证据与当前输出均为 `modelKey: star-video2`、`modelName: StarVideo 2.0`；本文已纠正整理阶段误写的旧模型名。认证与既有 A/B 节点也只读复核通过，未触发新生成。

## 1. 审计日期与 CLI 版本

- 【2026-08-05 实测】审计日期为 2026-08-05，`libtv --version` 返回 `1.0.2`。

## 2. 已实际执行的认证相关命令

- 【2026-08-05 实测】`libtv account info` 的成功退出状态是本次采用的可靠登录检查；不记录或展示账户详情。
- 【2026-08-05 实测】`libtv project list` 曾在未登录时返回空列表，因此空列表不能作为已登录证明。
- 【2026-08-05 实测】`libtv project`、`project use`、`upload` 与节点查询在隔离审计图上实际执行；所有项目与远端资源标识均已排除。

## 3. 当前模型库存摘要

| 类别 | 当前 modelKey 摘要 | 证据 |
| --- | --- | --- |
| 视频 | `doubao-seedance-lite`、`doubao-seedance-pro`、`happy-horse-1`、`happy-horse-1.1`、`kling-2.1`、`kling-v2-5-turbo-pro`、`kling-v2-6`、`kling-v3-motion-control`、`kling-v3-omni`、`kling-v3-turbo`、`kling-video-o1`、`kling-video-o3`、`midjourney-video`、`MiniMax-Hailuo-2.3`、`MiniMax-Hailuo-2.3-Fast`、`MiniMax-Hailuo-H3`、`MiniMax-Hailuo-o2`、`omnihuman-1.5`、`pixverse-v5`、`pixverse-v5.5`、`seedance-1.5-pro`、`star-video2`、`star-video2-fast`、`star-video2-mini`、`viduq2`、`viduq2-pro`、`viduq2-turbo`、`viduq3-pro`、`wanx2.7-video`、`wanxiang-plus`、`wanxiang-preview`、`wanxiang-v2-6`。 | 【实时 schema】 |
| 图像 | `doubao-seedream-5-0-pro`、`jimeng-4.6`、`lib-image-2`、`mj-niji7`、`mj-v7`、`mj-v8.1`、`mj-v8.2`、`nebula-2-flash`、`nebula-core`、`nebula-ultra`、`qwen`、`qwen-edit`、`seedream-4`、`seedream-4.5`、`seedream-5`、`z-image`。 | 【实时 schema】 |
| 音频 | `mureka-8`、`seed-audio-1.0`、`speech-2.8-hd`、`speech-2.8-turbo`、`vocal-music`、`vocal-v3`。 | 【实时 schema】 |
| 文本 | `aurora-3-lite`、`aurora-3-prime`、`cvlm-5.5`、`qwen-3-vl-flash`。 | 【实时 schema】 |
| 脚本 | `aurora-3-lite`、`aurora-3-prime`、`cvlm-5.5`、`lib-image-2`、`nebula-2-flash`、`nebula-ultra`、`seedream-4`、`seedream-4.5`、`seedream-5`、`z-image`。 | 【实时 schema】 |

## 4. StarVideo 2.0 的当前 schema 与标识符

- 【实时 schema】用 `libtv model star-video2` 查询 schema；创建节点的 `-s model=` 则必须使用当前 `modelName`：`StarVideo 2.0`。
- 【实时 schema】`star-video2` 支持 `image2video`，允许 1–9 张图像输入，分辨率为 `480p`、`720p`、`1080p`、`4k`，时长为 4–15 秒，画幅为 `adaptive`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`、`21:9`，`enableSound` 为 `on` 或 `off`。
- 【2026-08-05 实测】schema 只规定可接收的输入数量；多参考图的推荐语义顺序来自下述受控 A/B，而非 schema 自身。

## 5. A/B 参数、保守预算与范围内结论

- 【2026-08-05 实测】A/B 均使用三个合成、非真人输入，`StarVideo 2.0`、`image2video`、480p、4 秒、16:9、声音关闭与等效 prompt；仅互换前两个参考槽位。
- 【2026-08-05 实测】A 为“角色→故事板→场景”，总分 28/30；B 为“故事板→角色→场景”，总分 30/30，B 在身份稳定与首帧洁净度取胜，其余维度持平。
- 【2026-08-05 实测】保守毛预算为 3000/5000：两条完成的 A/B 作业直接对应 2000，因首次错误模型键调用的原始同期记录未保留，额外保留 1000 储备；未声称未观察到的实际扣费或退款。
- 【2026-08-05 实测】本次受控、当前模型的多参考 `image2video` 默认顺序为“clean 九宫格故事板→角色定版→场景定版→其后按需道具”；该结论不外推为其他模式或单图场景的普遍规律。

## 6. 仅由 help/schema 验证的命令能力

- 【实时 schema】`node create --help` 与视频库存共同验证了 schema 查询键和创建参数 `modelName` 的分工，创建示例必须保留这种双标识符写法。
- 【实时 schema】核心命令帮助覆盖 `project`、`group`、`upload`、`node`、`model`、`script` 与 `image`；未在本次审计中逐项执行的能力不得视为已通过执行验证。

## 7. 实际节点执行验证到的行为

- 【2026-08-05 实测】隔离审计图中恰有三个合成图像输入和两个视频输出节点，未继续生成额外视频。
- 【2026-08-05 实测】两次成功的 `node create --run` 前台调用均超时，但后端作业继续完成；每次均先查询既有节点再决定是否重试，因此 A、B 都没有重试或重复提交。
- 【2026-08-05 实测】两段输出均已下载并用抽帧拼图检查，评分结果支持第 5 节的受限结论。

## 8. 未重测的历史说法

- 【历史经验，未重测】2026-06 首版中关于各分辨率积分量级、长镜头漂移、环境音复用、审核处置与终剪经验仍可作为待验证工作经验，不能被本快照当作当前平台保证。
- 【历史经验，未重测】首版的“角色图永远第一”启发式没有作为通用规则保留；本次只以受控多参考测试的结果约束当前默认槽位顺序。

## 9. 相对于 2026-06 首版的差异

- 【2026-08-05 实测】认证检查改以 `account info` 的成功退出为准，空的 `project list` 不再被当作登录证据。
- 【2026-08-05 实测】文档现在区分 schema 查询键 `star-video2` 与创建参数 `StarVideo 2.0`，避免将两者互换。
- 【2026-08-05 实测】多参考 `image2video` 的默认槽位从角色优先改为故事板优先，并将其限定为本次当前模型的受控结论。

## 10. 隐私说明

- 【2026-08-05 实测】本快照不包含项目或远端资源 ID、结果或资源 URL、凭据、账户详情、账户余额或远端 key；只保留可复核的脱敏能力结论。
