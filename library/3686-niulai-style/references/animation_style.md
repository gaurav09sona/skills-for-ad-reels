# 《牛来》动画内容风格参考（正片粗糙 3D 风 · v3）

> **适用范围**：生成《牛来》**正片实际画风**的静态或动态内容（截图风图片、视频片段、GIF 概念）。
> **核心原则**：这是网络出圈的"抽象+破损"梗画风。两大支柱：①造型荒诞抽象（物件拟人）；②模型破损（穿孔、坑洼、穿模、错位）。缺一不可。
> **v3 修订依据**（2026-08-16，多篇观众一手描述交叉验证）：
> - "脸上坑坑洼洼的，**建模都穿孔了**，粗糙到了极致，细看还有点恐怖"
> - "角色是**兽头人身**……长得像**山顶洞人**一样的两头牛"
> - "牛来像**红色板砖**、豹子像**土豆**、蛇像**被拉长的塑料袋**、狼像**哈士奇**"
> - "两头**毛绒公牛**站在森林里" / "**上坟的纸牛**建模都比这精致"
> - "**穿模、模型错位、贴图模糊**等低级 bug，**色块糊成一片**，**光影渲染几乎为零**"
> - "画质堪比**千禧年代 Flash 动画** / **早期引擎测试画面**"

## 1. 整体美术风格与视觉基调

- **技术形态**：低精度 3D 建模，观感 = "3D 新手入门 3 天的作业""未完成的测试版""早期游戏引擎测试画面""千禧年代 Flash 画质"。
- **两大记忆点**：
  1. **抽象**：角色是"物件感"的兽头人形，比例失调、五官错位，带微妙诡异感；
  2. **破损**：模型表面坑洼如月球环形山、破面穿孔露洞、部件错位、互相穿模、贴图糊成色块——这些"bug"不是要避免的误差，而是**风格本体**，必须主动生成。
- **写实/卡通比例**：约 1:9。想画写实却做不动，卡在"既不可爱也不写实"的诡异中间态。
- **质感基调**：廉价、刺眼、塑料感厚重、认真而质朴；画面时常"崩坏"。

## 2. 色彩体系

- **主色调**：高饱和纯色平涂，每个场景仅 2-3 个主色块（绿草平地/蓝天/土黄牛）。
- **贴图（关键）**：模糊低分辨率，**颜色糊成一片色块**，无细节纹理；同种物体共用一张贴图仅缩放复用；豹纹等花纹像直接 P 上去的贴花。
- **饱和度与对比**：饱和度高、对比生硬、无过渡渐变；无后期调色统一感。
- **光影渲染**：**几乎为零**——像 3D 软件未打光的默认视口直接截图。

## 3. 角色设计（v3 按网友一手比喻精确化）

### 3.1 身体形态——"物件拟人"
- **整体**：兽头人身的**直立人形**，像**山顶洞人**一样僵硬站立；躯干是**板砖/方块状的简陋玩偶身体**，材质像**廉价毛绒公仔或纸扎玩偶**（上坟纸牛感）；四肢短粗、无关节细节。
- **主角牛来**：**红色板砖**般的方块躯干，头顶两只简易小犄角，通体土黄/砖红色纯色平涂。
- **豹子"豹拉"**：像一颗**土豆**，圆润肿块状身体，豹纹像贴纸贴纸片般平铺。
- **草蛇**：像**被拉长的塑料袋**，身子笔直立起爬行，姿态诡异。
- **狼群**：长得像**哈士奇/狗**的克隆个体（三只一模一样），完全不出"狼"的威慑感。
- **牛群路人**：长得像**猪**的粗糙牛形，复制粘贴克隆。
- **"可怕生物"**：直接就是**两个硕大的方块建模**。
- **共性**：所有角色共用同一套人形躯干逻辑，仅换头换色；零服装、零道具、零装饰。

### 3.2 头部与五官
- 兽头上生硬拼接**人脸般的五官**：写实感的人眼、人鼻、人嘴直接长在兽头表面，像**人皮面具**套在动物头上。
- **表情**：面具般僵硬、呆滞空洞、似笑非笑；口型不动或与台词不同步。
- **云雀**：粗糙小鸟模型，有惊悚的**全屏巨眼特写**。

### 3.3 模型破损（v3 核心强化）
- **脸和身体表面坑坑洼洼**，布满**月球环形山般的凹坑**。
- **破面穿孔**：模型表面有** literal 的洞**，能看到"内部是空的"。
- **部件错位**：犄角歪斜、五官位置漂移、肢体接缝错开。
- **互相穿模**：肢体穿透身体、脚陷进地面、物件穿插。
- **材质**：哑光塑料感/毛绒公仔感，无反射、无次表面散射、无毛发系统。

## 4. 场景设计

- **草原（主场景）**：空旷"大平地"纯绿色平面 + 远处几棵相同的"菜团子树"；无远景层次、无大气透视；著名画面 = 一群直立牛在**大平地上闲逛**。
- **森林**：粗糙深色树干 + 团状树冠，昏暗简陋。
- **荒漠**：土黄单一地貌，恶劣天气，雨丝是"白绳子"般成条垂落的几何体。
- **梦境**：龟裂地面、纯白雪山、克隆狼群夜袭、迁徙山河——全部用同样粗糙模型直给，无氛围渲染。
- **超现实奇观**：飞天神牛反重力过河、疾驰火车、全屏巨眼——荒诞但认真。
- **空间氛围**：无体积雾、无景深、无粒子，像舞台布景/引擎测试场景。

## 5. 光影处理

- **光照**：完全平光，**光影渲染几乎为零**，像未打光的默认视口渲染；无主光/补光/轮廓光。
- **阴影**：边缘生硬或干脆没有；曾有影子呈**马赛克状破损**的名场面。
- **特效**：几乎为零——雨=白色长条几何体，雪=简单白色面片；无粒子、无辉光、无体积光。

## 6. 动画表现（视频专用）

- **动作节奏**：严重卡顿，"一卡一卡的"，像 8-12 fps 逐帧播放或 **PPT 翻页**；无惯性、无重力；行走奔跑有明显**滑步感**；奔跑循环动画原样复用。
- **镜头语言**：固定机位/缓慢推拉为主；刻板运镜（绕石头转一圈再切回牛）；超长耐心镜头；突兀怪异特写。
- **转场**：硬切为主，偶发破图闪帧；梦境与现实直接切换。
- **表演**：口型不同步；台词朗诵式无情绪；角色"僵硬站立+嘴微动"。

## 7. 场景风格分类关键词

### 7.1 草原日常（名场面：大平地闲逛）
- 中文：空旷纯绿大平地，一群直立行走的牛形人闲逛，远处零星相同团子树，纯色蓝天，舞台布景感
- English：empty flat green plain, a herd of upright bipedal bovine humanoids idly wandering, a few identical blob trees in the distance, solid-color blue sky, stage-set feel

### 7.2 森林（毛绒公牛名场面）
- 中文：昏暗粗糙低模森林，深色圆柱树干加团状树冠，两只毛绒质感方块身体公牛站立对话
- English：dim crude low-poly forest, dark cylinder trunks with blob canopies, two plush-textured block-bodied bulls standing and talking

### 7.3 梦境危机（狼群/风雪/迁徙）
- 中文：夜蓝纯色背景，三只一模一样的哈士奇样克隆狼，相同个体迁徙狂奔，纯白雪原，无戏剧光影
- English：night-blue solid backdrop, three identical husky-like clone wolves, identical stampeding herd, flat-white snowfield, no dramatic lighting

### 7.4 奇幻/超现实
- 中文：飞天神牛反重力跃过河，全屏惊悚巨眼特写，疾驰火车，两个硕大方块"可怕生物"，荒诞梦境
- English：flying calf leaping over a river in defiance of gravity, horror giant-eye extreme close-up filling the screen, rushing train, two giant cube "monsters", absurd dreamlike imagery

### 7.5 荒漠与恶劣天气（开场）
- 中文：土黄荒漠，白绳状成条垂落的雨丝，面片状风雪，小鸟长途飞行长镜头
- English：ochre desert, rope-like white rain streaks hanging in rows, flat snow planes, small bird long-flight shot

## 8. 提示词模板

### 8.1 生图 · 正向提示词

**固定风格段（中文 v3）**：
```
极其粗糙的业余3D渲染，角色是兽头人身的直立人形，躯干呈板砖方块状、像廉价毛绒公仔或纸扎玩偶，像山顶洞人一样僵硬站立，四肢短粗，兽头上生硬贴着人脸般的五官（人眼人鼻人嘴），像戴了张人皮面具，表情呆滞空洞，模型表面布满环形山般的坑洼凹洞，破面穿孔露出空洞，部件错位互相穿模，贴图模糊低分辨率、颜色糊成一片色块，厚重哑光塑料质感，完全平光无影、光影渲染几乎为零，高饱和刺眼配色，空旷平地布景极简，构图松散随意，千禧年代Flash动画或2000年代初游戏引擎测试画面质感，画面模糊低清像影院手机屏摄，国产低成本3D动画，廉价刺眼，荒诞怪诞，细看有点恐怖
```

**固定风格段（English v3）**：
```
extremely crude amateur 3D render, upright bipedal animal-headed humanoid characters with blocky brick-shaped bodies like cheap plush toys or papier-mache effigy figures, standing stiffly like cavemen, short stubby limbs, realistic human facial features (human eyes, nose, mouth) eerily pasted onto animal heads like a human-skin mask, blank hollow expressions, model surface covered in crater-like pits and bumps, broken mesh with literal holes punched through, parts misaligned and interpenetrating each other (clipping), blurry low-res textures with colors smeared into flat blocks, heavy matte plastic look, completely flat unlit shading with near-zero lighting and no shadows, garish oversaturated colors, empty flat ground with bare minimal stage-set scenery, loose careless composition, millennium-era Flash animation or early-2000s game engine test footage quality, blurry low-definition like a phone photo of a cinema screen, low-budget Chinese 3D cartoon, cheap and jarring, absurd uncanny, slightly creepy on closer look
```

**主体变量段示例**（配合物件比喻）：
- 牛来：`a brick-shaped ochre-red calf-headed humanoid with two tiny horns`（板砖状土红色牛头人）
- 豹拉：`a potato-shaped leopard humanoid with sticker-like rosette spots`（土豆状豹头人，豹纹像贴纸）
- 蛇：`a snake that looks like an elongated plastic bag, standing bolt upright`（塑料袋状蛇笔直立起）
- 狼群：`three identical husky-like clone wolves`（三只一模一样的哈士奇样克隆狼）

**场景变量段**：按 7.1-7.5 分类追加。

### 8.2 生图 · 负向提示词

中文（v3）：
```
精致渲染，电影级画质，8K超高清，细节丰富，皮克斯风格，迪士尼风格，疯狂动物城风格，日本动画风格，国风水墨，水墨海报风，写实照片感，PBR材质，毛发细节，柔光，体积光，电影布光，辉光光晕，景深，暗角，高级灰色调，专业三维渲染，商业大片质感，主角造型精美可爱，专业低多边形艺术，风格化卡通，干净拓扑，光滑完整无瑕疵的模型表面，讨喜的角色设计，柔和渐变天空，精心构图，四足动物，兽鼻兽嘴，卡通大眼，手工精致感
```

English（v3）：
```
polished render, cinematic quality, 8K, ultra-detailed, Pixar style, Disney style, Zootopia style, anime style, Chinese ink-wash painting, photorealistic, PBR materials, fur detail, soft lighting, volumetric lighting, cinematic lighting, bloom, glow, depth of field, vignette, professional 3D rendering, blockbuster AAA quality, refined cute character design, professional low-poly art, stylized cartoon, clean topology, smooth flawless seamless model surface, appealing character design, soft gradient sky, careful composition, quadruped animals, animal snout, big cartoon eyes, artisanal craftsmanship
```

> ⚠️ 注意：**"干净拓扑 / clean topology" 与 "光滑完整无瑕疵表面 / smooth flawless surface" 是 v3 新增的关键负向词**——防止生图模型自动"修复"破损，这是还原度流失的最大原因。
> ⚠️ "国风水墨 / ink-wash" 必须保留在负向，避免与海报风混淆。

### 8.3 生视频 · 补充提示词

中文追加：
```
动作一卡一卡严重卡顿，像低帧率逐帧播放或PPT翻页，滑步，循环奔跑动画原样复用，无惯性无重量感，僵硬机械转身，角色站立说话嘴部微动口型不同步，固定机位或缓慢推拉，镜头绕物体旋转一周，硬切转场，肢体频繁穿模穿透身体，画面质朴认真不带炫技
```

English追加：
```
severely stuttering jerky movement like low-framerate step animation or PowerPoint slides, feet sliding, reused looping run cycle, no inertia no weight, rigid robotic turning, characters standing stiffly talking with mismatched lip-sync, static camera or slow dolly, camera orbiting an object once, hard cuts, limbs frequently clipping through bodies, earnest unpolished presentation
```

### 8.4 使用说明

1. **拼接顺序**：固定风格段 + 主体变量段（物件比喻）+ 场景变量段 +（视频）动作/镜头段。
2. **破损感是风格本体**：若生成结果"太干净"，优先检查负向词里是否带 `smooth flawless surface / clean topology`，并在正向里加重 `broken mesh with holes, crater-like pits, clipping`。
3. **还原度校准**：
   - 结果太精致 → 加重 `amateur, engine test footage, flat unlit`；
   - 结果太恐怖 → 减弱 `slightly creepy`，保留 `blank hollow expressions`；
   - 破损不足 → 把 `broken mesh with literal holes` 提到提示词最前面（生图模型对靠前词权重更高）。
4. **多次采样筛选**：破损位置与形状随机性强，建议一次生成 2-4 张取最还原者。
5. **图生图模式**：用正片屏摄截图作参考图并调高 input_fidelity，是稳定还原"人脸贴兽头 + 穿孔"的最高效方式。
6. **避免侵权**：生成通用低模兽头人形象，不复刻官方剧照具体画面。
