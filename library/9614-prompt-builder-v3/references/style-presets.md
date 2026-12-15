# 风格预设库

## 用法说明

- 本文件只负责“基础风格 + overlay 路由”
- 它不负责定义 beat 时序、镜头预算、`hero_frame` 或输出 contract
- 默认只选择 `1 个基础风格`，必要时再叠加 `1 个 overlay`
- 如果风格和叙事、连续性或审美主轴冲突，优先叙事、连续性和审美主轴

## 基础预设

### 写实风格

- 关键词：电影级写实、自然光、真实阴影、克制色彩
- 适合：剧情、人物、空间叙事
- 常见审美主轴：`composition / light / texture`

### 创意风格

- 关键词：视觉冲击、创意光源、大胆色彩、特效感
- 适合：特效片、概念短片、实验表达
- 常见审美主轴：`motion / contrast / transformation clarity`

### 广告风格

- 关键词：质感、产品突出、干净布光、卖点可读
- 适合：产品展示、品牌短片
- 常见审美主轴：`material / reflection / control`

### 动漫卡通风格

- 关键词：鲜明色彩、线条感、统一风格、扁平或风格化光线
- 适合：动画、角色表达、夸张动作
- 常见审美主轴：`shape / color / silhouette`

### 实验风格

- 关键词：非常规视角、艺术处理、构图先行、独特照明
- 适合：艺术短片、概念片、装置感内容
- 常见审美主轴：`composition / contrast / mood`

## overlay 路由

### 日系微电影

- 关键词：自然光、低饱和、轻微胶片颗粒、手持呼吸感、生活流、留白式结尾
- 适合：日常、人物情绪、克制叙事
- 详细增量规则见 `references/japanese-microfilm.md`

## 叠加规则

- 风格预设服务于 `Director Brief` 与 `Aesthetic Brief`，不是反过来
- `density_profile` 由 `shot-ledger.md` 决策，不在本文件重复定义
- `text-only` 与 `storyboard/keyframe-assisted` 的语义由 `intake-architecture.md` 定义
- 不要同时叠加超过 `1` 个基础风格和 `1` 个 overlay
- 如果 overlay 已经给出强偏向，不再在本文件里额外重复约束
