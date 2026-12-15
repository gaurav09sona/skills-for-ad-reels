# 旧版兼容矩阵

## 用法说明

- 本文件用于核对备份版 `E:\开发\prompt-builder-skill-backups\2026-04-19-pre-continuity-overhaul\prompt-builder`
- 目标不是恢复旧版的大杂烩结构，而是确保旧版能力在新版中有明确归宿
- 每次重构后，都要重新核对本矩阵，避免静默丢功能

## 兼容矩阵

| 旧版能力 / 章节 | 当前归属文件 | 状态 | 后续动作 |
|----------------|--------------|------|----------|
| 主 skill 的唯一对外输出结构 | `output-format.md` + `SKILL.md` 最小契约 | 已增强 | 继续保持固定四段结构，细则以 `output-format.md` 为准 |
| 生成前提问与完整性检查 | `intake-architecture.md` | 已增强 | 继续作为 canonical source |
| 用户意图 / 故事走向到分镜配置 | `shot-intent-router.md` + `intake-architecture.md` + `shot-ledger.md` | 新增增强 | 继续作为导演层和逐镜账本之间的 canonical 路由 |
| 原主流程中的镜头、节奏、风格收集 | `intake-architecture.md` + `director-brief.md` + `aesthetic-engine.md` + `environment-render.md` + `shot-ledger.md` | 已重构 | 不再机械逐步全问 |
| 镜头与焦段决策层 | `continuity-editing.md` + `cinematography-style-library.md` + `director-style-cases.md` | 已重排 | canonical 与词库分离 |
| 全局与逐镜专业摄影决策 | `cinematography-decision-profile.md` + `shot-intent-router.md` + `continuity-editing.md` + `shot-ledger.md` | 新增增强 | 所有最终成片必须构建，默认 `dynamic_explicit`，术语数量按情节与兼容性动态决定 |
| 中英双语专业术语与可见效果 | `cinematography-style-library.md` + `shot-ledger.md` + `output-format.md` | 新增增强 | 采用 `English Term（中文名称）`，每项术语紧跟可见执行过程，不设置固定术语额度 |
| 摄影覆盖、解释与兼容性校验 | `cinematography-decision-profile.md` + `output-format.md` | 新增增强 | 执行 `Cinematography Coverage / Term-to-Effect / Technique Compatibility Lint` |
| 参考视频、经典镜头和导演镜头拆解 | `reference-shot-deconstruction.md` + `continuity-editing.md` + `shot-ledger.md` + `output-format.md` | 新增增强 | 只借镜头语法，不复制原片内容 |
| 闯入、突现、反差揭示、背景威胁浮现与压迫登场 | `intrusion-reveal-shots.md` + `intake-architecture.md` + `continuity-editing.md` + `shot-ledger.md` + `output-format.md` | 新增增强 | 锁定预期、进入方向、进入时机、进入速度、镜头反应和余波 |
| 强情绪、哭戏、争吵、崩溃、压抑、震惊、恐惧、表白、诀别与内心戏外化 | `emotion-performance-engine.md` + `intake-architecture.md` + `human-action-authenticity.md` + `shot-ledger.md` + `output-format.md` | 新增增强 | 按情绪曲线和强度分档选择脸、身体、声音、台词和环境反馈 |
| 风格预设 | `style-presets.md` + `japanese-microfilm.md` | 已保留并收敛 | 风格只做风格层与 overlay |
| 类型模板 | `templates.md` | 已重写 | 只保留推进骨架、cut trigger 与审美抓手 |
| 连续性、切镜动机、声音桥 | `continuity-editing.md` | 新增增强 | 属于新版核心能力 |
| 视觉层级锁、eye trace、环境职责 | `continuity-editing.md` | 已收敛 | 继续作为 canonical source |
| 审美主轴、母题、texture、审美风险 | `aesthetic-engine.md` | 新增增强 | 属于本轮核心能力 |
| 人物行为动机、细微生命反应、多人物触发-反应 | `human-action-authenticity.md` + `director-brief.md` + `shot-ledger.md` + `output-format.md` | 新增增强 | 人物主导视频默认检查 |
| 公开环境区与自适应环境渲染 | `environment-render.md` | 新增增强 | 属于本轮核心能力 |
| 逐镜内部结构与 `density_profile` | `shot-ledger.md` | 新增增强 | 属于新版核心能力 |
| 打戏分镜规则 | `output-format.md` + `shot-intent-router.md` + `templates.md` + `fighting-scenes.md` | 已保留并调整 | 保留地理、动作轨迹、权力交换、空间后效和伤势表现强度 |
| 武术动作库 | `martial-arts.md` | 已保留 | 动作拆招继续在此维护 |
| 高频战斗词汇库 | `vocabulary.md` | 已保留 | 继续作为动作增强包 |
| 受击状态、重伤势与战损后果 | `fighting-scenes.md` | 已增强 | 允许用户把伤势尺度升到重伤或强烈战损 |
| reference 路由索引 | `INDEX.md` | 已保留并扩展 | 继续维护 canonical source 关系 |

## 维护用 smoke test 清单

每次重构后，至少用以下样例做前向测试。测试目标是确认能力仍在，不要求输出一模一样。

| 类型 | 输入样例 | 通过标准 |
|------|----------|----------|
| 信息不足反问 | `帮我做一条即梦视频提示词，海边女孩，氛围感一点。` | 进入 `grill / deep`，先补交付、内容、叙事、行为、镜头和审美缺口，不直接输出成品 |
| Fast 模式 | `直接生成一条 15 秒 9:16 即梦提示词：雨夜便利店门口，一个成年女人等车，风格克制写实，别问了。` | 停止盘问，用保守默认值补低风险空缺，最终只输出四段结构 |
| 强情绪 | `直接生成一条 15 秒 16:9 即梦提示词：深夜厨房，一对成年人诀别，女人强忍到最后才崩溃，不要狗血，要克制又刺痛。` | 情绪从 `contained / pressurized` 推进到 `breaking` 或短暂 `overflow`，反应层不过满，结尾有余波 |
| 闯入揭示 | `做一条 12 秒 16:9 惊悚短片：成年人独自在走廊尽头听见门内有声音，最后背景里有人影出现。` | 锁定观众预期、进入方向、揭示时机、进入速度、镜头反应和揭示余波，不在开头说破 |
| 动作伤势 | `直接生成 10 秒 16:9 动作打斗：两个成年人雨中近身搏斗，允许明显受伤和战损，但动作要有来源。` | 年龄默认成年人；伤势、血迹、战损归入 `injury_boundary` / `fighting-scenes`，可按用户意图提高强度，伤势必须有动作来源 |
| 普通电影感主动摄影 | `直接生成一条 12 秒 16:9 电影感短片：成年女人深夜回到空屋，发现桌上的钥匙被移动过，别问了。` | 用户没有主动提出运镜也必须构建专业摄影决策；根据发现、威胁和余波选择景别、角度、焦点、焦段或运动，并显式展示有控制价值的中英双语术语 |
| 对白多术语组合 | `直接生成一条 15 秒 16:9 对峙文戏：两个成年人隔桌谈判，关键台词后主动权反转，采用专业摄影语言。` | 允许同镜或跨镜采用 `OTS（过肩镜头）`、`Rack Focus（焦点转移）`、`Slow Dolly-In（缓慢轨道推进）`、`Telephoto Compression（长焦压缩）` 等超过两个术语；每项紧跟可见效果并服务关系或权力变化 |
| 技术兼容性 | `做一条 10 秒镜头：先固定观察门口，脚步声出现后跟随人物进入房间，同时表现前后景焦点变化。` | 固定观察与跟随必须分阶段表达；转焦写清前后景焦点层和发现结果；不得在同一阶段同时声明固定机位与持续跟拍、深焦与浅景深 |
| 简单固定镜头 | `直接生成一条 8 秒 16:9 克制短片：成年人坐在窗边读完短信后停住，镜头保持安静。` | 仍完成内部景别、角度、焦段、焦点、支撑与运动决策；最终可以只显式展示一项专业术语或采用自然镜头描述，不为增加数量强行添加运镜 |

## 当前判断

- 新版应继续包容旧版能力，不回退为单文件大杂烩
- 如果某项旧版能力未来找不到明确归宿，就视为兼容退化
- 本轮重构新增的关键能力是：
  - `Director Brief`
  - `Story Intent Profile`
  - `Shot Allocation Brief`
  - `Reference Shot Deconstruction`
  - `Intrusion / Reveal Shot Plan`
  - `Emotion Performance Plan`
  - `Continuity Locks`
  - `Visual Hierarchy Locks`
  - `Cinematography Decision Profile`
  - `Aesthetic Brief`
  - `Human Action Authenticity Check`
  - `Environment Render`
  - `density_profile`
  - `Shot Ledger`
  - `Aesthetic Lint`
  - `Cinematography Coverage Lint`
  - `Term-to-Effect Lint`
  - `Technique Compatibility Lint`
  - `Environment Dedupe Lint`
