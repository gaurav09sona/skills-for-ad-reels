# references 索引

## 使用原则

- 先读主 `SKILL.md` 的流程说明
- 不要一次性读取所有 reference
- 优先读取当前步骤的 canonical source
- 先锁叙事与连续性，再构建专业摄影决策，再锁审美、编译环境和输出术语
- 如果 canonical source 与 overlay、案例库、词库发生冲突，优先 canonical source；输出格式以 `output-format.md` 为准，生成前采集以 `intake-architecture.md` 为准

## canonical source 列表

| 文件 | 职责 | 何时读取 | 是否 canonical |
|------|------|----------|----------------|
| `intake-architecture.md` | 生成前采集架构 | 开始生成前、信息不全、不知道该追问什么时 | 是 |
| `shot-intent-router.md` | 用户意图 / 故事走向到大体分镜配置的路由 | `Prompt Brief` 初步成形后、导演层和逐镜账本之前 | 是 |
| `director-brief.md` | 叙事节拍、hero frame 与结尾画面 | 需要先把需求压成导演 brief 时 | 是 |
| `reference-shot-deconstruction.md` | 电影片段、导演镜头与经典运镜的拆解编译 | 用户给出参考视频、经典镜头、导演镜头或要求复刻镜头语言时 | 是 |
| `camera-motion-taxonomy.md` | 运镜选择、教学测试、起点路径终点、速度焦点主体锚点与规格堆料过滤 | `Cinematography Decision Profile` 选择实际摄影机运动，或用户要求专项运镜、镜头测试、一镜到底、AI / 玄幻运镜或打斗跟拍时 | 是 |
| `intrusion-reveal-shots.md` | 闯入、突现、反差揭示与压迫登场镜头 | 用户要求突然出现、惊吓、追逐、背景威胁浮现、强 hook reveal 或斯皮尔伯格式人物突现时 | 是 |
| `emotion-performance-engine.md` | 情绪曲线、强度分档、脸身声词表演通道与情绪余波 | 用户要求强情绪、哭戏、争吵、崩溃、压抑、震惊、恐惧、表白、诀别、群体情绪传染或内心戏外化时 | 是 |
| `human-action-authenticity.md` | 人物行为动机、生命反应与多人物触发-反应 | 人物主导、单人物、多人物、静态图转视频、肖像视频或去除 AI 摆拍感时 | 是 |
| `continuity-editing.md` | 连续性、剪辑与视觉层级锁 | 需要锁定轴线、视线、切镜、声音桥与视觉重心时 | 是 |
| `cinematography-decision-profile.md` | 全局与逐镜专业摄影决策 | 所有最终成片在连续性锁之后、审美层之前 | 是 |
| `aesthetic-engine.md` | 审美决策层 | 需要先锁美感主轴、母题、对比曲线和 texture 时 | 是 |
| `environment-render.md` | 公开环境区编译层 | 需要生成 `[环境区]`，控制密度、主体优先和去重边界时 | 是 |
| `shot-ledger.md` | 逐镜内部账本与镜头预算 | 写时间线前，需要先整理每镜 handoff、`observable_payload` 和 `density_profile` 时 | 是 |
| `templates.md` | 内容类型模板库 | 第一次按内容类型建结构时 | 是 |
| `style-presets.md` | 基础风格与 overlay 路由 | 做风格层叠加时 | 是 |
| `japanese-microfilm.md` | 日系微电影 overlay | 用户明确要日系电影感、胶片感、手持呼吸感时 | 是 |
| `cinematography-style-library.md` | 镜头决策词库 | 需要更专业的景别、焦段与运镜建议时 | 否，辅助用 |
| `director-style-cases.md` | 导演与类型片案例库 | 需要借用导演、类型片、广告片或短视频镜头气质时 | 否，辅助用 |
| `martial-arts.md` | 武术动作库 | 动作打斗需要拆招与步法时 | 否，专项辅助 |
| `vocabulary.md` | 高频战斗词汇库 | 动作打斗需要组合词汇、节奏强化时 | 否，专项辅助 |
| `fighting-scenes.md` | 伤势表现强度与动作后果 | 用户明确要求受击、伤势、重伤、战损、灾难后果或强烈身体代价时 | 否，专项辅助 |
| `output-format.md` | 输出结构与自检规则 | 生成最终提示词前 | 是 |
| `compat-matrix.md` | 旧版兼容矩阵 | 维护、迭代、重构、核对旧版能力时 | 是 |

## 关系说明

- `intake-architecture.md` 决定问什么、问到什么时候停
- `shot-intent-router.md` 决定观众站位、故事走向、主故事意图和分镜比例
- `director-brief.md` 决定先看到什么、最该记住什么、最后落在哪一帧
- `reference-shot-deconstruction.md` 决定如何把参考片段拆成动作顺序、景别、构图、运镜和揭示时机
- `camera-motion-taxonomy.md` 决定运镜如何补齐起点、路径、终点、速度曲线、焦点策略、主体锚点、可行性分档、测试模式和规格堆料过滤
- `intrusion-reveal-shots.md` 决定闯入或揭示镜头的观众预期、进入方向、进入速度、镜头反应和余波
- `emotion-performance-engine.md` 决定抽象情绪如何按强度落到脸、身体、声音、台词和环境反馈里
- `human-action-authenticity.md` 决定人物为什么自然动起来，以及动作后的细微反应如何落地
- `continuity-editing.md` 决定镜头为什么能接住，以及视觉重心怎么顺着走
- `cinematography-decision-profile.md` 决定每镜采用什么景别、角度、焦段、焦点、支撑方式、运动和光学手法，并决定哪些中英双语术语需要显式展示
- `aesthetic-engine.md` 决定这条片子为什么好看，以及美感如何持续出现
- `environment-render.md` 决定 `[环境区]` 怎么把世界状态先交代清楚，又不和时间线重复
- `shot-ledger.md` 决定每个镜头如何把导演层和审美层落实成可拍到的镜头
- `templates.md` 只负责内容类型的推进骨架、cut trigger 倾向和模板级风险
- `style-presets.md` 只负责风格层路由，不单独决定时长和切镜密度
- `japanese-microfilm.md` 只写日系微电影相对于通用引擎的增量规则
- `cinematography-style-library.md` 只负责标准术语和表层表达辅助；跨维度摄影决策以 `cinematography-decision-profile.md` 为准，运动路径、教学测试与过滤规则以 `camera-motion-taxonomy.md` 为准
- `output-format.md` 负责四段结构、`Surface Render`、输出前全部 lint 与最终可复制成品
- `compat-matrix.md` 负责维护核对、旧能力归宿和 smoke test 清单
