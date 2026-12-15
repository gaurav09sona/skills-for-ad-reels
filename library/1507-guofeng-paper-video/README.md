# 国风纸片动画 · Remotion 风格资产库 + 制作流程 Skill

用写代码的方式做「国风纸片拼贴动画」——把一首诗 / 一个成语拆成一张张白描纸片，叠在墨线山水上、点一枚朱红印章，全程 `npm run render` 一条命令出带声成片，**不进剪辑软件**。

这个仓库不是"一条做好的片"，是**一套可复用的国风风格 + 一份教 AI 照着做新片的流程**：

- **风格资产**（`style/` + `src/components`、`src/style`、`src/lib`）——跟具体故事解耦的视觉 DNA、色卡、纸片规范、图层运动预设、提示词模板。
- **制作流程 Skill**（[`SKILL.md`](SKILL.md)）——给 Claude Code / Codex 读，它用这套风格从零搭你自己的一条片。
- **演示**（`src/examples/`）——《守株待兔》（25.5 秒）和《江雪》（88 秒）是两条完整的 1920×1080 案例，分别展示成语叙事和古诗意境；它们给你参考结构，不是产品本体。

![守株待兔演示](docs/preview.png)

![江雪演示](docs/preview-jiang-xue.png)

## 两种用法

1. **先跑通演示**：`npm run render` 出《守株待兔》，`npm run render:jiang-xue` 出《江雪》，`npm run studio` 可以逐帧查看两条 composition。
2. **给一首诗 / 一个成语，出你自己的片**：打开 [`SKILL.md`](SKILL.md)，跟着模式 B 的六步走（读风格 → 分镜 → 生成纸片 → 搭 composition → MiniMax 配音 → render）。每步都有能直接对 AI 说的提示词。

> 面向**会用 AI 写代码（Claude Code / Codex）、但不想碰剪辑**的人。你负责把需求说清楚，AI 去改文件和参数，你在预览里看效果——改的是"需求"，不是一帧帧 K 帧。

## 可复用件清单

| 件 | 位置 | 干嘛 |
|---|---|---|
| `PaperCollageLayer` | `src/components/PaperCollageLayer.tsx` | ★核心：一张纸片的入场回弹 + 呼吸浮动 + 纸投影，你只填 spec |
| `FieldPlate` | `src/components/FieldPlate.tsx` | 背景大图层 + 推镜 + 干/暖色调 |
| `PaperTag` | `src/components/PaperTag.tsx` | 撕边纸标签（宋体大标题 + 小注） |
| `StoryCaption` | `src/components/StoryCaption.tsx` | 底部四向描边字幕 |
| `guofeng` / `C` | `src/style/palette.ts` | 国风色卡 token |
| `clamp` | `src/lib/anim.ts` | interpolate 两端钳住的简写 |

风格规则读 [`style/design.md`](style/design.md)；色卡 [`style/palette.md`](style/palette.md)；纸片怎么做 [`style/纸片素材规范.md`](style/纸片素材规范.md)；图层参数怎么填 [`style/分镜与图层规范.md`](style/分镜与图层规范.md)。

## 环境要求

- **Node.js** 18+（建议 20+）
- **ffmpeg**（仅 `npm run finalize` 做响度标准化时用到，可选）
- **中文字体（关键）**：宋体 `Songti SC`、楷体 `STKaiti`、苹方 `PingFang SC`。
  - macOS：开箱即用。
  - Windows / Linux / 云端：系统若没有这几个字体，中文会 fallback 走形（"中文零错字"这个优势就没了）。请安装，或在对应片子里把 `fontFamily` 改成你机器上的中文字体。

## 目录结构

```
SKILL.md                          ★ 制作流程：给诗/成语 → 用本风格出新片
style/                            ★ 可复用风格资产（文档）
  design.md                       国风视觉 DNA（palette / 构图 / 镜头 / 材质 / 禁用）
  palette.md                      色卡 HEX + 用途
  纸片素材规范.md                  透明白描纸片怎么生 + 抠边 + 命名
  分镜与图层规范.md                分镜节点 → 纸片清单 → 图层 spec
  prompts/                        01-分镜表 / 02-生成纸片 / 03-配音脚本 提示词模板
src/
  index.ts                        入口（registerRoot）
  Root.tsx                        注册 examples 里的成片（加新片在这加 <Composition />）
  style/palette.ts                ★ 国风色卡 token（guofeng / C）
  lib/anim.ts                     ★ clamp 助手
  components/                     ★ 可复用件
    PaperCollageLayer.tsx           纸片分层核心
    FieldPlate.tsx                  背景大图层
    PaperTag.tsx                    撕边纸标签
    StoryCaption.tsx                描边字幕
  examples/
    IdiomShouZhuDaiTu.tsx         演示片《守株待兔》：25.5 秒成语叙事
    PoemJiangXue.tsx               演示片《江雪》：88 秒古诗意境 + 读书人入画
public/
  style/idiom-shou-zhu-dai-tu/    演示片的背景大图 + layers/（纸片）
  style/poem-jiang-xue/           《江雪》的雪江背景、渔翁与读书人纸片
  audio/                          两条演示片的配音、音乐、音效和公共环境音
```

## 跑通两个演示

```bash
npm install
npm run studio                # 左侧可选 IdiomShouZhuDaiTu / PoemJiangXue
npm run render                # → 《守株待兔》（含声音，25.5 秒）
npm run render:jiang-xue      # → 《江雪》（含声音，88 秒）
npm run finalize              # 可选：《守株待兔》响度标准化
npm run finalize:jiang-xue    # 可选：《江雪》响度与色彩标准化
```

分步截图（对应视频节点）：

| 命令 | 帧 | 画面 |
|---|---|---|
| `npm run still:opening` | 84 | 农夫耕作开场 |
| `npm run still:impact` | 184 | 兔子撞树桩 |
| `npm run still:waiting` | 430 | 守株等待 |
| `npm run still:withered` | 550 | 田地荒芜 |
| `npm run still:moral` | 680 | 寓意落点 |

《江雪》的代表帧：

| 命令 | 帧 | 画面 |
|---|---:|---|
| `npm run still:jiang-xue:opening` | 72 | 读书人跌入雪景 |
| `npm run still:jiang-xue:footprints` | 500 | 脚印被雪覆盖 |
| `npm run still:jiang-xue:boat` | 900 | 江心发现孤舟 |
| `npm run still:jiang-xue:poem` | 1705 | 四句诗完整落入画面 |
| `npm run still:jiang-xue:end` | 2540 | 柳宗元《江雪》收束 |

## 素材来源与许可

- **代码**（`src/`、`style/`、配置）：MIT，见 [LICENSE](LICENSE)。
- **演示素材**（`public/` 下的图与音频、`docs/preview*.png`）：作者自制，**仅供学习本模板用法**；做你要对外发布的片子时，请按 [`style/纸片素材规范.md`](style/纸片素材规范.md) 换成你自己的素材，勿直接商用演示素材。
- 本仓库抽取自作者的国风视频生产实践。
