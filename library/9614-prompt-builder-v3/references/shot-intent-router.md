# 分镜意图路由

## 用法说明

- 本文件是“用户意图 / 故事走向 -> 大体分镜配置”的 canonical source。
- 读取时机：`Prompt Brief` 初步成形后、`director-brief.md` 和 `shot-ledger.md` 之前。
- 目标是先判断这场戏要让观众经历什么，再决定景别比例、运镜家族、切镜密度、代理镜头边界和高潮位置。
- 本文件只做内部决策，不直接输出给用户；最终 prose 仍由 `shot-ledger.md` 和 `output-format.md` 编译。
- 不要把本文件当镜头百科。每个镜头选择都必须回到 `dominant_story_intent`、`story_motion` 和 `viewer_alignment`。

## 目录

- 核心原则：规定故事意图先于镜头词汇
- Story Intent Profile：提取场景类型、主意图、故事走向、观众站位和信息策略
- 意图与走向问题包：在内容骨架后追问分镜配置所需信息
- 镜头元素与故事意图：把景别、角度、焦段、运镜、剪辑节奏映射到观看任务
- 类型片分镜配置：按动作、追逐、文戏、感情、悬疑、喜剧、奇观、广告、纪录、音乐、情绪、特效、美食、运动分配倾向
- Shot Allocation Brief：把意图转成大体镜头预算和轻重关系
- 专业摄影提示：把故事事件转成角度、焦点、焦段、支撑方式、光学与运动策略建议
- 估算规则：按时长、素材模式和故事意图估算镜头数
- 与下游文件的关系：说明本文件如何影响 director、continuity、shot-ledger 和 output
- 快速自检：核对主意图、观众站位和分镜配置是否一致

## 核心原则

1. 先问“观众应该怎样进入这场戏”，再问“用什么镜头好看”。
2. 先锁 `dominant_story_intent`，再分配景别；不要从景别反推故事。
3. 同一条视频最多保留 `1` 个主意图和 `1-2` 个副意图；意图过多会导致镜头平均用力。
4. 前 `3` 个镜头优先完成 `where / who / what`，除非用户明确要迷失、主观惊悚或信息延迟。
5. 每个 `insert / cutaway / proxy` 都必须承担 `what changed / tactile proof / threat clue / transition cover / emotional echo` 之一。
6. 类型片预设只给分镜倾向，不替代用户故事；用户给出的情绪走向、权力变化和结尾画面优先。
7. `shot_allocation_hint` 是内部提示，不要求用户填写，也不得作为标签进入最终时间线。

## Story Intent Profile

在进入导演层之前，先从用户回答中提取以下字段：

| 字段 | 说明 | 常见取值 |
|------|------|----------|
| `scene_family` | 场景类型或混合类型 | `action_fight`、`chase_escape`、`dialogue_drama`、`romance_intimacy`、`suspense_horror`、`comedy`、`spectacle_epic`、`product_ad`、`documentary`、`music_dance`、`emotional_montage`、`transformation_vfx`、`craft_food_process`、`sports_competition` |
| `dominant_story_intent` | 这条视频最主要的观看任务 | `orient`、`align`、`escalate`、`reveal`、`shift_power`、`intensify_intimacy`、`withhold_threat`、`prove_value`、`show_process`、`sync_rhythm`、`release_afterglow`、`transform_state` |
| `secondary_intents` | 可保留的副任务 | 同上，最多 `2` 个 |
| `story_motion` | 故事走向 | `approach`、`withdrawal`、`collision`、`pursuit`、`power_reversal`、`secret_to_reveal`、`distance_to_closeness`、`closeness_to_distance`、`pressure_to_release`、`ordinary_to_strange`、`state_A_to_state_B`、`proof_to_desire` |
| `viewer_alignment` | 观众被放在谁的感知位置上 | `objective_witness`、`subjective_follow`、`intimate_access`、`threat_pov`、`brand_desire`、`evidence_observer`、`rhythm_partner` |
| `emotional_distance` | 观众与主体的距离 | `distant_scale`、`social`、`intimate`、`psychological`、`sensory` |
| `information_strategy` | 信息如何释放 | `frontload`、`delay`、`hide`、`misdirect`、`compare`、`compress`、`payoff` |
| `power_curve` | 权力或主动权变化 | `stable`、`rise`、`fall`、`exchange`、`reversal`、`collapse` |
| `shot_allocation_hint` | 大体分镜配置 | 见下文配置规则 |

## 意图与走向问题包

在 `内容骨架包` 之后、`叙事端点包` 之前，优先追加这一轮问题包。用户已经说明的信息直接回填，不重复确认。

```text
我先把这条片子按[已识别 scene_family]处理。下面这个问题包会决定分镜比例：是多给空间、人物反应、动作落点、信息隐藏，还是材质细节。

1. 观众这次更应该站在哪个位置：旁观全局、贴着主角、贴着对手 / 威胁、进入亲密距离、被产品吸引，还是跟着音乐节拍？
2. 故事从开头到结尾的走向更接近哪种：靠近、远离、反转、揭示、逃离、压迫升级、情绪释放、关系升温 / 降温、状态变形？
3. 中段最重要的一次变化是什么：信息出现、权力转移、动作落点、眼神变化、道具改变、空间打开，还是声音打断？
4. 观众最后应该记住结果、余波、悬念、关系温度、身体冲击、品牌卖点，还是一帧情绪画面？

我建议：[按题材给出一个强推荐组合]。你可以直接确认，也可以只改其中一两项。
```

如果用户要求快速生成，内部按 `scene_family` 默认补齐：

| 类型 | 推荐默认 |
|------|----------|
| 动作 / 打戏 | `objective_witness + power_reversal + shift_power + payoff` |
| 文戏 / 对白 | `intimate_access + secret_to_reveal + reveal + reaction` |
| 感情戏 | `intimate_access + distance_to_closeness 或 closeness_to_distance + intensify_intimacy + release_afterglow` |
| 悬疑 / 恐怖 | `subjective_follow 或 threat_pov + ordinary_to_strange + withhold_threat + delayed payoff` |
| 产品广告 | `brand_desire + proof_to_desire + prove_value + clean payoff` |
| 音乐 / 舞蹈 | `rhythm_partner + pressure_to_release + sync_rhythm + performance payoff` |

## 镜头元素与故事意图

### 景别

| 景别 | 主要故事意图 | 使用边界 |
|------|--------------|----------|
| `extreme wide / wide / establishing` | 建立 `where`、尺度、孤立感、路线、群体关系 | 动作、追逐、舞蹈、史诗场面必须定期回到 wide，防止地理丢失 |
| `long / full body` | 展示全身动作、舞蹈、打戏落点、喜剧肢体、人与环境比例 | 适合动作可读性，不适合承载细腻心理转折 |
| `medium / two shot` | 建立 `who`、关系距离、权力站位、对白张力 | 文戏、感情戏、喜剧和产品使用场景的主力景别 |
| `over-the-shoulder / dirty single` | 保留关系空间，同时靠近人物表情 | 对白、谈判、暧昧和冲突升级时使用；注意轴线和视线 |
| `medium close / close-up` | 显示判断、迟疑、受伤、心动、恐惧、反应 | 只能在观众已知道 `where / who` 后加密，否则会显碎 |
| `extreme close-up / insert` | 证明 `what changed`：手指、道具、按钮、伤痕、材质、线索 | 必须接回主动作线；不能只为漂亮细节存在 |
| `POV / reflection / proxy` | 改变观众站位、制造威胁、承接主体痕迹或记忆回声 | 人物主导内容里连续使用默认不超过 `2` 镜 |

### 角度

| 角度 | 主要故事意图 | 使用边界 |
|------|--------------|----------|
| `eye-level` | 平视、可信、观察、日常真实 | 默认安全角度；冲突不足时可能显平 |
| `low angle` | 主体压迫感、胜势、威胁、英雄化 | 打戏权力上升、产品 hero、史诗尺度可用 |
| `high angle` | 脆弱、被困、失势、被空间吞没 | 适合权力下降、恐惧、孤立和失败后状态 |
| `overhead` | 地理、秩序、棋盘感、宿命感 | 动作站位、追逐路线、仪式场面；不要滥用成装饰 |
| `dutch / canted` | 失衡、心理错位、世界规则松动 | 恐怖、惊悚、混乱打斗可少量使用；默认只在 pivot 附近出现 |
| `ground / object level` | 身体冲击、脚步、材质触感、低位威胁 | 打戏、追逐、产品和工艺过程可用 |

### 焦段与画面质感

| 焦段倾向 | 主要故事意图 | 使用边界 |
|----------|--------------|----------|
| `18-24mm` | 空间参与、压迫室内、近身临场、群体走位 | 容易边缘变形；人物美感和亲密戏慎用 |
| `28-40mm` | 人物与环境并重、自然跟拍、关系现场感 | 默认叙事焦段带，适合多数短片 |
| `40-50mm` | 人眼感、克制观察、文戏稳定性 | 适合写实、对白、纪实感 |
| `65-85mm` | 情绪隔离、背景压缩、亲密特写、产品 hero | 适合感情、心理、广告，但会削弱空间 |
| `100mm+ / macro` | 极致细节、材质证据、产品质感、威胁线索 | 只给最值钱的细节；避免把叙事切碎 |

### 运镜

| 运镜家族 | 主要故事意图 | 使用边界 |
|----------|--------------|----------|
| `locked-off` | 观察、等待、压迫、喜剧时机、仪式感 | 适合文戏、恐怖、喜剧和结尾余波 |
| `slow push-in` | 注意力收束、顿悟、情绪逼近、秘密浮现 | 适合 pivot 或 reaction，不要每镜都推 |
| `pull-out` | 抽离、关系降温、孤立、结尾释放 | 适合 `exit_image`，少加新信息 |
| `tracking / follow` | 陪伴、追逐、路线、人物带路 | 必须锁 `screen_direction` 和空间锚点 |
| `lateral / trucking` | 并行关系、走位、空间层次、舞蹈线条 | 适合关系戏、走廊、街道、舞台 |
| `handheld observe` | 临场、主观、失控、纪实 | 要有情绪或事件动机，不等于自动高级 |
| `arc / orbit` | 重要性、诱惑、旋涡、关系被包围 | 只在 hero 或关系转折使用 |
| `rack focus` | 注意力从一层转到另一层，建立线索与反应 | 前后景都必须有意义 |
| `whip pan / snap move` | 能量转场、动作承接、喜剧打点 | 需要物理动作或声音触发 |

### 剪辑节奏

| 节奏 | 主要故事意图 | 使用边界 |
|------|--------------|----------|
| `long hold` | 等待、观察、亲密、尴尬、恐怖预感 | 画面必须有持续可看的动作、声音或微反应 |
| `continuity coverage` | 清晰叙事、对白、动作可读性 | 默认策略；保护轴线、视线、动作尾势 |
| `accelerating cuts` | 压力升级、追逐、打斗、音乐 build | 需要定期回 wide 或 reaction 让观众重新定位 |
| `reaction cut` | 让事件变成心理后果 | 文戏、打戏、恐怖、喜剧都要保留反应余量 |
| `montage` | 压缩时间、建立情绪母题、表现记忆或过程 | 每镜要共享母题或声音桥，避免随机拼贴 |
| `jump cut / rupture` | 心理断裂、现代感、故意不连续 | 只在用户要破碎感、记忆感或社媒节奏时使用 |

## 专业摄影提示

`Shot Allocation Brief` 不直接决定最终术语数量，但必须为 `Cinematography Decision Profile` 提供跨维度提示：

| 故事变化 | `angle_strategy_hint` | `focus_strategy_hint` | `support_strategy_hint` | `optical_strategy_hint` |
|----------|-----------------------|-----------------------|-------------------------|-------------------------|
| 顿悟、发现、信息出现 | 眼平或轻微低机位，按权力变化调整 | 转焦、失焦转清晰或主体锁焦 | 轨道、稳定器或固定机位 | 缓慢推进、必要时急推变焦 |
| 权力上升或压迫增强 | 低机位、地面机位 | 主体锁焦、背景压缩 | 轨道、稳定器或受控手持 | 广角近景或长焦压缩 |
| 权力下降、脆弱或孤立 | 高机位、顶视或侧置构图 | 浅景深隔离或远景深焦 | 固定机位、摇臂或缓慢拉出 | 长焦隔离或空间拉开 |
| 威胁隐藏或延迟揭示 | 眼平、偏置构图、遮挡角度 | 深焦、分裂焦镜或缓慢转焦 | 固定机位或极慢移动 | 长焦压缩、负空间或遮挡揭示 |
| 亲密升级或关系试探 | OTS、Dirty Single、眼平近距离 | 浅景深、眼神锁焦、前后景转焦 | 固定机位、轨道或稳定器 | 65-85mm、轻微推进 |
| 动作、追逐或节拍同步 | 全身、低位、侧向或主观角度 | 主体追焦、双主体锁定 | 稳定器、手持、轨道、摇臂或无人机 | 速度变化、甩镜、长焦压缩或慢动作强调 |
| 产品、材质或步骤证明 | 顶视、平视 hero、微距角度 | 微距锁焦、转焦或深焦步骤展示 | 固定机位、微距滑轨或转台 | 微距、长焦压缩、受控变焦 |
| 结尾余波或关系降温 | 眼平、远景、高机位或侧置构图 | 稳定锁焦或逐渐放开景深 | 固定机位、轨道或摇臂 | 拉出、长停留或远景收束 |

- 这些字段只提供意图提示；最终组合、显式术语和兼容性由 `cinematography-decision-profile.md` 决定。
- 同一镜头可以同时采用景别、角度、焦段、焦点和运动等多个维度的专业术语，不按数量裁剪。
- 用户没有主动提到运镜时，也要根据故事变化生成这些提示。

## 类型片分镜配置

### 1. 动作打戏 / 武术对打

- 核心意图：让观众看清地理、力量轨迹、权力交换和动作后效。
- 走向问题：谁先占优，谁被反制，哪一下改变胜负，伤势表现要到什么尺度，动作后人物变成什么状态。
- 推荐推进：`geography -> wind-up -> exchange -> reversal -> impact/reaction -> finish -> aftermath`。
- 分镜配置：`wide/full body` 至少 `2` 镜；`medium` 承担攻防交换；`close/reaction` 给判断、发力、失衡或伤势反应；`insert` 只给关键道具、落点、伤势证据或环境反制。
- 运镜倾向：清晰动作优先用 `tracking / stabilized follow / lateral`；混乱或贴身感只在局部加 `handheld`；慢动作只给一处 hero 落点。
- 风险：碎剪掩盖逻辑、每一下都当高潮、只写冲击没有战术变化。
- 如果用户要求明显伤、重伤或强烈战损，读取 `fighting-scenes.md` 决定伤势表现强度和动作后果。

### 2. 追逐 / 逃亡

- 核心意图：让观众始终知道谁在追、谁在逃、距离怎么变化。
- 走向问题：路线是逼近、甩开、绕行、堵截，还是误入危险空间。
- 推荐推进：`route establish -> pursuit lock -> obstacle -> near catch -> escape/reversal -> after-breath`。
- 分镜配置：`wide` 建路线，`tracking/follow` 给速度，`insert` 给脚步、车轮、门把、信号灯，`reaction` 给体力和恐惧。
- 运镜倾向：`follow + lateral + whip pan` 可组合，但每 `2-3` 个短镜要回到空间锚点。
- 风险：只写速度，缺少距离变化和路线压力。

### 3. 文戏 / 对白 / 谈判

- 核心意图：让观众读懂关系、潜台词、谁掌握主动权。
- 走向问题：这场话从试探到坦白、从控制到失控，还是从误会到沉默。
- 推荐推进：`relationship geography -> exchange -> pressure line -> reaction -> decision/withheld answer -> exit beat`。
- 分镜配置：先用 `two shot / medium` 定关系，再用 `OTS / single` 分配话语权；关键台词后给 `reaction close-up`，道具 insert 只在改变局势时使用。
- 运镜倾向：默认 `locked-off / subtle push-in`；情绪升高时可轻微手持；不要把普通对白切成无意义快剪。
- 风险：只有来回近景，没有空间、倾听和沉默。

### 4. 感情戏 / 亲密关系

- 核心意图：让观众感到距离变化、触碰边界、情绪许可或退缩。
- 走向问题：关系是靠近、错过、确认、试探、和解，还是降温。
- 推荐推进：`shared space -> hesitation -> tactile detail -> gaze/reaction -> closeness shift -> afterglow/absence`。
- 分镜配置：`two shot` 负责距离，`medium close / close-up` 负责眼神和呼吸，`insert` 负责手指、衣料、杯沿、门缝等触感证据，`wide` 可在结尾给关系被空间包住或拉开。
- 运镜倾向：`locked-off / slow lateral / slow push-in / pull-out`；焦段默认 `40-85mm`。
- 风险：过早给极近特写、亲密动作没有行为触发、结尾继续加新信息。

### 5. 悬疑 / 惊悚 / 恐怖

- 核心意图：控制观众知道什么、看不到什么、什么时候意识到不对。
- 走向问题：威胁来自画外、空间深处、主体心理、道具变化，还是声音先行。
- 推荐推进：`normal space -> wrong detail -> withheld look -> pressure hold -> partial reveal -> reaction/escape -> unresolved trace`。
- 分镜配置：`wide/negative space` 给未知区域，`POV` 给主观感知，`insert` 给线索，`close-up` 给反应，威胁 reveal 不要太早。
- 运镜倾向：`locked-off` 制造等待，`slow push-in` 或 `creeping move` 制造逼近；`dutch` 只在世界失衡时使用。
- 风险：只堆黑暗和怪物名，缺少信息隐藏、声音触发和反应镜。

### 6. 喜剧 / 荒诞

- 核心意图：让观众看懂 setup、误差、punchline 和反应。
- 走向问题：笑点来自动作失败、信息差、反差揭示、尴尬停顿，还是旁人反应。
- 推荐推进：`clear setup -> behavior mismatch -> hold/reveal -> reaction -> topper/exit`。
- 分镜配置：优先保留 `wide / medium` 看清肢体和空间；`close-up` 只给反应或 punchline；`cutaway` 可做讽刺、反差或隐藏剪辑。
- 运镜倾向：`locked-off` 和干净构图常比炫动更有笑点；`snap zoom / whip pan` 只给明确打点。
- 风险：切得太快抢走笑点，或者近景太多导致观众看不到动作误差。

### 7. 史诗 / 奇观 / 战争 / 灾难

- 核心意图：让观众感到尺度、秩序崩塌、个体与大环境的关系。
- 走向问题：主角被空间吞没、穿过灾难、见证奇观，还是在混乱里做决定。
- 推荐推进：`scale establish -> human anchor -> threat expansion -> decision/action -> spectacle payoff -> quiet aftermath`。
- 分镜配置：`wide / extreme wide` 给尺度，`medium` 锚定人物，`insert` 给具体危险或道具，`close-up` 只在决定或失去时使用。
- 运镜倾向：`crane / lateral / stabilized follow / locked scale`；避免每镜都宏大，必须有人的锚点。
- 风险：只有大场面，没有人物选择和空间因果。

### 8. 产品广告 / 品牌短片

- 核心意图：把卖点变成可见证据，再变成欲望或信任。
- 走向问题：先卖外观、材质、功能、使用场景、身份气质，还是结果利益。
- 推荐推进：`hero reveal -> proof detail -> use context -> tactile confirmation -> clean payoff`。
- 分镜配置：`hero shot` 保护主记忆，`macro/detail` 给材质和功能证据，`use shot` 给真实场景，`lifestyle / human moment` 给情感连接。
- 运镜倾向：`locked / controlled push / macro slide / clean orbit`；焦段可在 `50-100mm+` 内收敛。
- 风险：细节太多导致卖点模糊，风格压过产品可读性。

### 9. 纪录 / 纪实 / 采访

- 核心意图：让观众相信人物、地点和证据之间的关系。
- 走向问题：是观察一个真实过程、证明一个说法、陪伴一个人，还是拼出一段记忆。
- 推荐推进：`place/person establish -> observed action -> evidence b-roll -> reaction/detail -> meaning beat -> natural exit`。
- 分镜配置：`wide` 给地点和行动环境，`medium` 给人物可信度，`b-roll / cutaway` 给证据、语境和转场，`close-up` 给真实反应或手部动作。
- 运镜倾向：`handheld observe / locked interview / gentle follow`；声音桥和环境声很重要。
- 风险：B-roll 只填空，没有证据功能；过度广告化损害纪实可信度。

### 10. 音乐 / 舞蹈 / 表演

- 核心意图：让镜头跟身体、节拍和表演能量协作。
- 走向问题：观众要看完整编舞、艺人魅力、情绪叙事，还是节奏蒙太奇。
- 推荐推进：`rhythm establish -> full body phrase -> detail accent -> formation/solo shift -> chorus payoff -> breath/pose exit`。
- 分镜配置：舞蹈至少保留 `wide/full body` 展示动作完整性；`medium/close` 只强调手势、表情或节拍重音；音乐视频可用 montage，但必须对齐段落和 sync point。
- 运镜倾向：`lateral / tracking / crane / handheld rhythm`；镜头运动速度要匹配音乐强弱。
- 风险：过度特写切掉身体线条，随机快剪破坏编舞。

### 11. 情绪蒙太奇 / 回忆 / 生活流

- 核心意图：用母题和节奏让观众感到时间、记忆和情绪变化。
- 走向问题：情绪是积累、闪回、释怀、怀念、失落，还是循环回到开头。
- 推荐推进：`anchor image -> motif repetition -> contrast detail -> emotional turn -> echo -> restrained exit`。
- 分镜配置：`wide/medium` 给生活空间，`insert/proxy` 给记忆母题，`close/reaction` 给情绪确认；镜头之间要共享动作、声音、颜色或物件。
- 运镜倾向：`locked / slow lateral / subtle handheld / pull-out`；默认 `meditative` 或 `balanced`。
- 风险：变成随机漂亮镜头，缺少母题和转折。

### 12. 创意特效 / 变身 / 奇幻

- 核心意图：让状态变化清楚可信，奇观服务前后差异。
- 走向问题：变化由什么触发，变化过程最关键的边界在哪里，完成态有什么新规则。
- 推荐推进：`state A -> trigger -> transformation boundary -> reveal -> stabilized payoff -> consequence`。
- 分镜配置：`medium/wide` 先锁主体和空间，`insert` 给变化边界，`close` 给身体或材质反应，`payoff` 给完成态。
- 运镜倾向：变化中可用 `push-in / orbit / rack focus / controlled handheld`，完成态需要稳定镜头确认。
- 风险：只写炫技，没有触发、状态对比和完成后后果。

### 13. 美食 / 工艺 / 流程

- 核心意图：让观众看见步骤、触感、质地和结果价值。
- 走向问题：重点是制作过程、材料质感、手艺可信度、成品诱惑，还是仪式感。
- 推荐推进：`material establish -> hand action -> texture proof -> process change -> hero result -> sensory exit`。
- 分镜配置：`medium` 给手与工具关系，`macro/insert` 给质感证据，`top shot` 给步骤秩序，`hero close` 给成品。
- 运镜倾向：`locked / macro slide / top-down / slow push`；声音可用切、搅、烤、倒、碰撞做桥。
- 风险：只有成品漂亮，没有过程变化证据。

### 14. 运动 / 竞技

- 核心意图：让观众理解目标、压力、身体极限和胜负瞬间。
- 走向问题：重点是突破、失误、逆转、对抗、团队协作，还是最后一击。
- 推荐推进：`field establish -> preparation -> effort build -> decisive action -> reaction -> result/after-breath`。
- 分镜配置：`wide` 给场地规则，`tracking` 给速度，`close` 给呼吸、汗、视线，`insert` 给鞋、球、器械、计时器。
- 运镜倾向：`follow / lateral / long lens compression / slow motion accent`。
- 风险：只有运动姿态，没有目标和结果。

## Shot Allocation Brief

在进入 `director-brief.md` 之前，内部生成以下摘要：

```text
scene_family:
dominant_story_intent:
secondary_intents:
story_motion:
viewer_alignment:
emotional_distance:
information_strategy:
power_curve:
shot_count_hint:
wide_medium_close_ratio:
insert_proxy_budget:
movement_family_hint:
lens_band_hint:
angle_strategy_hint:
focus_strategy_hint:
support_strategy_hint:
optical_strategy_hint:
terminology_visibility: dynamic_explicit
first_three_jobs:
pivot_job:
payoff_job:
exit_job:
continuity_risks:
avoid_shots:
```

### 估算规则

- `orient / scale / chase / action / dance / spectacle`：提高 `wide/full body` 比例，定期回到空间锚点。
- `align / dialogue / romance / psychological`：提高 `medium / OTS / close reaction` 比例，保留倾听、停顿和微反应。
- `withhold_threat / suspense`：保留 `negative space / POV / insert clue`，控制 reveal 时机。
- `prove_value / craft / product`：提高 `macro/detail / use context / hero shot` 比例，但 `hero shot` 只能有一个主峰。
- `sync_rhythm / montage`：可提高短镜比例，但必须共享节拍、动作方向、颜色母题或声音桥。
- `release_afterglow`：结尾镜头默认减速、减信息、减运动，避免抢走 `hero_frame`。

## 与下游文件的关系

- `director-brief.md` 消费 `dominant_story_intent`、`story_motion`、`viewer_alignment`、`power_curve`，把它们转成 `hook / setup / build / pivot / payoff / exit_image`。
- `continuity-editing.md` 消费 `viewer_alignment`、`information_strategy` 和 `movement_family_hint`，锁轴线、视线、视觉重心、声音桥与代理镜头上限。
- `cinematography-decision-profile.md` 消费景别、角度、焦段、焦点、支撑、光学与运动提示，为每镜构建完整专业摄影决策。
- `aesthetic-engine.md` 消费 `emotional_distance` 和 `dominant_story_intent`，决定美感主轴和母题曲线。
- `shot-ledger.md` 消费 `Shot Allocation Brief`，把每镜分配成具体 `purpose`、`framing`、`movement_logic` 和 `observable_payload`。
- `cinematography-style-library.md` 只负责标准术语和表达示例，不覆盖本文件的意图决策。

## 快速自检

- 是否已经知道观众被放在谁的感知位置上。
- 是否已经知道故事从哪里走向哪里，而不是只有题材名。
- 是否已经把主意图压到 `1` 个，副意图不超过 `2` 个。
- 分镜比例是否能服务主意图，而不是平均分配景别。
- 前 `3` 个镜头是否能回答 `where / who / what`，或已明确选择信息延迟。
- `insert / proxy / cutaway` 是否都有具体故事职责。
- `pivot` 是否真的改变信息、情绪、空间关系或权力关系。
- 是否已经为角度、焦点、焦段、支撑方式、光学和运动提供故事驱动的提示。
- `exit_image` 是否承担余波或收束，而不是继续抢高潮。
