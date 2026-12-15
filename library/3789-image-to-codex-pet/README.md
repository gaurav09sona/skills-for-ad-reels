# Image to Codex Pet

把一张或多张角色参考图转换成可直接安装到 Codex Desktop 的完整动画桌宠。

这个仓库提供 `image-to-codex-pet` Skill。它负责整理参考图、锁定角色身份，并显式调用 OpenAI 官方 `hatch-pet` Skill 完成九种动画状态、透明图集、视觉 QA、局部修复和本地安装。

> 这不是独立的 Electron、Tauri 或游戏引擎桌宠程序。输出目标是 Codex Pet 包：`pet.json` + `spritesheet.webp`。

## 效果示例

下图是使用一张 Q 版洛天依参考图生成的九状态联系表：

![洛天依 Codex Pet 九状态联系表](docs/images/luotianyi-contact-sheet.png)

示例最终通过了三层检查：

- `official_validation=pass`
- `visual_qa=pass`
- `wrapper_verification=pass`

洛天依示例仅用于展示工作流和图集结构，角色相关权利归原权利人所有。

## 它能做什么

- 使用 PNG、WebP、JPEG、GIF 首帧等本地图片作为角色参考。
- 区分主身份参考、细节参考和画风参考。
- 锁定脸型、发型、体型、服装、配色、标志性配件和绘制风格。
- 生成 Codex 所需的完整九状态动画。
- 自动切帧、去除色键背景、组合透明精灵图集。
- 生成联系表和逐状态 GIF 预览。
- 执行确定性验证、视觉 QA 和包装验证。
- 只重新生成不合格的动画行，避免无意义地重做全部内容。
- 安装到 `${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>/`。

## 依赖

本 Skill 是官方 `hatch-pet` 的图片优先编排层，必须同时安装：

1. `image-to-codex-pet`：本仓库。
2. OpenAI 官方 curated `hatch-pet` Skill。
3. `hatch-pet` 自己会管理官方 `imagegen` Skill。

本仓库不会复制 `hatch-pet` 的生成管线，也不会直接调用第三方图片生成器。

## 安装

### 方法一：让 Codex 安装

把仓库地址发给 Codex：

```text
使用 $skill-installer 安装这个 Skill：
https://github.com/hanabinano/codex-pet
```

再安装官方依赖：

```text
Use $skill-installer to install the curated hatch-pet skill.
```

新安装的 Skill 通常要到下一轮任务或重启 Codex 后才会加载。

### 方法二：手工安装

克隆到 Codex 用户级 Skill 目录：

```bash
git clone https://github.com/hanabinano/codex-pet.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/image-to-codex-pet"
```

确认入口文件存在：

```text
${CODEX_HOME:-$HOME/.codex}/skills/image-to-codex-pet/SKILL.md
```

然后安装官方 `hatch-pet`，并重新打开 Codex。

## 快速开始

### 1. 准备参考图

推荐使用：

- 完整全身角色，无遮挡、轮廓清晰。
- 单色或简洁背景。
- 清楚展示发型、脸、服装和主要配色。
- 多张图片时明确每张图的角色。

主参考图是角色身份的最高优先级来源。不同参考图冲突时，以主参考图为准。

### 2. 在 Codex 中上传图片

将参考图拖入 Codex Desktop，然后发送：

```text
使用 $image-to-codex-pet，把附件图片作为主身份参考，
生成名为“洛天依”、pet_id 为“luo-tianyi”的 Codex 桌宠。

保留灰蓝双马尾、绿色眼睛、黄色领带、蓝白短裙、
不对称靴子和参考图的柔和棕线低饱和平涂风格。

不要添加文字、Logo、场景、阴影、发光、速度线、
漂浮符号或新道具。生成完整九状态动画，完成官方验证、
视觉 QA、wrapper 验证并安装。
```

如果 `hatch-pet` 询问是否允许轻量子任务，回复：

```text
允许
```

### 3. 查看进度

正常流程会显示四步进度：

1. 准备参考图与宠物信息。
2. 生成并锁定标准形象。
3. 生成和检查所有动画状态。
4. 打包、验证并安装。

任务仍在运行时可以发送“继续”，Codex 会从当前状态接着处理。

## 九种 Codex Pet 状态

最终图集固定为 8 列 × 9 行，每格 `192 × 208` 像素，总尺寸 `1536 × 1872`。

| 行 | 状态 | 帧数 | 含义与检查重点 |
|---:|---|---:|---|
| 0 | `idle` | 6 | 安静呼吸、眨眼或轻微摆动，不能完全静止 |
| 1 | `running-right` | 8 | 向右移动的交替步态，无速度线和尘土 |
| 2 | `running-left` | 8 | 向左移动；左右不对称服装不应直接镜像 |
| 3 | `waving` | 4 | 明确挥手，不使用波纹、闪光或漂浮符号 |
| 4 | `jumping` | 5 | 预备、起跳、最高点、下降、落稳的完整周期 |
| 5 | `failed` | 8 | 低落、失败或泄气；结尾不能显得成功或开心 |
| 6 | `waiting` | 6 | 等待用户输入或批准，与 `idle`、`review` 明显不同 |
| 7 | `running` | 6 | 专注处理任务，不是字面意义上的跑步 |
| 8 | `review` | 6 | 检查、思考或审阅，不新增放大镜、纸张或 UI |

### 为什么左右跑动有时不能镜像

如果角色存在左右不对称细节，例如不同颜色的靴子、单侧配件、文字或标记，直接镜像会交换身份细节。这时 `running-left` 必须单独生成。

## 输出结构

安装后的目录：

```text
${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>/
├── pet.json
└── spritesheet.webp
```

`pet.json` 示例：

```json
{
  "id": "luo-tianyi",
  "displayName": "洛天依",
  "description": "一个保持参考图软萌手绘风格的 Codex 桌宠。",
  "spritesheetPath": "spritesheet.webp"
}
```

图集要求：

- WebP 或 PNG，支持透明通道。
- 总尺寸必须为 `1536 × 1872`。
- 8 列 × 9 行，每格 `192 × 208`。
- 已使用的格子必须包含可见角色像素。
- 每行未使用的尾格必须完全透明。
- 不得包含网格、标签、边框、色键背景或多余帧。

详细合同见 [`references/codex-pet-contract.md`](references/codex-pet-contract.md)。

## 三层验收

### 1. 确定性验证

检查图集尺寸、RGBA 模式、使用格是否非空、未使用格是否透明，以及透明像素是否残留 RGB 数据。

### 2. 视觉 QA

检查九行是否保持同一角色身份、画风和配色；动作语义是否正确；是否存在裁切、重叠、错向、大小跳变、色键残边或违禁效果。

### 3. 包装验证

检查 `pet.json` 是否可解析、ID 是否与目录一致，以及 `spritesheetPath` 是否指向真实文件。

运行本仓库验证器：

```bash
python3 scripts/verify_pet_package.py \
  "${CODEX_HOME:-$HOME/.codex}/pets/<pet-id>" --json
```

成功输出应满足：

```text
ok=true
dimensions=[1536, 1872]
errors=[]
warnings=[]
```

## 小范围修复原则

如果只有一个动画状态不合格，只重新生成该行，再重新切帧、组合和验证整个图集。

不要：

- 复制同一帧来伪装动画。
- 为了通过技术验证而忽略明显的身份漂移。
- 在路径不存在时报告安装成功。
- 在视觉 QA 失败后仍然发布宠物包。

示例中，第一次视觉 QA 发现 `failed` 行最后一帧笑得太开心，循环看起来像“恢复成功”。修复时只重新生成 `failed` 行，使末帧保持低落并自然回到首帧；第二次视觉 QA 通过。

## 项目结构

```text
.
├── SKILL.md                         # Skill 主说明
├── README.md                        # 使用教程
├── agents/
│   └── openai.yaml                  # Codex 展示元数据
├── docs/
│   └── images/                      # README 示例图片
├── evals/
│   └── prompts.csv                  # 示例评测提示词
├── references/
│   ├── codex-pet-contract.md        # 图集与包格式合同
│   ├── handoff-template.md          # 交给 hatch-pet 的模板
│   └── qa-checklist.md              # 视觉与结构检查清单
└── scripts/
    └── verify_pet_package.py        # 额外包装验证器
```

## 常见问题

### 安装后为什么不能马上使用？

Skill 列表可能只在新一轮任务或应用启动时刷新。先发起下一轮任务；仍未识别时重启 Codex。

### 为什么中间图是纯蓝色或其他纯色？

这是用于确定性抠图的色键背景。最终图集会移除色键并保留透明通道，不要把中间图当成最终成品。

### 可以只生成几种动作吗？

不可以。Codex Pet 合同需要完整九状态，缺少任意状态都不是完整可安装包。

### 验证通过但看起来不对怎么办？

技术验证只保证几何和文件结构，不保证角色一致或动作语义。必须同时查看联系表和 GIF 预览，并以视觉 QA 为准。

### 如何复用到其他角色？

更换主参考图、`pet_name`、`pet_id` 和身份锁定描述即可。继续保留九状态、透明图集、三层验证和小范围修复原则。

## 完成标准

- `pet.json` 与 `spritesheet.webp` 均真实存在。
- 官方验证、视觉 QA、wrapper 验证全部为 `pass`。
- 重启 Codex Desktop 后能够加载新 Pet。

## 相关资料

- [Codex Skills 指南](https://developers.openai.com/codex/build-skills)
- [OpenAI 官方 hatch-pet Skill](https://github.com/openai/skills/tree/main/skills/.curated/hatch-pet)
