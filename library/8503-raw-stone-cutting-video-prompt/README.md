# Raw Stone Cutting Video Prompt Skill

一个根据原石、宝石、矿物、矿石或晶洞名称，生成中英文双语 ASMR 切割视频提示词的 Codex Skill。

## 适用平台

**主要适配：Google Flow**

本 Skill 按照 Google Flow 文生视频场景组织固定微距镜头、原石外观、渐进切割、内部剖面、切片落下、矿物声音和连续性约束。生成的中英文 Prompt 可直接用于 Google Flow；同类文生视频工具也可尝试，但不是主要适配目标。

## 功能特点

- 输入石头名称或种类即可生成中文和英文版本
- 根据石种自动设计风化外皮、母岩、晶体习性、条带、矿脉和包体
- 区分透明、半透明、不透明、玻璃光泽、蜡状光泽和金属光泽
- 正确使用欧泊变彩、拉长石晕彩、月光效应和猫眼效应等视觉机制
- 自动选择更能展示石头特征的切割方向
- 强化固定机位、单次连续切割、剖面对应和切片落下的动作连续性
- 防止液态宝石、通用彩虹内核、重复原石、提前出现切片和碎片飞溅

## 重要说明

普通不锈钢刀无法在现实中切开多数天然原石。本 Skill 保留“钢刀切原石”的创意画面，但将其作为具有超写实视觉细节的超现实 ASMR 动画处理，不代表真实加工方法，也不建议现实模仿。

## 安装

```bash
git clone https://github.com/tinaaaaa1053/raw-stone-cutting-video-prompt.git ~/.codex/skills/raw-stone-cutting-video-prompt
```

重新打开 Codex 后即可使用。

## 用法

只输入石头名称：

```text
使用 $raw-stone-cutting-video-prompt：拉长石。
```

指定品种或视觉等级：

```text
使用 $raw-stone-cutting-video-prompt，为圣玛利亚色海蓝宝生成适配 Google Flow 的中英文原石切割 Prompt。
```

输入石头类别：

```text
使用 $raw-stone-cutting-video-prompt，为一个内部带紫水晶晶簇的粗糙晶洞生成中英文 Prompt。
```

定向修复失败结果：

```text
使用 $raw-stone-cutting-video-prompt 改写这份 Prompt：上次生成有跳切，欧泊内部变成液体，切片在刀切到底之前就倒下了。
```

## 默认输出结构

```text
🪨 中文版本
镜头与构图 / 原石外观 / 切割过程 / 内部剖面 /
切片分离与最终效果 / 声音风格 / 连续性约束

✨ English Version
Cinematography & Composition / Raw Exterior / Cutting Process /
Interior Cross-section / Slice Separation & Final Appearance /
Sound Style / Continuity Constraints
```

## 文件结构

```text
raw-stone-cutting-video-prompt/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── stone-visual-logic.md
    ├── bilingual-alignment.md
    └── original-prompts.md
```

用户提供的四份英文原始 Prompt（两种海蓝宝、欧泊、青金石）保存在 [`references/original-prompts.md`](references/original-prompts.md)，方便回溯和比较。

## 设计原则

Skill 优先保留石种真正具有辨识度的特征，而不是让所有石头都呈现“棕色外壳、透明发光、彩虹内核”。例如青金石保持不透明的群青色、黄铁矿和方解石共生；拉长石的彩色闪光只在合适角度出现；欧泊表现随角度变化的局部变彩，而不是静态彩虹条纹。

文生视频具有随机性，提示词可以强化材质和动作连续性，但不能保证模型每次完全服从。遇到具体失败时，可将失败现象和原 Prompt 一并交给 Skill 定向修复。
