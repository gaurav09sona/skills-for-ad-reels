# Cinematic Director Frame

简体中文 | [English](README.md)

根据一个场景或故事瞬间，生成一张原创的 **2.35:1 电影画面**。Skill 会把指定导演转译成可控制的视觉语法——构图、焦段、机位、调度、动机光、色彩分布、影像质感与情绪节奏——而不是复制某部电影的已知镜头。

![韦斯·安德森视觉语法参考](assets/reference-frames/wes-anderson.png)

## 主要能力

- 输出精确的 2.35:1 电影画幅，并附带安全裁切脚本。
- 从七个视觉轴强化导演语言，而不只是增加调色滤镜。
- 根据导演选择对称、黄金分割、纵深场面调度、框中框、负空间等构图方式。
- 为每位导演配置主色、辅助色、强调色、中性色和曝光逻辑。
- 为每位导演配置镜头阶梯，提供从 18mm 到 180mm 的 17 个精确焦段锚点。
- 精细控制建筑、表面、服装、核心道具、空气介质和合理磨损。
- 避免复制知名演员、场景、服装、角色或已有电影镜头。
- 内置 24 张采用两组叙事情境生成的参考帧，方便直接比较导演语言。

## 已收录导演

是枝裕和 · 王家卫 · 小津安二郎 · 杨德昌 · 侯孝贤 · 朴赞郁 · 斯坦利·库布里克 · 大卫·芬奇 · 韦斯·安德森 · 克里斯托弗·诺兰 · 丹尼斯·维伦纽瓦 · 索菲亚·科波拉 · 黑泽明 · 安德烈·塔可夫斯基 · 英格玛·伯格曼 · 费德里科·费里尼 · 阿尔弗雷德·希区柯克 · 赛尔乔·莱昂内 · 阿涅斯·瓦尔达 · 香特尔·阿克曼 · 奉俊昊 · 佩德罗·阿莫多瓦 · 泰伦斯·马力克 · 张艺谋

## 安装

### 直接在 Codex 中安装（推荐）

打开一个 Codex 任务，发送下面这段话：

```text
使用 $skill-installer 安装这个 Skill：
https://github.com/zhu930824/cinematic-director-frame
```

Codex 会把仓库下载到 `$CODEX_HOME/skills/cinematic-director-frame`。安装完成后，该 Skill 会在你的下一轮对话中可用，然后可以这样调用：

```text
用 $cinematic-director-frame 生成一个韦斯·安德森视觉语法的电影画面：
一个人独自在火车站等车。
```

如果本机已经安装过旧版本，请先删除或重命名原来的 `cinematic-director-frame` 技能目录；安装器不会覆盖已经存在的技能目录。

### 手动安装

#### PowerShell

```powershell
git clone https://github.com/zhu930824/cinematic-director-frame.git "$env:USERPROFILE\.codex\skills\cinematic-director-frame"
```

#### macOS / Linux

```bash
git clone https://github.com/zhu930824/cinematic-director-frame.git "${CODEX_HOME:-$HOME/.codex}/skills/cinematic-director-frame"
```

如果安装后没有立即显示，请在下一轮对话中调用，或新建一个 Codex 任务再使用。

## 使用方式

通过 `$cinematic-director-frame` 显式调用 Skill，然后提供导演视觉语法和一个能够直接出现在画面中的戏剧瞬间。

### 基础生成

```text
用 $cinematic-director-frame 生成一个韦斯·安德森视觉语法的电影画面：
一个人独自在火车站等车。
```

### 强烈导演语言

```text
用 $cinematic-director-frame，以 90/100 的导演语言强度生成：
凌晨两点的便利店，两个刚刚分手的人隔着冰柜玻璃看见彼此。
使用王家卫视觉语法。
```

### 导演兼容的美学构图

```text
用 $cinematic-director-frame 生成一个是枝裕和视觉语法的电影画面：
梅雨季傍晚，父亲在厨房悄悄修理女儿坏掉的雨伞。
选择最符合导演习惯的构图，并保持精确 2.35:1。
```

### 精确焦段与美术材质

```text
用 $cinematic-director-frame 生成奉俊昊视觉语法的画面：
公寓电梯停运后，一名外卖员在豪宅的后勤走廊等待。
从导演镜头阶梯中选择一个精确焦段，使用表现阶层关系的纵向分层构图，
并明确建筑、表面磨损、服装面料、核心道具和动机光。
```

### 两种视觉语言分工

```text
用 $cinematic-director-frame 生成画面：
构图、焦段和人物调度由杨德昌视觉语法控制，
夜景色彩与影像质感仅使用王家卫视觉语法。
最后一名乘客站在已经关闭的售票窗口旁等待。
```

### 让 Skill 自动选择导演语法

```text
用 $cinematic-director-frame 为下面的场景选择合适的导演视觉语法：
清晨，护士回到空荡荡的公寓，发现昨天的早餐没有被动过。
在镜头卡中解释选择理由。
```

## 输出内容

每次运行会返回：

1. 一张生成的电影画面；
2. 包含导演转译强度、构图、色彩、焦段、机位、光线、质感和比例的镜头卡；
3. 实际用于生成的五段式最终 Prompt；
4. 一句对画面中戏剧瞬间的解读。

## 导演参考画廊

画廊现已覆盖全部 24 位导演。最初的 12 张沿用“独自在火车站等待”的测试场景；后来新增的 12 位导演改用一组全新场景：节庆散场后的清晨，清洁工独自在空广场上，风吹起成排白纸灯笼，脚边只剩一盏红灯笼。

### 原始火车站测试场景

| | |
|---|---|
| **是枝裕和**<br>![是枝裕和](assets/reference-frames/hirokazu-koreeda.png) | **王家卫**<br>![王家卫](assets/reference-frames/wong-kar-wai.png) |
| **小津安二郎**<br>![小津安二郎](assets/reference-frames/yasujiro-ozu.png) | **杨德昌**<br>![杨德昌](assets/reference-frames/edward-yang.png) |
| **侯孝贤**<br>![侯孝贤](assets/reference-frames/hou-hsiao-hsien.png) | **朴赞郁**<br>![朴赞郁](assets/reference-frames/park-chan-wook.png) |
| **斯坦利·库布里克**<br>![斯坦利·库布里克](assets/reference-frames/stanley-kubrick.png) | **大卫·芬奇**<br>![大卫·芬奇](assets/reference-frames/david-fincher.png) |
| **韦斯·安德森**<br>![韦斯·安德森](assets/reference-frames/wes-anderson.png) | **克里斯托弗·诺兰**<br>![克里斯托弗·诺兰](assets/reference-frames/christopher-nolan.png) |
| **丹尼斯·维伦纽瓦**<br>![丹尼斯·维伦纽瓦](assets/reference-frames/denis-villeneuve.png) | **索菲亚·科波拉**<br>![索菲亚·科波拉](assets/reference-frames/sofia-coppola.png) |

### 新增节庆广场测试场景

| | |
|---|---|
| **黑泽明**<br>![黑泽明](assets/reference-frames/akira-kurosawa.png) | **安德烈·塔可夫斯基**<br>![安德烈·塔可夫斯基](assets/reference-frames/andrei-tarkovsky.png) |
| **英格玛·伯格曼**<br>![英格玛·伯格曼](assets/reference-frames/ingmar-bergman.png) | **费德里科·费里尼**<br>![费德里科·费里尼](assets/reference-frames/federico-fellini.png) |
| **阿尔弗雷德·希区柯克**<br>![阿尔弗雷德·希区柯克](assets/reference-frames/alfred-hitchcock.png) | **赛尔乔·莱昂内**<br>![赛尔乔·莱昂内](assets/reference-frames/sergio-leone.png) |
| **阿涅斯·瓦尔达**<br>![阿涅斯·瓦尔达](assets/reference-frames/agnes-varda.png) | **香特尔·阿克曼**<br>![香特尔·阿克曼](assets/reference-frames/chantal-akerman.png) |
| **奉俊昊**<br>![奉俊昊](assets/reference-frames/bong-joon-ho.png) | **佩德罗·阿莫多瓦**<br>![佩德罗·阿莫多瓦](assets/reference-frames/pedro-almodovar.png) |
| **泰伦斯·马力克**<br>![泰伦斯·马力克](assets/reference-frames/terrence-malick.png) | **张艺谋**<br>![张艺谋](assets/reference-frames/zhang-yimou.png) |

这些图片都是原创生成的视觉基准，用于比较导演语法，不应作为逐帧复制模板。

## 仓库结构

```text
cinematic-director-frame/
├── SKILL.md
├── agents/openai.yaml
├── assets/reference-frames/
├── references/
│   ├── composition-geometry.md
│   ├── director-color-signatures.md
│   ├── director-grammars.md
│   ├── lens-optics-and-focus.md
│   ├── production-design-and-texture.md
│   ├── reference-gallery.md
│   └── style-amplification.md
└── scripts/crop_to_scope.py
```

## 作者与社交媒体

作者：深海

- 小红书：[**K同学**](https://www.xiaohongshu.com/user/profile/5f83eaa5000000000100457b)
- 抖音：[**Kismet**](https://www.douyin.com/user/MS4wLjABAAAAlna6iIIWJPHlo_9m0O0xwXwMkRuFT5DhVd7aixyTSxc)
- [X（Twitter）@mylittlecoka](https://x.com/mylittlecoka)
- 微信公众号：**LatentSpace成长小站**

<p align="center">
  <img src="assets/doc/latentspace-wechat-qrcode.png" width="640" alt="微信公众号 LatentSpace成长小站二维码" />
</p>