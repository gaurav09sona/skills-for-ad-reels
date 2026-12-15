# Luy Photo

一个分析旅行或日常照片的视觉系统，将其最具辨识度的形状、色彩、方向、深度和空间节奏转化为**平面设计风编辑插画**，并配上诗意衬线标题和描述性斜体副标题。

本仓库包含技能所使用的内置参考图库。用户在运行技能时提供自己的源照片。

> 基于 [travel-photo-abstraction](https://github.com/Evianis/travel-photo-abstraction) 改造而来 —— 围绕平面设计插画美学和编辑标题/副标题排版重新设计，替换了原始的稀疏抽象标记方案。

---

## 功能概述

- 在生成前清点可观察的视觉证据；
- 将每个保留的源事实映射为简化的平面形状、色块或剪影；
- 保留空间关系、不对称性、深度层次和负空间；
- 产出可辨识但风格化的平面设计插画 —— 不是照片滤镜，也不是非具象抽象；
- 生成一个干净的插画面板作为临时素材，然后用失败即关闭的定稿脚本拼接并像素校验未经修改的原始照片；
- 在下方面板底部居中渲染**衬线标题**和**斜体副标题**；
- 避免通用滤镜、装饰性填充、形状内渐变和凭空发明的视觉内容。

## 与原始版本的差异

| 维度 | travel-photo-abstraction（原版） | luy-photo（本版本） |
|---|---|---|
| **抽象风格** | 稀疏极简抽象标记（点、线、小图形） | 平面设计风编辑插画（几何形状、色块、剪影） |
| **插画占比** | 面板宽度 30-42%，留白 75-88% | 面板宽度 45-75%，留白 35-55% |
| **可辨识度** | 纯抽象记忆 —— 场景不可直接辨识 | 风格化但可辨识 —— 保留场景空间逻辑 |
| **文字系统** | `NO. 00X` + 日期 + 大写短语（等宽字体，角落微缩） | 衬线标题（首字母大写）+ 斜体副标题（小写标签，居中） |
| **字体** | Consolas 等宽微缩字体 | Georgia 衬线 + Georgia 斜体 |
| **背景色** | 中性象牙白 `#F3F0E8` | 暖中性象牙白 `#F5F0E8` |
| **色彩处理** | 保留源色饱和度 | 降饱和并暖移：绿→鼠尾草，蓝→石板，红→陶土 |
| **参考库** | 19 张内置结构参考图 | 9 张内置插画参考图 |

## 参考图展示

9 张内置参考图展示了本技能要复现的转换效果。每张都是双联画 —— 上方是源照片，下方是其平面设计风编辑抽象。

### 画廊场景与建筑地标

| <img src="assets/style-references/luy-reference-01.jpg" width="280"> | <img src="assets/style-references/luy-reference-02.jpg" width="280"> | <img src="assets/style-references/luy-reference-08.jpg" width="280"> |
|---|---|---|
| 画廊场景 —— 选择性色彩隔离、擦除面孔、简化剪影 | 雪中教堂十字架 —— 中心垂直地标、平面剪影层次 | 凯旋门 —— 双侧对称、繁复→几何简化 |

### 室内空间与林荫步道

| <img src="assets/style-references/luy-reference-03.jpg" width="280"> | <img src="assets/style-references/luy-reference-04.jpg" width="280"> |
|---|---|
| 室内百叶与窗格 —— 水平/垂直网格、有机色块 | 林荫步道 —— 斜坡、静止人物、鼠尾草色渲染 |

### 自然景观与城市日常

| <img src="assets/style-references/luy-reference-05.jpg" width="280"> | <img src="assets/style-references/luy-reference-06.jpg" width="280"> | <img src="assets/style-references/luy-reference-07.jpg" width="280"> |
|---|---|---|
| 高尔夫练习场 —— 水平条带、圆点如音符、乐谱隐喻 | 爬满常春藤的墙 —— 滴落状绿色形状、单一陶土色点缀 | 雪山俯瞰小镇 —— 堆叠水平条带、柔和紫红/金色 |

| <img src="assets/style-references/luy-reference-09.jpg" width="280"> |
|---|
| 车靠墙停 —— 多边形车身、垂直条、橄榄色有机形状 |

## 环境要求

- 支持 skill 的 AI 代理或平台；
- 可用的内置图片生成工具；
- Python 3.9+ 及 Pillow（用于客观输出校验，推荐安装；视觉审查仍为强制要求）；
- 你有权使用的照片。

当内置图片生成工具不可用时，技能会主动停止。Pillow 仅用于确定性合成、精确排版和校验 —— 绝不用来绘制插画图案。

## 安装

### 方式 A：克隆

```bash
git clone https://github.com/Evianis/luy-photo.git
```

然后将 `luy-photo` 文件夹复制到你的 skills 目录：

**Windows PowerShell:**
```powershell
Copy-Item -Recurse ".\luy-photo" "$env:USERPROFILE\.trae-cn\skills\luy-photo"
```

**macOS 或 Linux:**
```bash
cp -R ./luy-photo ~/.trae-cn/skills/luy-photo
```

### 方式 B：下载 ZIP

下载仓库 ZIP 包，解压后将 `luy-photo` 文件夹复制到你的 skills 目录。

### 验证安装

```bash
python luy-photo/scripts/check_installation.py luy-photo
```

预期输出：
```
PASS complete installation with 9 structural references
```

### 安装 Pillow（如尚未安装）

```bash
python -m pip install Pillow
```

## 使用方法

### 示例提示词

```
使用 $luy-photo 分析我上传的照片。把最有辨识度的视觉事实映射为平面设计风插画，再生成照片与插画组合的编辑设计图，配上诗意标题和描述副标题。
```

### 手动定稿

如果你已经生成了插画面板，可以用以下命令拼接最终作品（含原始照片强制校验）：

```bash
python luy-photo/scripts/finalize_artwork.py original.jpg illustration-panel.png final.png \
  --title "Golden Peak Above the Town" \
  --subtitle "rooftops, snow mountain, morning light"
```

定稿脚本会执行以下操作：
1. 将原始照片（1:1，未经修改）拼接到插画面板上方
2. 在底部居中渲染衬线标题和斜体副标题
3. 运行机器校验（像素匹配、背景均匀性、布局比例）
4. 成功则输出 `DELIVERY PASS`，失败则删除无效文件

### 校验已有作品

```bash
python luy-photo/scripts/validate_output.py final.png --original original.jpg --json
```

## 工作原理

技能分三个阶段运行：

```
┌─────────────────────────────────────────────────────┐
│                    USER_PHOTO                        │
│                  （未经修改，1:1）                    │
├─────────────────────────────────────────────────────┤
│                                                      │
│   1. 解构                                            │
│      拆分为：主体质量、轴线、边界、                    │
│      数量、间距、方向、色彩角色、                      │
│      不对称性、空白区域                               │
│                                                      │
│   2. 抽象 / 提炼                                     │
│      丢弃：纹理、细节、透视                           │
│      归约为：平面形状、色块                           │
│                                                      │
│   3. 重构                                            │
│      组合为平面设计插画                              │
│      保留：空间逻辑、关系                           │
│      添加：衬线标题 + 斜体副标题                      │
│                                                      │
│   ┌─────────────────────────────────────┐            │
│   │       [平面设计插画]                   │            │
│   │                                       │            │
│   │     Golden Peak Above the Town        │            │
│   │     rooftops, snow mountain,          │            │
│   │     morning light                     │            │
│   └─────────────────────────────────────┘            │
│                                                      │
└─────────────────────────────────────────────────────┘
```

## 仓库结构

```
luy-photo/
├── SKILL.md                              # 核心技能指令
├── README.md                             # 本文件
├── LICENSE                               # MIT 许可证
├── .gitignore
├── agents/
│   └── openai.yaml                       # 代理接口配置
├── assets/
│   └── style-references/
│       └── luy-reference-01~09.jpg       # 9 张插画参考库
├── scripts/
│   ├── check_installation.py            # 验证安装完整性
│   ├── compose_artwork.py                # 拼接照片 + 插画 + 文字
│   ├── finalize_artwork.py               # 一键拼接 + 校验
│   └── validate_output.py                # 机器校验输出属性
└── references/
    ├── analysis-method.md                # 视觉分析工作表
    ├── structural-reference-index.md     # 参考图索引
    ├── style-guide.md                    # 平面设计风格指南
    └── run-log-template.md              # 运行日志模板
```

## 设计原则

1. **平面设计编辑插画** —— 不是抽象标记，不是照片滤镜，不是风格迁移
2. **可辨识但简化** —— 观者应看到场景本质，不是通用图标
3. **一切源于素材** —— 每个形状、颜色、位置都可追溯至照片中的可观察事实
4. **干净执行** —— 统一背景，形状内无渐变，无装饰性填充
5. **诗意排版** —— 衬线标题传达情绪，斜体副标题清点元素；两者形成编辑张力
6. **失败即关闭** —— 定稿脚本会删除无效输出；不产出作品好过产出残缺作品

## 排版

技能使用两个由 `compose_artwork.py` 确定性渲染的文字元素：

| 元素 | 样式 | 示例 |
|---|---|---|
| **标题** | Georgia 衬线，常规，首字母大写，2-6 个词 | "Cross at the Snowline" |
| **副标题** | Georgia 斜体，小写，逗号分隔标签 | "chapel opening to winter" |

标题富有诗意和感染力；副标题是关键视觉元素的俳句式清单。两者在抒情与克制之间制造编辑张力。

## 色彩理念

技能不会逐字复制源色，而是进行情绪化诠释：

| 源色 | 插画色 | 效果 |
|---|---|---|
| 鲜艳绿色 | 鼠尾草 / 橄榄 | 怀旧、沉思 |
| 明亮蓝色 | 石板灰 | 宁静、档案感 |
| 暖红色 | 陶土 | 质朴、沉稳 |
| 冷中性色 | 暖奶油 | 温馨、编辑感 |

## 许可证

MIT 许可证 —— 详见 [LICENSE](LICENSE)。

## 致谢

本项目 fork 自 [Evianis](https://github.com/Evianis) 的 [travel-photo-abstraction](https://github.com/Evianis/travel-photo-abstraction)。核心的解构-提炼-重构方法论和失败即关闭的交付架构予以保留；视觉输出风格、排版系统和参考图库已针对平面设计编辑插画重新设计。

## 标签

`codex` `codex-skill` `image-generation` `visual-analysis` `flat-design` `editorial-illustration`
