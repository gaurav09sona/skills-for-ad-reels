# 牛来风格生成器 / NiuLai Style Generator

> **版本**：1.3.0 ｜ [更新说明](./CHANGELOG.md) ｜ 开源协议：MIT

一个用于生成 **2026 年国产动画电影《牛来》风格** 图片或短视频的提示词工具 / Skill。
提供两种视觉风格，并附带一个可直接运行的提示词生成脚本，让任何支持读文件、跑 Python 或安装 Skill 的 AI 桌面客户端都能用。

---

## 🌟 适用于任何桌面 Agent

这个仓库本质上是 **Markdown 风格定义 + 一个 Python 提示词脚本**，不绑定任何私有运行时。
因此下面这些桌面 Agent / AI 办公助手都能直接使用（列举为常见代表，不限于此）：

| 客户端 | 用法 |
|--------|------|
| **WorkBuddy** | 客户端内直接「绑定 GitHub / 从链接安装 Skill」 |
| **Codex**（OpenAI） | 让 Agent 读取仓库或运行 `build_prompt.py` 拿提示词 |
| **Claude Code / Claude 协同（CoWork）** | 把仓库目录交给 Claude，或复制提示词使用 |
| **TraeWork（Trae）** | 读取 `references/*.md` 或运行脚本 |
| **千问办公（通义千问）** | 贴链接或提示词给它生成 |
| **百度 DuMate** | 贴链接或提示词给它生成 |
| 其它能读文件 / 跑脚本的 Agent | 通通可用 |

> 核心资产是 `references/poster_style.md`、`references/animation_style.md` 和 `scripts/build_prompt.py`。
> 只要 Agent 能读到这套「风格定义 + 提示词生成逻辑」，就能产出《牛来》风格的图 / 视频——无论它叫什么名字。

---

## 🚀 三种安装 / 使用方法

### 方法一：一键复制发给 AI（最简单）

直接把下面的文字复制，粘贴给你正在用的任意桌面 Agent 即可：

```
帮我安装这个 Skill：https://github.com/GoodTimeGGB/niulai-style
```

支持从 GitHub 链接直接装 Skill 的客户端（如 WorkBuddy）会自动拉取并生效；
其它 Agent 会读取仓库内容并按其中的说明帮你配置。

### 方法二：本地克隆到 Skill 目录

如果你用的是支持本地 Skill 目录的客户端：

```bash
# 找到你客户端的 skills 目录后，进入并克隆
git clone https://github.com/GoodTimeGGB/niulai-style.git
```

克隆完成后重启 / 刷新客户端，即可在对话里用「牛来风格」「NiuLai style」等触发词调用。

### 方法三：下载 ZIP 手动放置

1. 打开 https://github.com/GoodTimeGGB/niulai-style
2. 点 `Code` → `Download ZIP`
3. 解压到客户端的 skills 目录，重命名为 `niulai-style`
4. 重启客户端

---

## 🎨 两种可选风格

1. **海报风格（Poster）**：官方国风水墨海报风——写意山水、淡墨晕染、软萌小牛、留白治愈。
2. **动画内容风格（Animation）**：正片实际画风——低精度 3D、低多边形建模、动作卡顿、抽象梗画风。

---

## 💬 使用案例（可直接复制的对话文案）

### 案例 A：让 Agent 帮你生成图 / 视频

把下面任意一句发给已装好本 Skill 的 Agent：

```
用牛来动画风格生成一张图：小牛站在河边，远处是昏黄的假山石。
```

```
NiuLai poster style image: a little calf under ink-wash mountains, soft and healing.
```

```
用牛来动画风格生成一个 5 秒视频：小牛飞过河，身后是疾驰的火车（surreal 场景）。
```

### 案例 B：不想装 Skill，只要提示词

即使不安装，也可以直接让任意 Agent 跑脚本拿现成提示词：

```bash
python scripts/build_prompt.py \
  --style animation \
  --media video \
  --scene surreal \
  --subject "小牛飞过河，身后是疾驰的火车"
```

脚本会输出中英双语提示词（JSON），复制 `positive_en` / `positive_zh` 字段，
粘贴到任何支持文生图 / 文生视频的模型（GPT-Image、即梦、可灵、Midjourney 等）即可。

---

## 🛠 提示词脚本用法

```bash
python scripts/build_prompt.py \
  --style <poster|animation> \
  --media <image|video> \
  --subject "<主体描述>" \
  [--scene <grassland|crisis|surreal|desert>]   # 仅 animation 风格需要
```

参数说明：
- `--style`：`poster`（水墨海报）或 `animation`（低模动画）
- `--media`：`image`（图）或 `video`（视频）
- `--subject`：具体主体，如「小牛站在河边」
- `--scene`（仅 animation）：`grassland` 草原（默认）/ `crisis` 危机 / `surreal` 超现实 / `desert` 沙漠

输出含 `positive_en`、`positive_zh` 与负向提示词建议，直接喂给生图 / 生视频模型。

---

## 📁 文件结构

```
niulai-style/
├── SKILL.md                        # Skill 入口与使用说明（客户端读取）
├── README.md                       # 本文件
├── CHANGELOG.md                    # 版本更新说明
├── manifest.yaml                   # 元数据（名称 / 触发词 / 权限等）
├── LICENSE                         # MIT
├── scripts/
│   └── build_prompt.py             # 提示词生成脚本（中英双语）
└── references/
    ├── poster_style.md             # 海报风格完整参考
    └── animation_style.md          # 动画风格完整参考
```

---

## ⚠️ 注意事项

- **效果因模型而异**：不同生图 / 生视频模型对提示词的理解不同，生成结果会有差别，这是正常现象。
- **IP 说明**：本仓库风格基于电影《牛来》的视觉特征整理，仅供个人学习 / 二次创作参考，请勿用于侵权商用。
- **关于 SkillHub / 小红书**：因内容涉及影视 IP，部分平台（如 SkillHub、小红书）的合规审核可能不通过；GitHub 开源版本不受影响，可正常克隆使用。

---

## 📄 License

[MIT](./LICENSE) © 2026 GoodTime
