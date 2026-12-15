# Visual-Genre Taxonomy

从参考语料提炼出的命名 genre 目录（一套大型 generative visual-style library，加上一组保存的 angelcore/hyperpop reels）。每个名称实际上都是一个**完整 prompt-and-grade preset**：选择一个，就同时继承它的 palette、texture、lighting 和 subject matter。

把它当选择器使用。选择**一个 primary** genre，最多再加**一个 accent**。主 `SKILL.md` 会把这些归入 families，并映射到当前 music-video project。

## Families and members

### Ethereal / divine — *失重、神圣、发光、柔软*

- **spiritualism** — 宗教图像、光环、god-rays、devotional
- **glacial folk** — 冷蓝 + 骨白、晶体感、极简、平静
- **beacons** — 黑暗中的单一光源、信号、希望
- **zen core** — 留白、静止、平衡、低饱和
- **fairy tale** — 故事书、插画感、柔软魔法
- **cozy blanket** — 温暖、触觉、soft-focus 舒适感

### Hyperpop / Y2K-cyber — *亮面、铬、霓虹、kawaii-cyber*

- **cyberdelia** — 迷幻 cyber、高饱和、融化的数字感
- **acid house** — rave graphics、笑脸、高饱和 acid color
- **acid nora** — acid-toned painterly、扭曲
- **neo aggressano** — aggressive maximal hyperpop、冲突色彩
- **new liquid** — 湿润铬、液态金属、亮面反射
- **8-bit / pixel** — 复古游戏像素、dithered、lo-fi digital

### Dark / occult — *高对比、不祥、颗粒*

- **dark academia** — 阴郁学术、sepia、烛光、gothic
- **smoke nostalgia** — 朦胧、烟雾、褪色记忆
- **communist core** — 红星、宣传海报、强烈红/黑
- **abstract tech** — schematic、冷感、技术抽象
- **microzoathic** — 奇异有机暗色显微形态

### Retro / print — *扁平、图形、halftone、怀旧*

- **retro surfers** — 60s–70s 冲浪、日晒褪色、海滩感
- **art deco** — 几何金色、1920s 优雅、对称
- **adventure pulp** — pulp comic covers、戏剧化、复古
- **classic advertising** — mid-century 广告插画
- **magazine collage** — 剪纸、editorial collage、多层
- **bumper stickers** — sticker-bomb、kitsch、多层贴纸
- **retro print / riso** — 有限调色 print、halftone、套印错位
- **neo lisboa** — tiled、azulejo-inspired、Mediterranean print
- **factory pomo** — 后现代工业图形
- **2026 austurbano** — 近未来都市 editorial

### Organic / textural — *触觉、macro、编织、湿润*

- **microbiology core** — 细胞、micro-organic、petri textures
- **weaving patterns** — 编织纤维、textile、interlace
- **fruitage retro** — 水果/农产品、高饱和、亮面 still-life
- **pacific punk wave** — 湿润、海洋感、washed graphic
- **shape design** — 大胆扁平形状、Bauhaus-ish forms
- **colour fusion** — 混合渐变、color-field

### Systemic / data — *网格、生成式、schematic*

- **numbers** — 数字排版、ledgers、counting
- **mazes** — 迷宫、路径、grid puzzle
- **code web** — node graphs、network、connections
- **heatmap** — thermal color mapping、data gradients
- **the builds** — constructed/blueprint、architectural systems
- **multilayer** — 堆叠透明层、depth
- **scrapbooking** — assembled keepsakes、layered ephemera

### Cultural / kitsch — *响亮、具体、referential*

- **catholic kitsch** — devotional kitsch、gilded saints
- **mexendero / megadero / cubanista** — Latin-American vernacular graphic
- **asian chic / asian store** — East-Asian retail/pop vernacular
- **battle of culture** — 冲突文化 motifs
- **premium brands** — luxury packaging、精致商业感
- **pro collectibles** — trading-card / collectible framing
- **diaper design / suburbia / ivy league / sharp preppy** — Americana suburban/preppy
- **carnival difference** — festival、maximal celebration
- **men x soft club / faces** — portrait-forward、soft club
- **gomu / proteum aero / ice core / visual hex / vidcoms / anti-ai / photo-first** — 观察到的杂项 presets

> 某些 preset 名称的精确拼写/归属来自低分辨率屏幕帧转写，可能与源应用标签略有差异。**families** 才是稳定、可复用层；单个名称应作为 inspiration tags，而不是 canonical IDs。

## 如何把 genre 当 preset 使用

1. 选择符合该段落 emotional job 的 genre（见 `SKILL.md` 中的 shot plan）。
2. 组合 *its palette + its texture + its subject*，翻译成 fal.ai prompt，然后追加项目全局 suffix（`9:16, cinematic, film grain, volumetric light, no text`）。
3. 保留一个 accent color；渲染 6–10 张；保留 2–3 张。
4. 单个 section 内不要混合超过 primary + one accent，否则剪辑会失去一致性。
