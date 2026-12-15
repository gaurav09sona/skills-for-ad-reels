# 英文绘本动画生成 skill

> 把一份故事分镜 JSON 变成一条可发布的竖版英文绘本视频：
> **分镜 → 插画 → 英文旁白 → Ken Burns 运镜 → 逐句同步字幕 → 品牌角标 → 成片 MP4**
>
> 产出：720×1280 竖版，画面 + 英文旁白（神经语音）+ 硬字幕 + 左上角 logo，直接可发小红书/视频号/YouTube Shorts。

微信交流：**15010148141**

---

## 成片效果

每个故事 5–6 页，每页：插画做推/拉交替的 Ken Burns 运镜，页面时长自动匹配旁白长度，英文字幕按句切分、随旁白逐句出现，白色字体深色描边（Chalkboard SE 手写体，macOS 自带）。

三个版本一次产出：

| 文件 | 内容 |
|---|---|
| `<id>-final.mp4` | 无字幕母片 |
| `<id>-subtitled.mp4` | +烧录字幕 |
| `<id>-branded.mp4` | **+logo 角标（发布版）** |

## 目录结构

```
english-picturebook-animation/
├── SKILL.md                    # Agent Skill 入口（英文，可被 AI Agent 直接加载）
├── README.md                   # 本文件：完整 SOP
├── scripts/
│   ├── make-voice.py           # edge-tts 旁白生成（免费，无需任何 API key）
│   ├── make-video.py           # 一条命令出片（运镜+混音+字幕+logo）
│   └── make-logo.py            # 黑底白字 logo → 透明 PNG + 深色描边
└── examples/
    └── stories.example.json    # 分镜格式示例
```

## 环境要求（2 分钟装完）

```bash
pip install edge-tts pillow        # 旁白 + logo 处理
brew install ffmpeg                # macOS；Linux 用 apt install ffmpeg
```

无需任何 API Key。旁白用 edge-tts（微软神经语音，免费）；插画用你自己的生图通道。

## 快速开始

```bash
# 1. 准备项目目录
mkdir my-books && cd my-books
cp /path/to/english-picturebook-animation/scripts . -r
cp examples/stories.example.json stories.json   # 改成你自己的故事

# 2. 按 stories.json 里的 image_prompt 生成插画（见下文），存到
#    <book_id>/png/p01.png ~ pNN.png（9:16 竖图）

# 3. 生成旁白（免费）
python scripts/make-voice.py --story my_story

# 4. 一条命令出片
python scripts/make-video.py --story my_story
# => my_story/my_story-branded.mp4 发布版
```

> 在项目目录下运行脚本（目录里要有 `stories.json`）；也可用环境变量 `BOOKS_DIR` 指定。ffmpeg 不在 PATH 时用 `FFMPEG=/path/to/ffmpeg FFPROBE=/path/to/ffprobe python ...`。

## 插画生成（关键：角色一致性）

推荐 [WorkRally](https://workrally.qq.com) 的 MCP 生图（`canvas_generate_image`，9:16）或任意文生图服务，要点：

1. **风格锚句**：每张提示词开头用同一段风格描述（示例）：
   > cute children's cartoon illustration, soft glossy vector style with gentle 3D shading, vibrant candy colors, rounded chubby shapes, clean simple background, no text, no words, no watermark

2. **角色锚句**：每个角色固定一句完整外形描述（颜色/角/围巾/花纹…），**每页原样复述**，这是跨页一致性的核心。群体角色用配件区分（大熊绿马甲/中熊黄围裙/小熊红围巾）。
3. **结局页单独写清画面状态**，避免和前一页雷同。
4. 批量下载后**必做 md5 去重**：
   ```bash
   md5 <book_id>/png/*.png | awk '{print $NF}' | sort | uniq -d   # 必须无输出
   ```

## 分镜 JSON 格式

见 `examples/stories.example.json`。每页三个字段：

```jsonc
{
  "page": 1,
  "scene": "场景名（给自己看）",
  "image_prompt": "风格锚句 + 场景描述（喂给生图模型）",
  "narration": "2-4 句英文旁白，8-15 秒/页（edge-tts 朗读）"
}
```

时长参考：edge-tts 默认语速下约 2.2 词/秒，**6 页 × 20 词 ≈ 60 秒成片**。

## 可调参数（都在 `scripts/make-video.py` 顶部）

| 参数 | 默认 | 说明 |
|---|---|---|
| `FONT` | Chalkboard SE Bold | 字幕字体（Windows 可改 Comic Sans MS） |
| `FS / OUTL / SHAD` | 50 / 4 / 1 | 字号/描边/阴影（PlayRes 720×1280 像素） |
| `MARGIN_V / MARGIN_LR` | 110 / 55 | 字幕底部边距/左右边距 |
| `LOGO_X / LOGO_Y / LOGO_W` | 30 / 40 / 206 | logo 位置与宽度 |
| `LEAD / TAIL / MIN_DUR` | 0.3 / 0.8 / 4.0 | 每页旁白前后留白/最短页长 |

旁白音色换着玩：`python scripts/make-voice.py --voice en-GB-SoniaNeural --rate=-10%`
（美音女 AriaNeural / 英音女 SoniaNeural / 美音男 GuyNeural / 童声 AnaNeural）

## Logo 角标（可选）

放一张黑底白字 logo（webp/png 均可）到项目目录：

```bash
python scripts/make-logo.py logo.png
# => logo_alpha.png（自动黑底转透明 + 深色半透明描边，浅色画面也清晰）
```

`make-video.py` 检测到 `logo_alpha.png` 就自动出 branded 版；没有则跳过 logo 步骤。

## 踩坑清单（全部实测踩过，帮你省时间）

1. **字幕必须用显式 ASS 烧录**（脚本已内置，声明 `PlayResX:720/PlayResY:1280`）。不要用 ffmpeg `subtitles` 滤镜的 force_style——libass 默认按 288 高度解释字号，字幕会巨大且跑到画面中部。
2. **edge-tts 7.x 不返回词级时间戳**。脚本用「按标点切短句 + 字符比例分配时间轴」替代，误差 <0.3s。
3. **zoompan 语法**：zoom-out 必须写 `if(lte(on,1),1.12,max(zoom-step,1.0))`（zoom 初值是 1，直接减永远等于 1）。脚本已处理。
4. **白色 logo 在浅色画面上会消失**——必须加深色描边，`make-logo.py` 已内置。
5. **AI 生图提示词必须带** `no text, no words, no watermark`，否则画面出现乱码文字。
6. **zsh 通配符坑**：`rm -f /tmp/*.jpg` 在目录为空时报 no matches 并中断整条命令，批处理脚本注意。

## License

MIT

## 联系

微信：**15010148141**（注明「绘本动画」）
