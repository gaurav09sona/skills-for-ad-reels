# Shot Ledger 架构

## 用法说明

- 本文件是“逐镜头内部账本”的 canonical source
- 在真正写 `[时间线区]` 之前，应先把每个镜头整理成 ledger，再把 ledger 翻译成自然语言
- ledger 是内部结构，不直接原样输出给用户
- ledger 不只负责 narrative job，也负责 visual job
- ledger 不能直接拼成最终 prose；必须先经过 `observable_payload` 和 `Surface Render`
- 本文件只消费上游已经完成的导演层、连续性层、专业摄影层和审美层，不再自己重新定义这些层
- `[环境区]` 不是 ledger 直出；ledger 中的 `environment_feedback` 只服务 `[时间线区]`

## 每镜必填字段

| 字段 | 说明 |
|------|------|
| `shot_id` | 镜头编号，便于内部排序 |
| `duration` | 镜头时长或时段 |
| `purpose` | 该镜头主要承担什么任务 |
| `shot_intent` | 该镜头服务 `Shot Allocation Brief` 中的哪个意图，如 `orient`、`align`、`reveal`、`shift_power`、`prove_value` |
| `viewer_alignment_role` | 这一镜把观众放在旁观、贴近主体、威胁视角、品牌欲望、证据观察还是节拍伙伴的位置 |
| `information_release` | 这一镜的信息策略：提前交代、延迟、隐藏、误导、证明、对比、兑现 |
| `start_state` | 开始时人物/产品/空间处于什么状态 |
| `end_state` | 结束时变成什么状态 |
| `camera_move` | 机位或镜头动作 |
| `camera_start` | 镜头起点：从哪里、看什么、以什么景别开始 |
| `camera_path` | 镜头路径：沿什么方向、轨迹、遮挡、主体或空间关系移动 |
| `movement_logic` | 摄影机为什么移动，移动如何服务动作或揭示 |
| `speed_curve` | 运镜速度曲线：匀速、渐快渐慢、先停后冲、呼吸式、心跳式、步进式或骤停 |
| `focus_strategy` | 焦点策略：焦点锁定、焦点转移、失焦转清晰、多焦点同步或主观视线同步 |
| `reveal_timing` | 关键信息在本镜或本段何时出现 |
| `camera_end` | 镜头终点：最后停在哪里，观众记住什么 |
| `motion_feasibility_tier` | 运镜可行性分档：`实拍可行`、`AI 强化`、`玄幻专属` |
| `motion_risk_notes` | 运镜风险：出框、失焦、空间不可读、时间线混乱、过度穿越或规格堆料 |
| `framing` | 景别、角度、焦段倾向 |
| `framing_term` | 需要显式展示时采用的中英双语景别或构图术语 |
| `angle_term` | 需要显式展示时采用的中英双语机位角度术语 |
| `lens_term` | 需要显式展示时采用的焦段、透视或压缩术语 |
| `focus_term` | 需要显式展示时采用的景深、转焦或焦点术语 |
| `support_term` | 固定机位、手持、稳定器、轨道、摇臂、无人机等摄影机支撑方式 |
| `movement_term` | 推进、拉出、横移、跟随、环绕、升降或甩镜等运动术语 |
| `optical_term` | 光学变焦、眩晕变焦、广角近景、长焦压缩或微距等光学手法 |
| `visible_cinematography_terms` | 最终 prose 需要显式展示的中英双语专业术语集合，不设置固定数量 |
| `term_effect_explanation` | 每项显式术语对应的可见执行过程与画面结果 |
| `technique_compatibility_notes` | 多项技术在空间、焦点、运动、支撑方式和时间上的兼容性结论 |
| `presence_mode` | 主体如何在这镜里被看见或被感到在场 |
| `subject_anchor` | 这镜回扣主体的哪个状态、动作残留、情绪余波或空间后果 |
| `subject_action` | 主体动作与微动作 |
| `behavior_trigger` | 这镜里触发人物动作的事件、声音、视线、道具或关系变化 |
| `life_response` | 眨眼、呼吸、手指、嘴唇、重心、衣料等低强度生命反应 |
| `emotion_intensity` | 情绪强度分档：`contained`、`pressurized`、`breaking`、`overflow`；无强情绪时可留空 |
| `performance_channel_mix` | 本镜情绪主要落在哪些通道：脸、身体、声音、台词、环境反馈 |
| `voice_reaction` | 呼吸、音量、音质、停顿、破音或无声反应 |
| `emotion_aftermath` | 情绪动作之后留下的身体、声音或空间余波 |
| `aftermath` | 动作完成后留下的身体、情绪或空间状态 |
| `environment_feedback` | 光影、风、反光、道具、空间变化 |
| `aesthetic_handle` | 本镜头主要兑现哪一种美感抓手，如构图、光、质地、动势、尺度或情绪 |
| `motif_echo` | 本镜头如何重复、变形或收束主母题 |
| `observable_payload` | 观众实际会看到或听到的变化，供最终 prose 渲染使用 |
| `cut_trigger` | 为什么在这里切镜 |
| `sound_cue` | 该镜头承接或释放什么声音 |
| `handoff` | 它怎么把信息交给下一镜 |
| `eye_trace_target` | 这一镜希望观众的眼睛最终停在哪里 |
| `dominant_shape` | 这一镜最主要的形状、轮廓或视觉块面 |
| `depth_layers` | 前景 / 中景 / 后景是怎样分工的 |
| `hold_value` | 这一镜值不值得停留，多停留时观众还会不会继续看 |
| `visual_reset` | 如果这镜和上一镜的视觉重心差很大，用什么重置观众视线 |
| `environment_role` | 环境在这镜里承担 `frame/reveal`、`scale`、`texture`、`transition cover` 中哪一种职责 |

## 闯入 / 揭示镜头附加字段

当某个镜头承担突然闯入、反差揭示、背景威胁浮现、追逐入画或压迫登场时，额外补齐：

| 字段 | 说明 |
|------|------|
| `pre_reveal_expectation` | 闯入前观众被引导看什么，误以为什么才是主信息 |
| `intrusion_subject` | 真正进入画面、改变信息或改变权力关系的主体 |
| `entry_vector` | 从下方、侧方、背景、前景遮挡后、画外、反射或空间深处进入 |
| `entry_layer` | 闯入发生在前景、中景、后景、画面边缘、画面中心或反射层 |
| `entry_speed` | 猛地、骤然、横冲、缓缓浮现、贴近逼近、停顿半拍或瞬间飞扑 |
| `camera_response` | 闯入后镜头固定、转焦、甩镜、跟随、后退、环绕、推近或切反应 |
| `post_reveal_aftermath` | 闯入后的身体反应、空间后果、声音残留或最终压迫关系 |

这些字段来自 `intrusion-reveal-shots.md`，不得直接作为字段名写进最终 prose。

## Internal-only 字段

- 以下字段只服务于内部规划与校验，不得直接进入用户可见时间线：
  - `presence_mode`
  - `subject_anchor`
  - `purpose`
  - `cut_trigger`
  - `eye_trace_target`
  - `hold_value`
  - `visual_reset`
  - `environment_role`
  - `aesthetic_handle`
  - `motif_echo`
  - `motion_feasibility_tier`
  - `motion_risk_notes`
  - `visible_cinematography_terms`
  - `term_effect_explanation`
  - `technique_compatibility_notes`
- brief 层的 `hero_frame`、`payoff`、`exit_image` 也属于 internal-only；它们只能影响镜头排序、时值分配和高潮位置
- 对外 prose 默认只允许从这些字段渲染：`camera_move`、`visible_cinematography_terms` 的表层术语值、`term_effect_explanation` 的可见结果、`subject_action`、`environment_feedback`、`observable_payload`、`sound_cue`

## 输入来源

- `asset_mode` 的语义由 `intake-architecture.md` 定义
- `scene_family`、`dominant_story_intent`、`story_motion`、`viewer_alignment` 与 `shot_allocation_hint` 由 `shot-intent-router.md` 定义
- `camera_start`、`movement_logic`、`reveal_timing`、`camera_end` 和参考镜头边界由 `reference-shot-deconstruction.md` 定义
- `Camera Motion Profile`、`camera_path`、`speed_curve`、`focus_strategy`、`motion_feasibility_tier`、`motion_risk_notes` 和运镜测试规则由 `camera-motion-taxonomy.md` 定义
- `framing_term`、`angle_term`、`lens_term`、`focus_term`、`support_term`、`movement_term`、`optical_term`、`visible_cinematography_terms`、`term_effect_explanation` 和 `technique_compatibility_notes` 由 `cinematography-decision-profile.md` 定义
- 闯入、突现、反差揭示和压迫登场的方向、时机、速度与镜头反应由 `intrusion-reveal-shots.md` 定义
- 情绪曲线、强度分档、表演通道、声音反应和情绪余波由 `emotion-performance-engine.md` 定义
- `hero_frame`、`exit_image`、`where / who / what`、`presence_strategy` 由 `director-brief.md` 定义
- `behavior_trigger`、`life_response`、多人物触发-反应关系由 `human-action-authenticity.md` 定义
- `lens_band`、`movement_family`、`negative_space_policy`、`environment_role`、`proxy_shot_policy` 由 `continuity-editing.md` 定义
- `beauty_axis`、`motif_strategy`、`contrast_curve`、`texture_priority`、`image_memory_curve`、`aesthetic_risk`、`beauty_payoff` 由 `aesthetic-engine.md` 定义
- 公开 `[环境区]` 由 `environment-render.md` 定义

## 构建步骤

1. 先读取 `shot-intent-router.md`，拿到 `Story Intent Profile` 与 `Shot Allocation Brief`
2. 再从 `director-brief.md` 决定总推进结构
3. 再从 `continuity-editing.md` 锁定 axis、screen direction、eyeline 和 sound bridge
4. 再从 `continuity-editing.md` 构建 `Visual Hierarchy Locks`
5. 从 `cinematography-decision-profile.md` 为每个镜头构建景别、角度、焦段、焦点、支撑方式、运动、光学手法、显式术语和技术兼容性
6. 如果涉及明确物理运镜、镜头测试、AI / 玄幻空间运镜或打斗跟拍，再从 `camera-motion-taxonomy.md` 构建 `Camera Motion Profile`
7. 再从 `aesthetic-engine.md` 决定 `beauty_axis`、母题、对比曲线与 texture priority
8. 先锁 `density_profile` 与镜头预算
9. 根据总时长、素材模式、内容类型和 `shot_allocation_hint`，估算合理镜头数
10. 给每个镜头分配 `purpose` 与 `shot_intent`
11. 每镜都写 `viewer_alignment_role` 与 `information_release`
12. 每镜都写 `start_state -> end_state`
13. 每镜都完成 `framing / angle / lens / focus / support / movement / optical` 摄影决策
14. 如果使用参考镜头，先写 `camera_start -> movement_logic -> reveal_timing -> camera_end`
15. 如果涉及明确运镜，先写 `camera_start -> camera_path -> camera_end -> speed_curve -> focus_strategy -> subject_anchor`
16. 如果镜头承担闯入或揭示，先写 `pre_reveal_expectation -> entry_vector -> reveal_timing -> entry_speed -> camera_response -> post_reveal_aftermath`
17. 如果镜头承担强情绪，先写 `emotion_curve -> emotion_intensity -> performance_channel_mix -> emotion_aftermath`
18. 人物主导镜头先写 `behavior_trigger -> subject_action -> life_response -> aftermath`
19. 每镜都先决定 `presence_mode` 和 `subject_anchor`
20. 每镜都写 `aesthetic_handle` 与 `motif_echo`
21. 每镜都写 `visible_cinematography_terms -> term_effect_explanation -> technique_compatibility_notes`
22. 每镜都写 `observable_payload`
23. 每镜都写 `cut_trigger`
24. 每镜都写 `eye_trace_target`、`depth_layers` 和 `environment_role`
25. 确认 `handoff` 真能让下一镜成立，并且代理镜头没有超出 `proxy_shot_policy`

## `presence_mode`

| 取值 | 说明 | 常见用途 |
|------|------|----------|
| `onscreen` | 主体直接在画面里承担主要视觉锚点 | 建立人物、反应、主要动作推进 |
| `detail-proxy` | 只拍主体的一部分或与主体强绑定的细节 | 手部触感、脚步、挂件、裙摆、呼吸痕迹 |
| `environment-proxy` | 通过空间或物件承接主体刚发生过的动作与状态 | 栏杆、轨道、门框、空座位、刚被压过的草 |
| `reflection-proxy` | 通过镜中、玻璃、水面或反光面承接主体 | 反射镜、玻璃橱窗、水面倒影 |
| `witness-space` | 空间短暂接管画面，见证主体离开、即将进入或情绪停顿 | 巷口、站台、街角、夕阳被列车切开的画面 |

- 人物主导内容里，前 `3` 个镜头应优先保证 `onscreen` 或清楚的主体建立，再使用更自由的 proxy。
- 任何非 `onscreen` 镜头都必须写出 `subject_anchor`，否则说明它只剩气氛，没有主体。
- `text-only`、`15 秒`、人物情绪短片默认允许 `proxy-balanced`，但连续非 `onscreen` 镜头默认不超过 `2` 个。

## `density_profile`

`density_profile` 是本文件的 canonical source。它由 `content_template + style_overlay + asset_mode + duration` 联合决定，不要求用户显式填写。

| 预设 | 适合情况 | 特征 | 15 秒参考 beat |
|------|----------|------|----------------|
| `meditative` | 空间情绪、留白、观察感很强的短片 | 观察镜更长，insert 极少，强调停顿与比例 | `5-7` |
| `balanced` | 大多数 `text-only` 叙事任务 | 节奏清楚，镜头轻重明显，可读性优先 | `6-8` |
| `dense_montage` | 高频叙事、日常 montage、部分竖屏人物内容 | 更密，但仍保留 subject lock 和 handoff | `8-10` |
| `impact_dense` | 强 hook 社媒、部分动作或冲击型短片 | 节奏更快，只在 anchor 足够明确时使用 | `9-12` |

### `asset_mode` 对密度的影响

- `text-only`：
  - 默认不超过当前模板的基线预算
  - 情绪与关系镜优先保留可读时长
  - 宁可少一镜，也不要无意义补碎镜
- `storyboard/keyframe-assisted`：
  - 可在 continuity anchor 足够明确时额外插入 `1-2` 个短 insert / cutaway
  - 仍不得牺牲主叙事镜的空间和动作可读性

## 模板级镜头预算

| 内容类型 | 画幅 / 条件 | 建议 beat 数 | insert 上限 | 备注 |
|----------|-------------|--------------|-------------|------|
| 情绪 / 人物短片 | `16:9` | `6-8` | `2` | 可向 `meditative` 或 `balanced` 偏 |
| 情绪 / 人物短片 | `9:16` | `7-9` | `2` | 可向 `balanced` 或 `dense_montage` 偏 |
| 竖屏社媒 / 时尚人物 | `15 秒` | `8-10` | `3` | `dense_montage` 常见，仍要保留 subject lock |
| narrative microfilm | `15 秒` | `6-7` | `2` | 多数情况更适合 `meditative` 或 `balanced` |
| 产品 / 品牌短片 | `15 秒` | `6-8` | `3` | `balanced` 常见，proof 只保留最值钱的细节 |
| 动作场面 | `10-15 秒` | `7-10` | `2` | 默认 `balanced`，只有 anchor 足够清楚时才升到 `impact_dense` |
| 创意特效 | `8-12 秒` | `6-9` | `2` | 先保证状态变化清楚，再谈奇观密度 |
| 文戏 / 对白 / 谈判 | `10-15 秒` | `5-7` | `1` | 优先保留 two shot、倾听和 reaction，不机械加快 |
| 感情戏 / 亲密关系 | `10-15 秒` | `5-7` | `2` | 距离变化和触感证据优先，结尾默认减速 |
| 悬疑 / 惊悚 / 恐怖 | `10-15 秒` | `6-8` | `2` | reveal 不提前，允许 long hold 和 negative space |
| 喜剧 / 荒诞 | `6-12 秒` | `5-7` | `1` | setup 和 punchline 需要可读停留 |
| 纪录 / 纪实 | `10-15 秒` | `6-8` | `3` | B-roll 必须承担证据、语境或转场职责 |
| 音乐 / 舞蹈 / 表演 | `8-15 秒` | `7-10` | `2` | 舞蹈完整性优先时保留 full body |
| 史诗 / 奇观 / 灾难 | `10-15 秒` | `6-8` | `2` | wide 建尺度，medium 保人物锚点 |
| 美食 / 工艺 / 流程 | `6-15 秒` | `6-9` | `3` | macro 服务质感证据，不抢流程可读性 |
| 运动 / 竞技 | `8-15 秒` | `7-10` | `2` | 定期回场地规则和目标结果 |

### `shot_allocation_hint` 对预算的影响

- `dominant_story_intent = orient / scale`：优先保证 `wide / full body`，insert 上限不自动增加。
- `dominant_story_intent = align / intensify_intimacy`：优先保证 `medium / OTS / reaction close-up`，避免过早切成细节拼贴。
- `dominant_story_intent = withhold_threat`：允许更长 hold 和 negative space，reveal 镜头必须落在 pivot 或 payoff 附近。
- `dominant_story_intent = prove_value / show_process`：允许提高 `insert / macro` 比例，但每个细节必须对应卖点、步骤或状态变化。
- `dominant_story_intent = sync_rhythm`：允许提高短镜比例，但至少保留一个完整身体或完整动作短语。
- `dominant_story_intent = release_afterglow`：结尾 `1-2` 镜默认减速，不再加入新信息。

## 常见 cut trigger

- 身体位移：起步、停步、转身、抬头、俯身
- 视线变化：看向某物、回看、对视被接住
- 手部动作：开门、翻页、点火、触碰、整理衣角
- 物理反馈：风吹、灯亮、门铃、杯盖、冷雾、雨滴、屏幕亮起
- 情绪节点：迟疑、下定决心、意识到、放松、失衡
- 行为触发：画外脚步、屏幕亮起、对方靠近、道具被碰响、风扰乱发丝、听到一句话后停顿

## 输出映射规则

- `[时间线区]` 每一行不直接暴露 ledger 字段名
- 先用 `observable_payload` 整理出“观众真正会看到或听到什么”
- 再把 `camera_start`、`camera_path`、`camera_end`、`camera_move`、`movement_logic`、`speed_curve`、`focus_strategy`、`reveal_timing`、`behavior_trigger`、`subject_action`、`life_response`、`environment_feedback`、`sound_cue` 翻译成自然语言 prose
- 把 `visible_cinematography_terms` 按中英双语格式嵌入镜头句，并用 `term_effect_explanation` 紧跟可见执行过程；不输出内部字段名
- 强情绪镜头把 `emotion_intensity`、`performance_channel_mix`、`voice_reaction` 和 `emotion_aftermath` 翻译成脸、身体、声音、台词和空间余波，不暴露字段名
- 如果是闯入或揭示镜头，把 `entry_vector`、`entry_speed`、`camera_response` 和 `post_reveal_aftermath` 翻译成可见画面，不暴露内部字段名
- 如果 `presence_mode` 不是 `onscreen`，对外 prose 仍然必须让读者看见主体痕迹、动作后效、情绪延续或空间关系
- 运镜子句必须带显式主语，默认优先使用：
  - `镜头以...`
  - `镜头从...`
  - `镜头保持...`
  - `画面停在...`
- 不要让英文运镜术语直接裸奔在句首
- 多项专业术语可以同时进入一句 prose，但必须来自不同或兼容维度，并通过 `technique_compatibility_notes`
- `aesthetic_handle` 和 `motif_echo` 只负责影响表层句子的选择，不直接作为标签外露
- 每一行必须让读者能推断出镜头目的，但不能直接解释镜头目的
- 每一行可以让理由被看出来，不能把理由写成作者旁注
- 如果一行写完后看不出它为什么存在，就说明 `purpose` 还没锁好
- 如果一行写完后出现 `这一镜`、`回答`、`作为 hero frame` 之类的解释腔，就说明 `Surface Render` 失败，需要重写

## 快速自检

- 每一镜是否知道自己为什么存在
- 每一镜是否知道自己服务哪个 `shot_intent`
- 每一镜的景别和运镜是否匹配 `viewer_alignment_role` 与 `information_release`
- 每一镜是否已经完成景别、角度、焦段、焦点、支撑方式、运动和光学决策
- 显式术语是否采用中英双语格式，并紧跟对应的可见效果
- 多项技术是否通过兼容性和时间可行性检查，而不是按数量机械裁剪
- 每一镜是否知道自己的 visual job，而不是只会写漂亮 prose
- 每一镜是否真的从上一镜接过状态，而不是重开
- 人物动作是否有行为触发、前后变化和细微生命反应
- 强情绪是否按强度选择反应层，而不是每镜都堆满全部身体反应
- 参考镜头是否已经被拆成可执行的起点、运动、揭示和终点
- 明确运镜是否已经补齐起点、路径、终点、速度曲线、焦点策略、主体锚点和可行性分档
- AI / 玄幻 / 打斗运镜是否有 `motion_risk_notes`，并且风险已经在自然语言中被控制
- 闯入 / 揭示镜头是否已经被拆成预期、进入方向、进入速度、镜头反应和余波
- 每一镜是否把东西交给下一镜，而不是断在空中
- 镜头数量是否和总时长、素材模式匹配
- 有没有超过镜头预算，或者让 insert 抢走 `hero_frame`
- 代理镜头是否都有 `subject_anchor`，而不是只剩漂亮环境或物件
- `[时间线区]` 写成自然语言后，ledger 信息是否仍然保留
- `[时间线区]` 是否完全基于 `observable_payload` 渲染，而不是把 internal-only 字段直接外露
