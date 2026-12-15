---
name: hometown-arc-film
description: 为一座城市、家乡或地域主题制作 20 秒商业级"圆弧万象"宣传片：37 个可识别的地方物件，Nano Banana 3 出 2K 静帧，Flow 里 Omni 图生视频并放大到 4K，逐字墨晕标题、朱红印章、冷暖结尾，最后给出各平台发布文案。用户要给家乡/城市/地区做宣传片、文旅短片、"中国·某地"圆弧片时使用。
---

# 家乡圆弧宣传片 · hometown-arc-film

这是《吉林·咫尺万象》实际跑通的流程。它建立在 `circular-world-film` 之上：沿用那套 20.08 秒 / 25fps / 502 帧 / 38 镜的锁定剪辑、原配乐和收尾上升轨迹，同时把它从"静帧推镜"升级成**每镜都是真视频、带名字、可商用质感**的城市片。

依赖：已安装 `circular-world-film`（提供 `assets/timeline.json` 和参考配乐，渲染脚本会自动找）。Python3 + numpy + opencv + Pillow + ffmpeg。

**模型不绑定**：下面用 Google Flow 举例，每一步只要求一种能力（见 [平替与未来模型](docs/providers.md)）。用户没有 Flow 时，换成他手上有的出图/图生视频工具；完全没有视频模型时走第 3 步的代码动效路线；不跑 Python 时按 [卡点表](docs/cut-list.md) 手剪。

## 0. 对标标准（先想清楚要赢在哪）

参考作品是 X 上的《中国·成都》：同一套 20 秒卡点，每镜写物件名（"红油火锅""金沙金面具"），熊猫后脑勺开场。要超过它：
- **一眼认出是这个地方**：37 个物件都要是本地人会说"这就是我们那儿"的东西，标签写"地名+物件"（"延边冷面""查干湖冬捕"），不写泛泛的"雪花""木头"。
- **每镜真的在动**：Omni 图生视频，不是代码推镜。
- **清晰**：2K 静帧 → 4K 放大 → 2K 母版。
- **字幕有设计**：逐字墨晕显现 + 英文副标题 + 朱红印章 + 冷暖结尾，而不是一行静态宋体。

## 1. 选题：37 个物件 + 一句话概念

读 [选题方法](references/subject-selection.md)。产出 `scene-bank.json`（结构见 `examples/jilin/scene-bank.json`），每镜：`label`（中文名，≤6 字）、`en`（英文小字）、`why`（为什么属于这里）、画面字段、`motion`（一句物理运动）。

- **scene01 是开场兼结尾**：选这座城最有辨识度的"后脑勺"——动物或物件的圆弧顶部，上方留天空/雾气给"中国·某地"。吉林用东北虎后脑勺（耳背白斑+落雪），成都用熊猫。
- 结尾文案两句，第二句里挑一个字做朱红强调色（吉林："冷是底色 / 暖是吉林"，强调"暖"）。
- 颜色按 circular-world-film 的槽位走：前段冷/暗，中段浓烈多变，后段红黄蓝交替。

## 2. 出 2K 静帧（Google Flow · Nano Banana 3）

`python scripts/build_prompts.py --project P` 生成全部提示词（图片提示词统一带圆弧构图和"无文字"尾巴）。在 Flow 里：图片模式 · Nano Banana 3 · **2K** · 16:9 · 思考等级**高** · **x2**（出图不耗点数，两张挑一张）。

操作细节、限流、坑都在 [Flow 操作手册](references/flow-playbook.md)。挑图标准：大圆弧填满下半部、上方干净、主体一眼认得出、没有字。常见翻车与改法见 [提示词配方](references/prompt-recipes.md)。

## 3. 图生视频（Flow · Omni 1.2 Flash）

图片卡片菜单 →「生成动画」→ 帧模式 · Omni 1.2 Flash · 720p · **3 秒**（scene01 用 **8 秒**，结尾要用 4.08 秒）· x1。每段 9 点（8 秒 24 点）。运动提示词 = 一句具体物理动作 + 固定尾巴（锁机位、极慢推近、不加新物体、不变形）。

**没有图生视频模型**：把选好的静帧存成 `P/images/sceneNN.png`，scene-bank 里填 `fx`（snow/shimmer/glint/steam/motes/drift），运行 `python scripts/stills_to_clips.py --project P` 生成代码动效片段，然后直接跳到第 5 步。

## 4. 放大到 4K 并下载

视频页 → 下载 →「4K 已高清重塑」（Ultra 每段 50 点）。**Flow 同一时间只处理一个高清重塑**，必须等上一段下载完成再点下一段，否则后面的会被静默丢弃。Claude 内置浏览器下载会弹保存框，自动化请用 Claude in Chrome（关掉"下载前询问"）或交给本机智能体（Antigravity 等）——交接模板见 [Flow 操作手册](references/flow-playbook.md)。全部存成 `P/clips/scene01.mp4 … scene37.mp4`。

## 5. 逐镜检查，选运动窗口

`python scripts/clip_sheet.py --project P --out sheet.jpg` 看每段 4 个时间点。给每镜在 scene-bank 里填 `offset`（秒）：选动作最好看、没变形、没有新东西挡住标题带的那一段。经验：
- 大多数 3 秒片动作集中在 1.0–2.0 秒；镜头只用 0.2–1.3 秒，所以 offset 通常 0.7–1.7。
- 长片 5 秒以后容易变形（吉林老虎 6 秒后耳朵变形）→ scene01 用 `offset`/`closing_offset` ≈ 0.2。
- 主体抬头进标题区时，单独设 `label_y`（吉林丹顶鹤设 95）。
- Omni 偶尔自己加东西（吉林壁画加了一支火把）：好看就留，挑火把在画面边缘的窗口。

## 6. 渲染

在 `P/film.json` 写标题、印章、结尾、字体（见 `examples/jilin/film.json`），然后：

```sh
python scripts/render_film.py --project P --out P/out/film_2K.mp4 --frames 31,140,470,501   # 先看关键帧
python scripts/render_film.py --project P --out P/out/film_2K.mp4                          # 全片 2560x1440
```

输出 2560×1440 / 25fps / 502 帧 / 20.08 秒 + 原配乐。再按需转 1080p（发朋友圈/视频号）、720p 预览。字幕设计和参数见 [字幕与印章](references/typography.md)。

验收：37 个切点全部落在 timeline 上、无黑帧、每镜内部有真实运动、标题全部可读（短镜头 40% 时长内显现完）。

## 7. 发布

见 [发布文案](references/publishing.md)：视频号/朋友圈/小红书/X 模板、置顶"答案"评论、@ 谁（吉林是"悠游吉林"，不是"吉林文旅"——先搜对官方账号名）、AI 生成标注、模型署名只写真正用到的。

## 预算参考（吉林实测）

Nano Banana 3 出图 0 点；视频约 350 点；37 段 4K 放大 1850 点；合计约 2200 Flow 点数。时间：出图约 15 分钟，视频约 10 分钟，4K 下载约 15 分钟（交给本机智能体并行时），渲染 7 分钟。
