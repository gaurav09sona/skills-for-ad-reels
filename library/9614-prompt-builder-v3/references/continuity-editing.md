# 连续性与剪辑规则

## 用法说明

- 本文件是“切镜为什么成立、镜头为什么接得住”的 canonical source
- 当你需要保证逻辑连贯、动作不乱、情绪不断线时，优先读取本文件
- 它和 `director-brief.md` 配合使用：前者锁叙事，本文锁承接与视觉层级
- 它消费 `shot-intent-router.md` 的 `viewer_alignment`、`information_strategy`、`movement_family_hint` 和 `wide_medium_close_ratio`
- `Aesthetic Brief` 会继续消费本文件中的 `subject_scale`、`depth_strategy`、`negative_space_policy` 和 `environment_role`

## Continuity Locks

| 锁点 | 要锁什么 | 为什么重要 |
|------|----------|------------|
| `axis_of_action` | 180 度轴线与拍摄侧 | 避免人物关系和空间方向突然翻转 |
| `screen_direction` | 主体的左右移动方向 | 保证观众持续理解位移方向 |
| `eyeline_target` | 主体在看谁/看哪里 | 保证对视、观察和反应镜成立 |
| `action_vector` | 核心动作的发力方向和收尾姿态 | 让 match on action 有落点 |
| `spatial_anchor` | 门、窗、桌、走廊、吧台、舞台等地理锚点 | 防止镜头越切越失去空间感 |
| `light_weather` | 光线方向、天气状态、时间段 | 防止短片里世界规则跳变 |
| `prop_state` | 关键道具是否被拿起、打开、放下、耗尽 | 避免镜头间穿帮 |
| `sound_bridge` | 用什么声音跨镜衔接 | 帮助压缩时间、转场和情绪延续 |

## Visual Hierarchy Locks

在 `Continuity Locks` 之后、`Shot Ledger` 之前，必须再锁一层视觉层级：

| 锁点 | 要锁什么 | 为什么重要 |
|------|----------|------------|
| `primary_visual_anchor` | 这一条片子最先抓人的视觉锚点 | 防止所有镜头都很努力但没有主次 |
| `hero_frame_protection` | 已在 `director-brief.md` 锁定的 `hero_frame` 该如何被保护 | 避免 `hero_frame` 在 framing、eye trace 或密度里被稀释 |
| `subject_scale` | 主体是被放大、并行观察、侧置还是被空间吞没 | 决定人物和环境的比例关系 |
| `lens_band` | 主焦段带是 `28-40`、`40-50` 还是 `65-85` | 防止 15 秒里无理由跳很多焦段 |
| `movement_family` | 主运镜家族是 `locked`、`follow`、`lateral`、`push-in`、`handheld observe` 之一 | 保持摄影机运动逻辑连续，允许有叙事理由的阶段变化 |
| `angle_family` | 主角度倾向与允许变化，如眼平、低机位、高机位、顶视或地面机位 | 让角度变化与权力、空间或信息变化同步 |
| `focus_family` | 主焦点策略与允许变化，如浅景深、深焦、主体锁焦或转焦 | 防止焦点语言随机漂移，同时允许关键揭示改变焦点层级 |
| `support_family` | 固定机位、手持、稳定器、轨道、摇臂或无人机等支撑体系 | 防止同一运动阶段出现物理上冲突的摄影机状态 |
| `technique_compatibility_boundary` | 哪些技术可以同阶段组合，哪些需要明确分阶段 | 允许丰富摄影语言，同时保护空间、焦点、运动和时间可行性 |
| `depth_strategy` | 主要靠前景遮挡、背景压缩、深焦空间还是单层隔离 | 决定画面层次怎么成立 |
| `negative_space_policy` | 留白和空白空间怎样帮助情绪，而不是只当“文艺感” | 防止情绪词和构图关系脱节 |
| `eye_trace_path` | 观众的眼睛从哪一个区域被带到哪一个区域 | 保证快切和短 beat 仍然顺滑 |
| `reveal_timing` | 关键信息何时进入画面，以及进入前观众先看到什么 | 复刻参考镜头时，防止直接把高潮画面提前写出 |
| `intrusion_reveal_path` | 闯入或揭示镜头的预期主体、进入方向、进入层级、速度和镜头反应 | 防止只写“突然出现”，却没有视觉路径和情绪后果 |
| `environment_role` | 环境镜头承担 `frame/reveal`、`scale`、`texture`、`transition cover` 中哪一种职责 | 防止环境写得漂亮却没功能 |
| `proxy_shot_policy` | 允许哪些代理镜头、连续上限是多少、多久必须回到主体一次 | 防止“不是每镜拍人”滑成主体丢失 |

## 意图路由输入

在锁定 `Visual Hierarchy Locks` 前，先读取 `shot-intent-router.md` 的内部摘要：

| 输入 | 对连续性的影响 |
|------|----------------|
| `viewer_alignment = objective_witness` | 优先保护 geography、wide / full body 和稳定轴线 |
| `viewer_alignment = subjective_follow` | 允许更强跟随、POV 和声音桥，但必须保留可读空间锚点 |
| `viewer_alignment = intimate_access` | 提高 eye trace、reaction 和微动作承接优先级 |
| `viewer_alignment = threat_pov` | 允许隐藏威胁与负空间，但 reveal 时机必须被锁住 |
| `viewer_alignment = brand_desire` | 保护 hero shot、材质细节和产品方向一致性 |
| `viewer_alignment = rhythm_partner` | 切镜优先服务节拍点，同时保留动作完整性 |
| `information_strategy = delay / hide / misdirect` | 不提前暴露 payoff，使用遮挡、负空间、声音和局部 insert 控制信息 |
| `information_strategy = prove / compare` | insert 与 cutaway 必须承担证据职责 |
| `movement_family_hint` | 限制主运镜家族，防止 15 秒内术语漂移 |
| `angle_strategy_hint / focus_strategy_hint` | 让角度和焦点变化跟随权力、揭示、亲密或情绪任务 |
| `support_strategy_hint / optical_strategy_hint` | 为支撑方式和光学手法提供故事驱动的候选范围 |

## Eye Trace 与视觉重心规则

- 切镜时不只要接住动作、视线和空间，也要接住主要信息落点的位置与屏幕重量
- 上一镜结束时，观众的眼睛落在哪个区域，下一镜的主要信息默认优先出现在相邻区域
- 如果下一镜的 focal point 需要大跳跃，就必须给足 `hold`、`visual_reset` 或明确的冲击意图
- 对短镜尤其重要：shot 很短时，眼睛重定位的成本会直接吞掉画面的可读性
- 默认优先保护这些重心线索：`brighter`、`larger`、`in-focus`、`moving`、`eyes`

## 切镜许可规则

- 每次切镜至少满足以下三者之一：
  - `new information`
  - `new emotion`
  - `new spatial relationship`
- 如果下一镜只是在重复上一镜的信息，就不该切
- 同一镜头内还能持续递进时，优先保留连续性

## 常用承接方式

### Match on Action

- 适合：走路、转身、起跳、挥手、拿取、击打、开门
- 规则：下一镜必须承接上一镜的动作尾势，而不是从新动作重新开始

### Eyeline Match

- 适合：看向某人、看向物体、看向窗外、看向镜中倒影
- 规则：先建立目光发出，再建立目光落点，必要时用 reaction shot 回来

### Eye Trace Match / Focal Weight Match

- 适合：高密度 montage、15 秒短片、快速信息交接、前后景转换
- 规则：切镜前后要尽量保持 focal point 的位置连续，或者用明显的视觉 reset 解释跳跃
- 规则：如果上一镜的视觉重心在 frame right，下一镜的重要信息默认不要突然躲到 frame left 的边角

### Reference Shot Match

- 适合：用户提供电影片段、导演镜头、经典运镜或参考视频
- 规则：先用 `reference-shot-deconstruction.md` 锁定 `camera_start / movement_logic / reveal_timing / camera_end`
- 规则：参考镜头的运动逻辑必须服务当前角色、空间和事件，不直接复制原片内容
- 规则：如果参考镜头的关键信息需要延迟揭示，时间线前段不要提前写出主信息

### Intrusion / Reveal Match

- 适合：突然闯入、下方站起、侧方冲入、背景浮现、反差揭示、威胁登场和强 hook reveal
- 规则：先读取 `intrusion-reveal-shots.md`，锁定 `pre_reveal_expectation / entry_vector / reveal_timing / entry_speed / camera_response`
- 规则：闯入前的视觉重心要把观众带到错误或不完整的信息上，闯入时再把焦点转向关键信息
- 规则：闯入方向必须和空间锚点相容，例如门口、画框边缘、道路方向、背景深处、镜面位置或画外声音来源
- 规则：闯入后必须给身体反应、空间后果、声音残留或最终构图，避免动作发生后立刻断开

### Reaction Shot

- 适合：动作完成、信息揭示、情绪转折、关系变化
- 规则：关键事件后如果观众需要感受人物心理，就给反应镜，而不是只给事件本身

### Insert / Detail Shot

- 适合：材质、手部动作、按钮、门铃、页面翻动、脚步、汗珠、反光
- 规则：detail shot 必须服务于前后镜头，不是孤立炫技
- 规则：如果 detail shot 不承担 `what changed`、`texture` 或 `transition cover` 之一，就不该存在

### Cutaway

- 适合：压缩时间、补空间、隐藏跳切、转换节奏
- 规则：cutaway 应该回到主动作线，而不是把主线切丢
- 规则：人物主导内容里，cutaway 默认应带主体痕迹、动作后效、声音桥或空间后果；如果只是漂亮环境，就不该保留

## 代理镜头与主体锚定规则

`proxy_shot_policy` 用来回答：哪些非主体直拍镜头是高级的，哪些只是空转 atmosphere。

### 合法代理镜头职责

- `subject trace`：脚步、影子、挂件、裙摆、书包、刚被碰过的物件、刚离开的座位
- `tactile continuation`：手指划过栏杆、衣角擦过门框、身体经过后留下的轻微物理反馈
- `spatial witness`：人物刚经过或即将进入的街口、轨道、走廊、楼梯口、站台
- `reflection echo`：镜中、玻璃、水面里的主体或主体残像
- `transition cover`：电车、车流、栏杆、前景遮挡、门框、风吹草叶等承接上一镜动作与下一镜进入点

### 默认约束

- 人物主导内容中，前 `3` 个镜头仍应先完成 `where / who / what` 的建立，再放开更自由的代理镜头。
- `text-only`、`15 秒`、人物情绪短片如果采用 `proxy-balanced`，连续非主体直拍镜头默认不超过 `2` 个。
- 每串代理镜头里至少一个应带显性的主体痕迹：脚步、影子、反射、碰触、挂件、来路、画外声音桥或刚发生过的动作残留。
- 如果代理镜头既接不住 `action_line`，也接不住 `sound_bridge`、`spatial_anchor`、`eyeline` 之一，就说明它只是漂亮而无职能。

### Sound Bridge / J-cut / L-cut

- 适合：跨空间、跨镜头、跨时间的柔性转场
- 规则：门铃、脚步、翻页、呼吸、风声、冰柜开门、电流声都可以做桥，不必每次都靠视觉硬切

## 镜头职能分工

| 镜头类型 | 主要回答的问题 | 常见用途 |
|----------|----------------|----------|
| `establishing / wide` | where | 建立空间、方位和关系 |
| `medium / observe` | who | 建立主体状态、动作与关系 |
| `close-up / reaction` | why or feel | 强化情绪、判断、决心、疲态 |
| `insert / detail` | what changed | 提示信息变化、质感和动作证据 |
| `cutaway` | what continues around the action | 做时间压缩、氛围支撑、隐藏接缝 |
| `payoff shot` | what matters most | 给整条视频最核心的价值镜头 |

## 景别与情绪映射

- `wide` 负责 `where`
- `medium` 负责 `who`
- `close-up` 负责 `why / feel`
- `insert` 负责 `what changed`
- 如果一条 prompt 只有 close-up，没有 `where` 和 `who` 的建立，观众会觉得碎
- 如果一条 prompt 的视觉重心每镜都在换位置、换比例、换焦段带，观众会觉得贵但散

## 破轴规则

- 默认不要破轴
- 只有在以下情况才允许：
  - 先给出明显再建立镜
  - 用中性轴上镜头过渡
  - 用户明确要眩晕、迷失或主观失控效果
- 即便要破轴，也应让 `sound_bridge` 或 `action_vector` 继续保持可读

## 快速自检

- 左右方向有没有突然翻面
- 视线是不是有发出、有落点、有反应
- 关键动作有没有真正被下一镜接住
- 主要视觉重心有没有被顺着带过去，而不是每一镜都让观众重新找
- 参考镜头是否只借了镜头逻辑，没有把原片场面和用户故事混成一团
- 闯入或揭示镜头是否有预期建立、进入方向、进入速度、镜头反应和余波承接
- `lens_band` 和 `movement_family` 有没有被控制住，而不是一路漂移
- `angle_family`、`focus_family`、`support_family` 和 `technique_compatibility_boundary` 是否已经锁定
- cutaway 和 insert 有没有回到主线
- 代理镜头有没有超过 `proxy_shot_policy`，或者已经看不出主体痕迹
- 声音是否在帮助转场，而不是只当背景填空
