# stage.json 字段

`assets/stage/index.html` 在启动时同步读取同目录 `stage.json`，缺省字段使用模板内置值（示例角色）。

```json
{
  "title": ["RHYTHM", "DRAGON"],
  "subtitle": "EUCLID / DANCE",
  "bpm": 120,
  "barsPerSection": 4,
  "video": "dancer.mp4",
  "poster": "poster.png",
  "sections": [
    {"name": "INTRO", "kick": [3, 8, 0], "snare": null, "hat": [4, 16, 2], "bass": false,
     "cap": "E(3,8)：把 3 个鼓点尽量均匀地放进 8 格 —— 这就是 Tresillo。"}
  ]
}
```

- `kick` / `snare` / `hat`：欧几里得节奏 `[k, n, rotation]`，k 个击打均匀放进 n 格；n 必须整除 16（4、8、16）。`null` 表示该段不出这件乐器。表盘多边形和公式 `E(k,n)` 取自 `kick`。
- `bass`：该段是否在底鼓上加贝斯（A1 A1 C2 G1 每小节一个音）。
- `cap`：该段字幕，段落切换 0.45 秒后淡入。
- 最后一个段落的最后一小节只在第一拍出声，作为收尾。
- **循环时长** = `barsPerSection × 段数 × 16 × (60 / bpm / 4)` 秒。默认 4×5×16×0.125 = 40 秒。舞蹈视频应拼成同样长度（`join_clips.py --length`），否则 `render.mjs` 会警告并循环。
- `video` 加载失败时显示 `poster` 静态图（带鼓点轻微弹跳）。

## 常用节奏型

| 名称 | E(k,n) | 说明 |
|---|---|---|
| Tresillo | E(3,8) | 古巴/雷鬼动、流行最常见 |
| Cinquillo | E(5,8) | 古巴 |
| 桑巴骨架 | E(7,16) | 巴西 |
| Bossa nova | E(5,16) | |
| 四踩 | E(4,16) | 电子乐 four-on-the-floor |

## 配色与布局

配色在 `index.html` 顶部 CSS 变量：`--ice`、`--lav`、`--acc`、`--hot`。换角色时按角色主色调整（白紫角色 → 冰蓝/淡紫；黑红角色 → 橙色，接近原 Rhythm Girl 帖子）。舞台为 1600×900 逻辑尺寸，等比缩放；人物位于 x=1000、高 600px。做 9:16 竖版需要重新排 HUD，不只是改导出尺寸。
