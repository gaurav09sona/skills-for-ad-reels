# 镜头意图模板库

## 用法说明

- 本文件只提供“不同内容类型该怎么组织镜头意图”的骨架
- 它不再重复定义 `hero_frame`、公开输出结构、全局节拍时序或输出 prose 规则
- 使用顺序是：先定 `Prompt Brief`，再选模板，再补 `Director Brief`、`Aesthetic Brief`，最后填 `Shot Ledger`

## 目录

- 每个模板都必须回答：规定模板选型时要解决的问题
- 模板1：情绪 / 人物短片
- 模板2：竖屏社媒 / 时尚人物
- 模板3：产品广告
- 模板4：动作场面
- 模板5：风景 / 空间情绪
- 其他模板的默认继承
- 模板6：创意特效 / 变身
- 模板7：文戏 / 对白 / 谈判
- 模板8：感情戏 / 亲密关系
- 模板9：悬疑 / 惊悚 / 恐怖
- 模板10：喜剧 / 荒诞
- 模板11：纪录 / 纪实 / 采访
- 模板12：音乐 / 舞蹈 / 表演
- 模板13：史诗 / 奇观 / 灾难
- 模板14：美食 / 工艺 / 流程
- 模板15：运动 / 竞技
- 选型规则：根据内容类型选择模板并进入下游 brief

## 每个模板都必须回答

- 这类片子常见的推进骨架是什么
- 这类片子常见的 cut trigger 是什么
- 这类片子适合什么 `density_profile`
- 这类片子靠什么好看
- 这类片子最容易写俗的地方是什么

## 模板1：情绪 / 人物短片

- 适用：治愈、忧郁、独处、关系感、生活流
- 推荐推进：`establish -> observe -> detail -> reaction -> turn -> exit`
- 默认密度：`meditative` 或 `balanced`
- 推荐 `presence_strategy`：
  - 默认 `proxy-balanced`
  - 如果用户强调主体持续在场或表情反应压场，可回到 `onscreen-led`
- 代理镜头预算：
  - `15 秒 / text-only / 16:9` 默认 `1-3` 镜
  - 连续非主体直拍默认不超过 `2` 镜
- 合法代理镜头来源：
  - 用户给出的身体痕迹：脚步、影子、挂件、呼吸、发丝、衣角、裙摆
  - 用户给出的触感动作：碰触、划过、推开、停住、离开、回看
  - 用户给出的空间锚点：走廊、门框、栏杆、站台、巷口、窗边、楼梯口、回家路
  - 用户给出的反射或遮挡介质：玻璃、镜子、水面、前景遮挡、经过的交通体
  - 如果用户没有给具体物件，就从 `setting + action_goal + motif_strategy` 里推导，不要套固定答案
- 常见 cut trigger：
  - 视线变化
  - 手部小动作
  - 呼吸停顿
  - 光影变化
- 审美抓手：
  - 构图比例
  - 自然光与轻微光比变化
  - 可感知的 texture
  - 小动作与停顿
- 常见风险：
  - 变成纯风景 montage
  - 抽象情绪词太多，物理现实太少
  - 所有镜头都同权，没有轻重
  - 代理镜头没有主体痕迹，结果只剩“漂亮但不关于她”

## 模板2：竖屏社媒 / 时尚人物

- 适用：穿搭、魅力人物、生活方式、轻暧昧、短视频 hook
- 推荐推进：`hook -> subject lock -> tactile insert -> build -> look/reaction -> payoff`
- 默认密度：`balanced` 或 `dense_montage`
- 常见 cut trigger：
  - 步伐
  - 回头
  - 布料动作
  - 镜面或反光切换
- 审美抓手：
  - 主体存在感
  - 布料与肢体动势
  - 节奏钩子
  - 镜面、玻璃、反光
- 常见风险：
  - 只剩 hook，没有 subject lock
  - detail collage 过多，人物变碎
  - 术语很猛，但风格方向混乱

## 模板3：产品广告

- 适用：功能展示、材质强化、品牌短片、hero shot
- 推荐推进：`hero reveal -> proof/detail -> use context -> payoff close`
- 默认密度：`balanced`
- 常见 cut trigger：
  - 打开
  - 点亮
  - 触碰
  - 材质反光变化
- 审美抓手：
  - 材质
  - 反光
  - 控制感
  - payoff 的干净度
- 常见风险：
  - detail 太多，卖点反而模糊
  - 画面漂亮但不可卖
  - 风格压过功能可读性

## 模板4：动作场面

- 适用：近身动作、追逐、对打、环境反制
- 推荐推进：`geography -> setup exchange -> reversal -> reaction -> finish`
- 默认密度：`balanced`，必要时 `impact_dense`
- 常见 cut trigger：
  - 起势
  - 落点
  - 失衡
  - 环境碰撞
- 审美抓手：
  - 地理清楚
  - 力量轨迹
  - 冲击后效
  - 空间压迫或释放
- 常见风险：
  - 用碎剪掩盖逻辑不清
  - 每个落点都拍成高潮
  - 只有冲击信息，没有视觉余势

## 模板5：风景 / 空间情绪

- 适用：风景、城市氛围、人物轻介入、空间记忆
- 推荐推进：`space reveal -> anchor subject -> sensory detail -> emotional turn -> release`
- 默认密度：`meditative`
- 推荐 `presence_strategy`：
  - 人物轻介入时优先 `environment-witness`
  - 如果用户明确说“主体还是人”，则改用 `proxy-balanced`
- 代理镜头预算：
  - 可比人物短片更高，但前段仍要让读者知道是谁在被这个空间影响
- 合法代理镜头来源：
  - 用户给出的天气与空气反馈：风、雨、水汽、路面反光、树影、雾气
  - 用户给出的空间边界：街口、站台、轨道、窗框、巷口、桥面、楼道
  - 用户给出的通行线索：远处经过的车、人流、列车、灯光、转角后的来路
  - 如果用户明确说“主体还是人”，这些环境镜头必须回扣到人物刚经过、即将进入或正在感受的空间后果
- 常见 cut trigger：
  - 天气变化
  - 风
  - 水面反光
  - 人物进入或离开
- 审美抓手：
  - 尺度
  - 天气反馈
  - 静默感
  - 释放感
- 常见风险：
  - 人物参与度不清，变成纯空镜
  - 空镜很美，但没有叙事落点
  - 只有 atmosphere，没有关系

## 其他模板的默认继承

- 模板2、模板3、模板4、模板6 继承“代理镜头必须有职责”和“镜头要有轻重”的通用规则。
- 它们不自动继承日系微电影式的抒情代理镜头家族，避免产品、动作、社媒内容被过度文学化。

## 模板6：创意特效 / 变身

- 适用：视觉奇观、能量变化、变身、概念短片
- 推荐推进：`state A -> trigger -> transformation -> reveal -> stabilized payoff`
- 默认密度：`balanced`
- 常见 cut trigger：
  - 光爆
  - 变形边界
  - 能量收束
  - 形态切换完成
- 审美抓手：
  - 状态反差
  - 变化边界的清晰度
  - 完成态 reveal
  - 奇观后的稳定 payoff
- 常见风险：
  - 只有炫技，没有状态变化可读性
  - 变化太密，主体丢失
  - 完成态不稳，无法留下记忆点

## 模板7：文戏 / 对白 / 谈判

- 适用：双人对白、群像谈判、争执、告别、隐瞒与坦白
- 推荐推进：`relationship geography -> exchange -> pressure line -> reaction -> decision/withheld answer -> exit beat`
- 默认密度：`balanced`
- 常见 cut trigger：
  - 关键台词
  - 听者反应
  - 视线回避
  - 道具被触碰
- 审美抓手：
  - 站位与距离
  - 沉默和停顿
  - 眼神方向
  - 话语权变化
- 常见风险：
  - 只有说话者近景，没有倾听者
  - shot / reverse shot 机械重复，没有权力变化
  - 道具 insert 没有改变局势

## 模板8：感情戏 / 亲密关系

- 适用：暧昧、重逢、告别、和解、关系降温、亲密边界
- 推荐推进：`shared space -> hesitation -> tactile detail -> gaze/reaction -> closeness shift -> afterglow/absence`
- 默认密度：`meditative` 或 `balanced`
- 常见 cut trigger：
  - 目光被接住
  - 手指或衣料触碰
  - 呼吸停顿
  - 身体距离改变
- 审美抓手：
  - 双人距离
  - 触感证据
  - 克制反应
  - 光线包裹
- 常见风险：
  - 过早进入极近特写
  - 亲密动作没有触发和许可边界
  - 结尾抢走情绪余波

## 模板9：悬疑 / 惊悚 / 恐怖

- 适用：未知威胁、心理压迫、线索揭示、空间不安、恐怖氛围
- 推荐推进：`normal space -> wrong detail -> withheld look -> pressure hold -> partial reveal -> reaction/escape -> unresolved trace`
- 默认密度：`balanced`，局部可减速到 `meditative`
- 常见 cut trigger：
  - 异常声音
  - 灯光或物件变化
  - 主体回头
  - 威胁局部出现
- 审美抓手：
  - 留白和画外空间
  - 延迟揭示
  - 反应镜
  - 低照度材质
- 常见风险：
  - 威胁 reveal 太早
  - 只堆黑暗，没有线索和声音触发
  - 镜头太乱，观众不知道怕什么

## 模板10：喜剧 / 荒诞

- 适用：视觉笑点、尴尬、反差揭示、动作失败、轻荒诞短片
- 推荐推进：`clear setup -> behavior mismatch -> hold/reveal -> reaction -> topper/exit`
- 默认密度：`balanced`
- 常见 cut trigger：
  - punchline 出现
  - 旁人反应
  - 动作失败落点
  - 物件状态反差
- 审美抓手：
  - 干净构图
  - 适当停留
  - 肢体和空间关系
  - 反应镜
- 常见风险：
  - 快剪抢走笑点
  - 特写太多，看不到肢体误差
  - 没有 setup，直接给 punchline

## 模板11：纪录 / 纪实 / 采访

- 适用：人物纪录、工作流程、真实地点、采访片段、纪实广告
- 推荐推进：`place/person establish -> observed action -> evidence b-roll -> reaction/detail -> meaning beat -> natural exit`
- 默认密度：`balanced` 或 `meditative`
- 常见 cut trigger：
  - 动作完成
  - 环境声接入
  - 采访语义转折
  - 证据细节出现
- 审美抓手：
  - 现场可信度
  - 环境声
  - 真实手部动作
  - 非表演反应
- 常见风险：
  - B-roll 只填空，没有证据功能
  - 过度广告片质感削弱真实感
  - 人物和地点关系不清

## 模板12：音乐 / 舞蹈 / 表演

- 适用：舞蹈、音乐短片、舞台表演、节奏型人物视频
- 推荐推进：`rhythm establish -> full body phrase -> detail accent -> formation/solo shift -> chorus payoff -> breath/pose exit`
- 默认密度：`dense_montage`，编舞完整性优先时回到 `balanced`
- 常见 cut trigger：
  - 节拍重音
  - 队形变化
  - solo 进入
  - 手势或表情 accent
- 审美抓手：
  - 身体线条完整
  - 节奏同步
  - 舞台层次
  - 表演能量曲线
- 常见风险：
  - 特写切掉关键身体动作
  - 随机快剪破坏编舞
  - 镜头运动和音乐强弱不匹配

## 模板13：史诗 / 奇观 / 灾难

- 适用：大场面、战争、灾难、群体行动、宏大世界观
- 推荐推进：`scale establish -> human anchor -> threat expansion -> decision/action -> spectacle payoff -> quiet aftermath`
- 默认密度：`balanced`
- 常见 cut trigger：
  - 威胁扩张
  - 群体运动
  - 主体做决定
  - 灾难后静默
- 审美抓手：
  - 尺度
  - 个体锚点
  - 秩序崩塌
  - 动静反差
- 常见风险：
  - 只有大场面，没有人物选择
  - 没有空间因果
  - 每一镜都宏大，缺少轻重

## 模板14：美食 / 工艺 / 流程

- 适用：食物、手作、制造流程、器物、材料变化
- 推荐推进：`material establish -> hand action -> texture proof -> process change -> hero result -> sensory exit`
- 默认密度：`balanced`
- 常见 cut trigger：
  - 材料状态变化
  - 工具接触
  - 质地显现
  - 成品完成
- 审美抓手：
  - 触感
  - 声音桥
  - 材质证据
  - 成品 payoff
- 常见风险：
  - 只有成品漂亮，没有步骤证据
  - macro 过多导致过程不清
  - 声音缺席，触感变弱

## 模板15：运动 / 竞技

- 适用：体育、训练、比赛、极限运动、团队协作
- 推荐推进：`field establish -> preparation -> effort build -> decisive action -> reaction -> result/after-breath`
- 默认密度：`balanced` 或 `impact_dense`
- 常见 cut trigger：
  - 起跑 / 起跳 / 出手
  - 失误或突破
  - 对手反应
  - 结果出现
- 审美抓手：
  - 目标清楚
  - 身体压力
  - 速度轨迹
  - 胜负瞬间
- 常见风险：
  - 只有姿态，没有目标和结果
  - 快剪导致规则和方位丢失
  - 反应镜不足，胜负没有情绪重量

## 选型规则

- 要情绪和人物：先用模板1
- 要短视频抓眼：先用模板2
- 要卖点和质感：先用模板3
- 要动作和地理：先用模板4
- 要空间和留白：先用模板5
- 要奇观和状态变化：先用模板6
- 要对白和潜台词：先用模板7
- 要关系距离变化：先用模板8
- 要悬疑、惊悚或恐怖：先用模板9
- 要笑点和反应：先用模板10
- 要真实观察和证据：先用模板11
- 要节拍、舞蹈或表演：先用模板12
- 要尺度和个体锚点：先用模板13
- 要手作、美食或流程：先用模板14
- 要竞技压力和胜负：先用模板15
- 套模板后仍要再锁 `Director Brief`、`Aesthetic Brief` 和 `density_profile`，不要直接把模板 prose 翻成成品
