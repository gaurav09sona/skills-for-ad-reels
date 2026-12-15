# 提示词配方

## 图片提示词结构
`Subject: <主体与圆弧怎么形成>. <材质微观细节> Upper background: <上方纯净背景色>. Light: <光>. ` + 固定尾巴（`scripts/build_prompts.py` 里的 IMAGE_TAIL）。

写主体的规则：
- 说清楚**是哪个部位构成圆弧**："the broad rounded top of its head and neck forms the arc"、"the cut cross-section dome rising as a broad arc"。
- 物件前面加地名/身份："a halved Yanbian apple-pear (苹果梨)"、"Songhua stone inkstone (松花石砚)"——中文括注有助于模型认对东西，不会被画成文字。
- 材质写可触摸的细节：毛尖逆光、釉面开片、冰里的气泡、丝线、铜锈。
- 背景写一个纯色/大虚化环境，给标题留位置；颜色按槽位安排（见 circular-world-film 的 contact sheet）。
- 不要让模型写字：提到书法、印刷、文字类物件（满文雕版等）会出伪文字，换成别的物件。

## 运动提示词结构
`<一句具体物理动作>.` + 固定尾巴（MOTION_TAIL：锁机位、极慢推近、圆弧和构图不变、上方干净、不加新物体、不变形）。

好用的动作类型：
| 类型 | 例子 |
|---|---|
| 粒子 | 雪花飘落落在树皮上；萤火虫在稻穗上方飘 |
| 液体 | 一滴水落入砚池荡开涟漪；果汁珠慢慢变大流下；冷面汤里冰碴浮动 |
| 光 | 一道柔光沿车漆/铜镜边缘滑过；光在冰面里折射流动 |
| 生命 | 老虎缓慢呼吸、毛被风吹、耳朵抖一下（明确写"不转头"）；丹顶鹤慢慢抬头 |
| 织物/纤维 | 大花布被风轻轻掀动；草纤维飘起 |
| 蒸汽 | 刚蒸好的粘豆包冒热气 |
| 机械 | 二人转手绢在指尖持续旋转；胶片盘缓慢转动；网从冰里拽起、鱼在翻 |

## 吉林实测翻车 & 改法
| 问题 | 原因 | 改法 |
|---|---|---|
| 丹顶鹤变成"红点小山" | 只写了头部局部，模型抽象化 | 改成"从背后看鹤的白色背羽构成圆弧，弧顶露出细长脖子和红顶" |
| 嘎拉哈像生肉 | 骨头+红色染料被理解成肉 | 写明 "clean, smooth, polished… like old toys… absolutely no meat, no blood" |
| 红旗轿车认不出 | 不让出现车标，只剩黑色车顶 | 能接受；想更强可换"红旗车头的立标轮廓（无字）"或换物件 |
| 壁画镜头冒出火把 | 写了 torchlight，Omni 把光源具象化 | 好看就留，选火把在画面边缘的窗口；不想要就写 "warm light only, no visible torch" |
| 老虎 6 秒后耳朵变形 | 长片后半段易崩 | 开场/结尾只用前 4.3 秒 |
| 屋脊"吹雪"像冒烟 | 雪雾被理解成烟 | 写 "fine sparkling snow crystals" 而不是 snow blowing |
| Astra/Codex 版画面发糊 | 1672px 原图 + 后期放大 | 改用 Nano Banana 3 原生 2K + 视频 4K 放大 |
