# Director Brief 架构

## 用法说明

- 本文件是“先把用户需求压成导演可执行 brief”的 canonical source
- 任何需要多镜头、情绪推进、节奏变化或更高完成度的 Seedance 提示词，都应先过这一层
- 它是内部工作层，不直接原样输出给用户
- `hook`、`setup`、`pivot`、`payoff / hero_frame`、`exit_image`、`where / who / what`、`presence_strategy` 都属于导演层锚点，不得直接进入最终用户可见时间线
- 内容模板由 `templates.md` 选择；本文件不再重复承载类型模板本身
- 意图与分镜比例由 `shot-intent-router.md` 提供；本文件负责把它们压成六拍结构

## 核心目标

- 在堆镜头术语前，先锁定“观众先看到什么、接着理解什么、最后记住什么”
- 在分配六拍之前，先消费 `Story Intent Profile` 与 `Shot Allocation Brief`
- 先让前 3 个镜头合起来回答 `where / who / what`
- 先决定开场画面、`hero_frame` 和结尾画面，再决定镜头数量和镜头动作

## 六拍结构

| 字段 | 作用 | 必须回答的问题 |
|------|------|----------------|
| `hook` | 第一眼抓住观众 | 为什么第一秒值得继续看 |
| `setup` | 建立主体与空间 | 现在是谁，在什么地方，要做什么 |
| `build` | 提升动作或情绪密度 | 哪个变化让内容开始往前走 |
| `pivot` | 明确转折 | 哪个瞬间改变了观看重点 |
| `payoff / hero_frame` | 给出最有价值的画面兑现 | 用户最想看到的“值回票价”镜头是什么 |
| `exit_image` | 留下最后记忆点 | 观众关掉视频前最后记住哪一帧 |

## 15 秒节奏桶

- `0-2s`：`hook`
- `2-5s`：`setup`
- `5-9s`：`build`，`pivot` 通常埋在这个阶段
- `9-12s`：`payoff / hero_frame`
- `12-15s`：`exit_image`
- 不要把 `hook`、`payoff / hero_frame` 和 `exit_image` 全塞进最后 `5` 秒
- 如果 15 秒里出现 reveal、对白或信息揭示，它们会直接占掉 beat budget，不能再额外补一个同权重记忆点

## 必锁叙事锚点

- `opening_image`：开场具体画面，不要只写主题词
- `hero_frame`：整条视频最值回票价的一拍，最好在 `9-12s` 之间落地
- `exit_image`：结尾具体画面，最好与开场形成呼应、升级或反差
- `main_tension`：这段视频真正的吸引力来源，是动作、情绪、材质还是信息揭示
- `dominant_story_intent`：这段视频最主要的观看任务，如建立地理、贴近人物、隐藏威胁、权力反转、证明卖点或同步节奏
- `story_motion`：故事从开头到结尾的运动方向，如靠近、远离、反转、揭示、逃离、释放或状态变化
- `viewer_alignment`：观众站位，如旁观全局、贴近主体、威胁视角、亲密进入、品牌欲望或节拍伙伴
- `power_curve`：主动权如何变化，尤其用于动作、文戏、感情、谈判和竞技
- `behavior_trigger`：人物动作被什么可见事件、声音、道具或关系变化触发
- `experience_state`：人物正在经历什么当下处境，避免只剩摆姿势
- `action_line`：主体主要朝哪个方向移动或推进
- `mood_curve`：整体情绪是平稳、渐进、骤变还是收束
- `subject_priority`：人、产品、动作、环境，谁是第一视觉锚点
- `presence_strategy`：主体主要通过直拍、代理镜头，还是空间见证来在场
- 审美主轴、母题、texture 与风险改由 `aesthetic-engine.md` 锁定

## `presence_strategy`

| 取值 | 说明 | 适合情况 |
|------|------|----------|
| `onscreen-led` | 主体大多数时间直接在画面里，代理镜头只做点缀 | 产品、动作、强 subject lock、人物存在感必须持续压场 |
| `proxy-balanced` | 允许部分镜头不直接拍主体，但这些镜头必须服务主体状态、动作残留或情绪线 | `text-only`、`15 秒`、人物情绪片、日系微电影、想要环境感但主体仍是第一锚点 |
| `environment-witness` | 主体可短暂退到次级位置，由空间或物件做情绪见证，但不能脱离主线 | 空间记忆、城市情绪、人物轻介入、环境感明确高于一般人物片 |

- 人物主导内容默认优先在 `onscreen-led` 与 `proxy-balanced` 之间选择。
- 当用户明确要环境感、留白、轨道、走廊、反光、风、居民区小巷这类空间母题时，不要把代理镜头自动视作主体丢失；先判断是否应该升到 `proxy-balanced`。
- `environment-witness` 不是“随便多写空镜”，而是允许空间短暂接管画面，但最终仍然替主体记情绪账。

## brief 稀疏时的默认补全

- 当用户只给高层题材、不足以支撑完整导演决策时，内部默认补齐：
  - `main_tension`
  - `dominant_story_intent`
  - `story_motion`
  - `viewer_alignment`
  - `power_curve`
  - `behavior_trigger`
  - `experience_state`
  - `action_line`
  - `mood_curve`
  - `subject_priority`
  - `presence_strategy`
  - `hero_frame`
  - `exit_image`
- 类型推进骨架由 `templates.md` 提供，本文件只负责把它们编译成导演层锚点
- 分镜配置倾向由 `shot-intent-router.md` 提供，本文件只负责把它们落到 `hook / setup / build / pivot / payoff / exit_image`

### `presence_strategy` 默认补全

- 人物主导、`text-only`、`15 秒` 情绪短片：默认 `proxy-balanced`
- 强 hook 社媒、动作、产品、需要主体持续压场：默认 `onscreen-led`
- 空间记忆、环境强见证、人物轻介入：默认 `environment-witness`

## 生成规则

- 如果用户已经给了完整 prompt，先从现有描述里反推六拍结构，再只补最关键缺口
- 如果用户说“给我完整版”，不要再把六拍结构显式讲给用户听；内部整理后直接出成品
- `payoff / hero_frame` 不能和 `hook` 完全重复，除非用户明确要 loop 式结构
- `exit_image` 默认应比 `hero_frame` 更克制，不要在最后 `0.5-3.0s` 继续加新信息
- `hook`、`setup`、`pivot`、`payoff / hero_frame`、`exit_image`、`where / who / what`、`presence_strategy` 只能指导镜头排序、时值分配和轻重控制，不能作为解释腔写进 `[时间线区]`
- `hero_frame` 的审美实现方式由 `aesthetic-engine.md` 补齐；本文件只定义它的叙事地位
- 人物主导内容中，主要动作必须能追溯到 `behavior_trigger` 或 `experience_state`；如果只剩“抬头、回头、走路、微笑”这类动作表面，应回到 `human-action-authenticity.md` 重建行为动机

## 快速自检

- 前 3 个镜头合起来是否回答了 `where / who / what`
- 六拍结构是否继承了 `dominant_story_intent`、`story_motion` 和 `viewer_alignment`
- 人物动作是否因为某个事件、声音、道具、视线或关系变化自然发生
- `pivot` 是否真的改变了信息、情绪或空间关系
- `hero_frame` 是否是整条视频最有价值的镜头
- `hero_frame` 和 `exit_image` 是否被明确区分，没有互相抢戏
- `exit_image` 是否让整条视频在情绪上真正落地
- `presence_strategy` 是否真的匹配 `subject_priority`，而不是一边说“主体还是人”一边把主体切没
- 用户最终看到的是否是镜头结果，而不是导演层术语本身
