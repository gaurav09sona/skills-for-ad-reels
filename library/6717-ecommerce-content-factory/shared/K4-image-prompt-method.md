# K4 · 图像提示词方法论（词库 + 50技法 + 五法则 + 设计原理 + 风格词典 + 中英双语）

> 电商内容工厂 · 知识底座模块。按需由引擎加载，非预载。


<!-- ===== 来源平移：shared/ai-image-prompt-methodology.md ===== -->

## AI图像提示词方法论 v1.0

> **定位**：E5自然语言提示词引擎 + E5 JSON编译引擎的共用知识底座
> **性质**：纯知识库，不含格式逻辑和输出模板——格式由调用引擎决定
> **加载规则**：E5必须加载全部章节；E2/E6按需加载§1词库+§3法则

---

## §1 视觉控制词库

> 分类速查表。两个引擎在构建提示词时从此处选取精准控制词。
> 词库中英文混用是刻意的——英文词源在AI图像工具中响应精度更高（见§3源语言法则）。

### 1.1 风格词库

**摄影类（18种）**

| 中文 | 英文/推荐用词 | 适用场景 |
|------|-------------|---------|
| 古风摄影 | Chinese ancient style photography | 汉服/国风人像 |
| CCD | CCD camera aesthetic | 复古胶片感 |
| 柯达拍摄 | Kodak film look | 暖色胶片质感 |
| 胶片 | film photography | 通用胶片风格 |
| 人文摄影 | humanitarian photography | 纪实/街头人文 |
| 户外摄影 | outdoor photography | 自然风光人像 |
| 富士拍摄 | Fujifilm look | 清淡日系色调 |
| 单色摄影 | monochrome photography | 黑白/单色艺术 |
| 小清新 | fresh and airy | 明亮通透日系 |
| 写真摄影 | portrait photography | 人像写真 |
| fashion photograph | fashion photograph | 时尚杂志风 |
| 街头摄影 | street photography | 城市抓拍 |
| 老照片 | vintage photograph | 旧时光质感 |
| 汽车摄影 | automotive photography | 汽车商业拍摄 |
| 夜景摄影 | night photography | 城市/星空夜景 |
| 风景摄影 | landscape photography | 自然风光 |
| 纪实摄影 | documentary photography | 真实事件记录 |
| 城市摄影 | urban photography | 城市建筑/街景 |

**潮流类（20种）**

Riso / 皮影 / 盲盒 / 故障风(glitch art) / 分格漫画 / Q版 / 美式复古 / BJD / 千禧(Y2K) / 国风 / 魂系游戏(souls-like) / 蒸汽朋克(steampunk) / 波西米亚(bohemian) / 黑暗恐怖(dark horror) / 中世纪(medieval) / 超级英雄 / 蜡笔画(crayon drawing) / 90年代游戏(90s retro game) / 港风(Hong Kong retro) / 赛博朋克(cyberpunk)

**艺术类（20种）**

| 东方 | 西方 |
|------|------|
| 山水画 / 皴法 | 文艺复兴(Renaissance) |
| 花鸟画 | 巴洛克(Baroque) |
| 仕女图 | 新古典主义(Neoclassicism) |
| 绢本画 | 古典主义(Classicism) |
| 工笔风 | 象征主义(Symbolism) |
| 浮世绘(ukiyo-e) | 洛可可(Rococo) |
| 水墨(ink wash) | 印象派(Impressionism) |
| — | 超写实主义(Hyperrealism) |
| — | 立体主义(Cubism) |
| — | 孟菲斯(Memphis) |

其他：浮雕(relief) / 大师素描(master sketch) / 速写(quick sketch) / 雕塑(sculpture) / 肖像画(portrait painting) / 拼贴艺术(collage) / 大师版画(master print)

**热门风格（9种）**

古早风 / 民国 / 虚幻引擎5(Unreal Engine 5) / 克苏鲁(Cthulhu) / 新艺术(Art Nouveau) / 构成主义(Constructivism) / 抽象主义(Abstractionism) / 电影质感(cinematic) / 定格动画(stop motion)

---

### 1.2 美学控制词库

**光影（18种）**

| 中文 | 英文（推荐用词） | 效果说明 |
|------|----------------|---------|
| 逆光 | backlighting | 主体轮廓发光，戏剧性 |
| 侧光 | side lighting | 明暗分割，立体感 |
| 侧逆光 | rim light | 边缘高光，空间分离 |
| 柔光 | soft lighting | 均匀无硬影，柔和 |
| 夕阳 | golden hour | 暖黄色调，浪漫 |
| 剪影 | silhouette | 纯黑主体+亮背景 |
| 光影斑驳 | dappled light | 树叶/窗帘透光碎影 |
| 轮廓光 | contour light | 强调主体边缘 |
| 顶光 | top lighting | 头顶光源，戏剧/神秘 |
| 窗光 | window light | 自然室内侧光 |
| 发丝光 | hair light | 头发边缘高光 |
| 自发光 | self-illumination | 主体自身发光 |
| 火光 | firelight | 暖橙跳动光源 |
| 底光 | under lighting | 底部向上，恐怖/科幻 |
| 舞台光 | stage lighting | 聚光灯效果 |
| 丁达尔光 | Tyndall effect / god rays | 光束穿透，神圣感 |
| 强光 | hard light | 硬边阴影，高对比 |
| 闪光灯 | flash | 正面直闪，时尚/纪实 |

**色调（8种）**

暖色调(warm tones) / 冷色调(cool tones) / 亮调(high-key) / 暗调(dark-toned, low-key) / 低对比(low contrast) / 高对比(high contrast) / 低饱和(desaturated) / 黑白(black and white)

**视角（8种）**

正面平视(front view, eye level) / 侧面视角(side view) / 背面视角(back view) / 斜侧视角(three-quarter view) / 俯视(overhead, high-angle shot) / 仰视(low-angle shot) / 四分之三侧(three-quarter) / 鸟瞰(bird's eye view)

**景别（7种）**

远景(wide shot) / 全景(full shot) / 中景(medium shot) / 近景(close-up) / 特写(close-up detail) / 大特写(extreme close-up) / 极端特写(macro close-up)

**构图**

居中构图(centered composition) / 包围式构图(enclosed composition) / 深景深(deep depth of field) / 浅景深(shallow depth of field) / 动态模糊(motion blur) / full body shot

---

### 1.3 材质词库

**纤维类**
sisal / 亚麻绳(hemp rope) / 灯芯绒(corduroy) / 亚麻布(linen) / wicker / 竹编(bamboo weave) / 棉花(cotton) / 草编(straw weave) / 牛仔布(denim) / 羊毛(wool) / lace / 薄纱(tulle)

**柔质类**
毛绒(plush) / felt(毛毡) / 海绵(sponge) / velvet(天鹅绒) / 泡沫(foam) / 超轻粘土(air dry clay) / 粘土(clay) / gel(凝胶)

**硬质类**
木头(wood) / 石头(stone) / 砖块(brick) / 水泥(cement) / 混凝土(concrete) / 大理石(marble) / 陶瓷(ceramic) / 石膏(plaster)

**金属/编织类**
金属(metal) / 沥青(asphalt) / wicker / 竹编(bamboo) / 藤编(rattan)

**透明/光泽类**
玻璃(glass) / 亚克力(acrylic) / 透明(transparent) / 树脂(resin) / 塑料(plastic)

**特殊效果类**
火山熔岩(volcanic lava) / 沙子(sand) / 颗粒纹理(grain texture) / 皮革(leather) / 羽毛(feather) / 植绒(flocking) / 磨砂(matte frosted)

---

### 1.4 人像控制词库

**美颜**：瘦脸(slim face) / 磨皮(skin smoothing) / 美白(skin brightening) / 祛斑(blemish removal)

**美妆**：口红(lipstick) / 腮红(blush) / 眉毛(eyebrow) / 眼妆(eye makeup) / 美瞳(colored contact lens) / 妆容(full makeup)

**表情**：微笑(smile) / 惊讶(surprised) / 怒视(angry glare) / 惊恐(frightened) / 害羞(shy)

**发型**：短发(short hair) / 中长发(medium length) / 长发(long hair) / 卷发(curly) / 波浪卷(wavy) / 高马尾(high ponytail) / 丸子头(top bun)

**换装**：明制汉服(Ming dynasty hanfu) / 欧式宫廷服饰(European court dress) / 和服(kimono) / JK / 旗袍(qipao) / 西装(suit)

**动作**：摸头发(touching hair) / 拿苹果(holding apple) / 坐在地上(sitting on ground) / 坐在沙发上(sitting on sofa)

---

### 1.5 海报控制词库

**字体风格**
手写(handwritten) / 书法(calligraphy) / 粗笔刷(bold brush) / 哥特(gothic) / 像素(pixel) / 粗黑(bold sans) / 创意字体(creative typeface)

**排版构图**
上下排版(top-bottom) / 左右排版(left-right) / 中心排版(centered) / 模块化排版(modular) / 四角构图(four-corner) / 对称排版(symmetrical) / 包围式排版(enclosed) / 对角线排版(diagonal) / 三分排版(rule of thirds) / 四宫格排版(four-grid)

**文字颜色**
红色 / 蓝色 / 紫色 / 糖果色(candy color) / 荧光色(fluorescent) / 镭射(holographic) / 蓝粉(blue-pink) / 渐变(gradient)

**文字材质**
云朵(cloud) / 液态金属(liquid metal) / 玉石(jade) / 玻璃(glass) / 气球(balloon) / 泡沫(foam) / 手撕纸(torn paper) / 涂鸦喷漆(graffiti spray paint)

---

## §2 50种图像控制技法库

> 每种技法含：一句话描述 + 核心提示词模板 + 示例。
> 两个引擎调用方式不同：E5直接使用模板；E5将模板语义映射到JSON字段。

### Part A：基础编辑（9种）

**01. 商品摄影**
将孤立主体放入富有氛围的场景中，控制光影/构图/画质。
模板：将[主体]放置在[场景描述]，周围有[具体物体]，整体是[色调/氛围]，具有[光影效果]，主体在[构图位置]，背景[虚化/清晰]，[摄影风格]，[画质要求]。
示例：将这张图中的香水放置在一片茂密的森林中，周围环绕着粉玫瑰、柠檬、粉色苔藓，整个画面以粉色调为主，水波纹倒影增加纵深感，瓶子聚焦在画面中央，周围虚化处理，自然光源，商业拍摄，产品摄影，32K。

**02. 删减元素**
精准删除画面中特定物体，AI智能填补背景。
模板：移除[物体] / 去掉[部分] / 让[物体]消失 / 擦除[物体]
示例：将这张图中的黄柠檬去掉。

**03. 更改元素**
改变画面中特定元素的颜色、种类或属性。
模板：将[物体A]的颜色改为[颜色] / 将[物体A]的种类改为[物体B]
示例：将这张图中的柠檬和花朵改为蓝色花朵。

**04. 增加元素**
在现有图像上加入全新物体或效果。
模板：在[位置]添加一个[物体] / 增加[效果] / 画面中出现一只[生物]
示例：将这张图中增加一只粉色小精灵，周围有很多闪闪发光星点。

**05. 电商海报**
将单一产品图转化为包含文字、背景、装饰的完整海报。
模板：主体是[产品]，上方添加"[文案]"，背景是[风格描述]，整体呈现[宣传风格]。
示例：主体是图中的香水，上方添加"618买一送一"文字排版，背景是柔和淡紫色，优雅简约大牌感。

**06. 商品精修**
针对局部区域重新绘制或提升细节。
模板：精修[物体]，[体积感/质感]增强，[细节]修复，保持[特征]一致。
示例：将这张图中的商品精修，体积感加强，细节修复，质感增强，颜色、造型、比例保持一致。

**07. 服装加模特**
将平铺服装自然"穿"在虚拟模特身上。
模板：将这件[服装]穿在[模特描述]身上，模特展示效果。
示例：将这张图中的衣服穿在一个18岁亚洲女孩身上。

**08. 元素替换**
将A物体替换为B物体，保持位置、光影和透视一致。
模板：将[物体A]替换为[物体B] / 把[物体A]变成[物体B]
示例：将这张图中人物的衣服换成银色羽绒服。

**09. 质感提升**
提升特定对象的材质表现和细节纹理。
模板：增强[物体]的质感，提升[物体]的细节纹理，[材质]质感，超清。
示例：将这张图中的IP人物质感增强，细节纹理精致清晰，品质超清。

---

### Part B：维度与风格转换（7种）

**10. 平面转3D**
将平面设计/线稿渲染成具有体积感、光影和真实材质的3D图像。
模板：把[平面图]转成3D立体，参考[原型]设计，[三视图]呈现，[画质]渲染，[材质]质感。

**11. 3D转平面**
将3D模型转换为插画、卡通、像素画或图标风格。
模板：将[3D主体]转为[2D风格]，保持[特征]不变，生成[最终形式]。

**12. IP转线稿**
将复杂彩色图像简化提取为干净的线稿或草图。
模板：将[图像]转为线稿 / 提取[主体]的轮廓 / [风格]的简笔画。

**13. 线稿转3D**
将2D线稿填充颜色、材质和光影，生成3D风格图像。
模板：将[线稿]转为3D风格，保持[造型/姿势/比例]一致，主体是[主体描述]。

**14. IP周边设计**
基于核心IP形象构思并可视化周边产品。
模板：基于[IP形象]，设计[周边产品]，包装为[形式]，包含[元素]。

**15. 材质迁移**
将A物体的材质应用到B物体上，保持B的形状。
模板：将[物体A]的[材质]应用到[物体B]上，保持[风格]一致。

**16. 风格转绘**
将一张图的内容用另一种艺术风格重新演绎。
模板：将[主体/场景]转为[艺术风格]，[画质要求]，[光影/细节]描述。

---

### Part C：主体与场景构建（14种）

**17. 主体一致性**
在不同场景/姿势中保持核心角色外貌、服装和风格一致。
模板：保持[IP人物]的[外形/服装/风格]不变，将其置于[新场景]，做出[新姿势]，整体是[色调/氛围]。

**18. 表情包设计**
基于角色生成系列不同表情和姿态图片。
模板：以[IP人物]为原型，绘制一组表情包，包含[不同表情]和[不同姿态]，采用[构图样式]。

**19. 字体迁移**
将A文字的字体风格应用到B文字上。
模板：将文字"[内容A]"用"[内容B]"的字体风格书写，字体风格保持一致，文字改为"[新内容]"。

**20. LOGO设计**
基于关键词生成LOGO草图或对现有LOGO进行变体设计。
模板：将[LOGO]的[元素/文字]改为[新元素/文字]，保持[字体/风格]一致，调整[颜色/背景]。

**40. 动态姿势转换**
改变人物或动物的姿势，保持角色身份不变。
模板：将[主体]的姿势改为[跑步/跳跃] / 让[主体]做出[伸懒腰]的动作。

**41. 生物融合**
融合两种或多种生物特征创造幻想生物。
模板：融合[动物A]和[动物B]的特征 / 一个[狮头/鹰翼]的混合体。

**42. 拟人化**
将动物、植物或无生命物体赋予人类特征和行为。
模板：拟人化的[动物/物体]，像人一样[做某事]的[物体]。

**43. 角色概念设计**
根据文字描述从零创建全新角色形象。
模板：设计一个[职业]角色，[性格]是...，[外貌]是...，背景是[场景]。

**44. 建筑与室内设计**
根据风格和功能描述生成建筑外观或室内空间概念图。
模板：[现代主义/哥特式]风格的[建筑类型] / [北欧风/工业风]的[房间类型]室内设计。

**45. 元素阵列**
在画面中复制多个相同物体，按规律排列。
模板：复制多个[物体]，将[物体]进行[圆形/直线]阵列排布。

**46. 背景替换**
保持主体不变，置入全新背景环境。
模板：保持[主体]不变，将背景替换为[新背景描述]。

**47. 元素变形**
改变物体形态，扭曲、拉伸或融化。
模板：将[物体]的形状变为[形状] / 扭曲[物体] / 使[物体]融化。

**48. 媒介转换**
模仿不同艺术创作媒介。
模板：[水彩画/油画/版画]效果 / [大理石雕塑/针织毛线]风格。

**49. 故障艺术**
对图像进行数字化破坏和扭曲。
模板：[故障艺术/Glitch Art]效果，[屏幕撕裂/RGB分离/像素错位]。

**50. 双重曝光**
将两个不同图像叠加融合。
模板：[双重曝光]效果，将[图像A的剪影]和[图像B]融合。

---

### Part D：摄影与光影（10种）

**21. 镜头视角切换**
以非标准视角呈现主体，创造视觉冲击力。
模板：从[极低/极高/特定生物]的视角拍摄[主体]，采用[广角/微距/鱼眼]镜头。

**22. 景深控制**
控制焦平面，实现背景虚化或全景清晰。
模板：[微距/长焦]拍摄[主体]，背景[模糊/虚化]，使用[f/1.4大光圈]效果。

**23. 特定光效营造**
模拟体积光、镜头光晕、霓虹灯光等。
模板：[体积光/耶稣光]穿过[物体] / 强烈的[镜头光晕] / [霓虹灯]光污染。

**24. 动态模糊**
模拟长曝光或跟随运动物体拍摄的模糊效果。
模板：[主体]带有[动态/运动]模糊效果 / 高速运动的[主体]，[背景]拉焦模糊。

**25. 天气与氛围**
加入特定天气元素营造氛围。
模板：[雨天/雪天/雾天]的[场景] / [雷电交加]的夜晚，营造[悲伤/宁静/赛博朋克]氛围。

**26. 移轴摄影效果**
模仿移轴镜头，制造"小人国"微缩模型感。
模板：[移轴摄影/微缩景观]效果，[俯拍]的[城市/场景]，呈现[模型感]。

**27. X光/透视效果**
以X光或线框透视方式展示物体内部结构。
模板：[X光/线框]透视下的[物体]，展示[物体]的[内部结构/解构视图]。

**28. 延时摄影概念**
在单张图中叠加不同时间点状态。
模板：[延时摄影]效果，展现[主体]的[星轨/车流光轨/生长]过程。

**29. 电影感调色**
模仿特定电影或导演的色彩风格。
模板：[电影感]调色，[王家卫/韦斯安德森]电影色调 / [赛博朋克蓝绿/褪色胶片]色调。

**30. 反光与倒影**
控制物体在不同表面上的反光和倒影。
模板：[主体]在[水面/镜子]中的[倒影/反射] / [潮湿地面]的反光 / 戏剧性的[长影子]。

---

### Part E：创意与概念表达（10种）

**31. 概念融合**
将两个无关概念在视觉上融合。
模板：一个由[概念A]构成的[物体B] / 融合[物体A]和[物体B]的特征。

**32. 无形之物具象化**
将抽象情感、声音、气味用具象画面表达。
模板：画出"[孤独]"的感觉 / [音乐/气味]的视觉化。

**33. 矛盾空间**
创造现实中不可能存在的结构。
模板：[埃舍尔]风格 / [矛盾空间/不可能]的建筑 / 无限循环的[楼梯]。

**34. 规模错置**
故意打破物体之间正常的尺寸比例。
模板：巨大的[小物体]在[场景]中 / 微小的[大物体]。

**35. 解构与重组**
将完整物体打散后以艺术化方式重组。
模板：[解构主义]风格，[物体]被打散成[碎片/零件]，[爆炸/悬浮]视图。

**36. 时间切片**
在同一画面中展示不同时间阶段。
模板：展现[一个人]从[童年]到[老年]的变化 / [一个物体]随时间[腐朽/生长]的过程。

**37. 四维空间描绘**
在二维平面上表现高维空间投影。
模板：[四维超正方体/tesseract]，[高维几何体]的投影。

**38. 分形艺术**
生成具有自相似性的无限复杂图案。
模板：[分形艺术] / [曼德博集合] / 无限递归的[图案]。

**39. 符号与象征主义**
使用象征物含蓄表达深层主题。
模板：象征[和平]的[鸽子] / 用[枯萎的花]表达[逝去的爱]。

---

## §3 提示词增效五法则

> 两种格式通用。E5在构建自然语言时遵守；E5在编译JSON时将法则嵌入字段验证。

### 法则1：源语言法则
专业术语使用词源语言，AI图像工具响应更精准。
- ❌ 微距镜头 → ✅ Macro lens shot
- ❌ 颗粒感 → ✅ Grain
- ❌ 散景 → ✅ Bokeh
- **适用范围**：摄影术语、材质术语、光影术语、渲染引擎名称

### 法则2：场景锚定法则
有明确应用场景时，声明图像用途和类型可提升场景适配度。
- ❌ 一个古装武侠帅气少年
- ✅ 一个古装武侠帅气少年，手机壁纸
- ✅ 一辆老轿车在弯曲的道路上行驶 → 公路片电影海报

### 法则3：文字精确法则
所有需要在画面中生成的文字内容，必须用""引号括住。
- ❌ 生成一张海报，标题为Seedream V4.0
- ✅ 生成一张海报，标题为"Seedream V4.0"
- **适用范围**：所有含文字的图像生成，无论自然语言还是JSON格式

### 法则4：保持声明法则
有保留需求时必须显式声明需要保持的特征，否则AI可能改变未提及的部分。
- ❌ 将"V3.0"替换为"V4.0"（可能改变字体样式和颜色）
- ✅ 将"V3.0"替换为"V4.0"，同时保持字体样式与颜色不变

### 法则5：矛盾检测法则
指令在物理和逻辑上必须可行。提交前检测描述中是否存在互斥关系。
- ❌ 改成油画风格，真实摄影实拍
- ✅ 改成油画风格，笔触真实自然
- **检测维度**：风格vs介质 / 色调vs氛围 / 动作vs物理规律

---

## §4 问题自查清单

> 输出提示词前必须逐项扫描。6项全部通过才可交付。

| # | 问题类型 | ❌ 反面示例 | ✅ 正面改写 | 修复方法 |
|---|---------|-----------|-----------|---------|
| 1 | 指代不明 | 不要这人 | 去除背景里的路人 | 用精确名词替代代词 |
| 2 | 变化指向不明确 | 让它更好看 | 提高对比度，让天空更蓝，并锐化图像 | 给出具体变化目标和量值 |
| 3 | 缺少保持类描述 | 改成"V4.0" | 将"V3.0"替换为"V4.0"，保持字体样式与颜色不变 | 必要时指定保留描述 |
| 4 | 描述相互矛盾 | 油画风格，真实摄影实拍 | 油画风格，笔触真实自然 | 确保物理和逻辑可行 |
| 5 | 编辑对象不精确 | 将相框改为金属材质 | 将图片右上角花瓶上方的相框由木质改为金属材质 | 添加位置信息+变化特征 |
| 6 | 美感不够 | 生成一个油画女孩 | 莫奈油画风格，绿色调，低对比度，微仰视视角，一个撑伞穿华丽米白色衣服的少女微笑，背景绿树蓝天 | 围绕主题补充风格/美学/视角描述 |

---

## §5 调用协议

| 调用方 | 加载章节 | 用法 |
|--------|---------|------|
| **E5 自然语言提示词引擎** | §1全部 + §2全部 + §3全部 + §4全部 | §1填词 → §2选技法 → §3增效 → §4自查 |
| **E5 JSON编译引擎** | §1全部 + §2全部 + §3全部 + §4全部 | §1填枚举值 → §2映射技法 → §3嵌入校验 → §4编译后审 |
| **E2 主图生成** | §1.1-1.3 + §3 + §4 | AI提示词输出字段按词库填充+法则校验 |
| **E2 详情页生成** | §1.1-1.3 + §3 + §4 | 同E2 |
| **E6 国际设计提示词** | §1全部 + §3 | 叠加六维模型，词库填充+法则增效 |
| **E6 品牌美学系统** | §1.1-1.3 + §3 + §4 | 商业摄影JSON模板提示词字段填充 |

---

**模块版本**：v1.0 | **性质**：shared知识库 | **被依赖方**：E5(必须) + E2/E6(按需)


<!-- ===== 来源平移：shared/design-principles-library.md ===== -->

## 📐 设计原理通用库 Design Principles Library 

> 被多个引擎共同引用的通用设计知识，适用于所有设计领域
> **适用引擎**：E1-E3 全引擎

---

## 一、构图与视觉原理

### 1. 经典构图法则

| 法则 | 中文描述 | English Description | 适用引擎 |
|------|---------|-------------------|---------|
| 黄金比例 | 1:1.618的神圣比例 | Golden ratio 1:1.618 | E1-E3 |
| 三分法 | 将画面九宫格分割 | Rule of thirds grid | E1, E1 |
| 对称平衡 | 中轴线两侧视觉等重 | Symmetrical balance | E1, E1, E2 |
| 不对称平衡 | 大小/色彩/位置的视觉均衡 | Asymmetrical balance | E1, E3 |
| 引导线 | 视线引导路径 | Leading lines | E1, E2 |
| 框中框 | 嵌套框架聚焦 | Frame within frame | E1, E2 |
| 负空间 | 留白即设计 | Negative space as design | E1, E1, E3 |

### 2. 格式塔视觉原理

```
├─ 接近性 Proximity — 距离近的元素被视为一组
├─ 相似性 Similarity — 相似外观的元素被视为同类
├─ 连续性 Continuity — 视线沿平滑路径延续
├─ 闭合性 Closure — 大脑会自动补完不完整形状
├─ 图底关系 Figure-Ground — 前景与背景的感知切换
└─ 共同命运 Common Fate — 同向运动的元素被视为一组
```

### 3. 视觉层级(Visual Hierarchy)

```
建立层级的7种手段（按效力排序）：
1. 尺寸 Size — 大的最先被看到
2. 色彩 Color — 高饱和/高对比最先被看到
3. 对比度 Contrast — 与周围差异最大的最先被看到
4. 间距 Spacing — 被隔离的元素更被关注
5. 字重 Weight — 粗体优先于常规
6. 位置 Position — 上方/左侧(LTR语言)优先
7. 方向 Direction — 与主流方向不同的更被关注
```

---

## 二、色彩理论

### 1. 色彩心理学速查

| 色彩 | 正面联想 | 负面联想 | 行业常用 |
|------|---------|---------|---------|
| 红 Red | 激情、力量、紧迫 | 危险、攻击 | 餐饮、促销、运动 |
| 蓝 Blue | 信赖、专业、冷静 | 冷漠、距离 | 科技、金融、医疗 |
| 绿 Green | 自然、健康、成长 | 嫉妒、稚嫩 | 环保、有机、教育 |
| 黄 Yellow | 乐观、创意、温暖 | 焦虑、廉价 | 儿童、快餐、创意 |
| 紫 Purple | 奢华、神秘、智慧 | 忧郁、虚幻 | 美妆、灵性、高端 |
| 橙 Orange | 活力、友好、创新 | 轻浮、不稳定 | 娱乐、运动、社交 |
| 黑 Black | 高端、权威、永恒 | 压抑、沉重 | 奢侈品、时尚、科技 |
| 白 White | 纯净、极简、呼吸 | 空洞、冷漠 | 医疗、科技、极简品牌 |

### 2. 色彩搭配模式

```
├─ 单色 Monochromatic — 同色相不同明度/饱和度（安全、统一）
├─ 互补 Complementary — 色轮对面（强烈对比、活力）
├─ 类比 Analogous — 色轮相邻（和谐、自然）
├─ 分裂互补 Split-Complementary — 互补色两侧（对比但不刺眼）
├─ 三角 Triadic — 色轮等距三色（平衡、丰富）
└─ 60-30-10法则 — 主色60%+辅色30%+点缀10%
```

### 3. 色彩提示词专业词汇

| 中文术语 | English Term | 说明 |
|---------|-------------|------|
| 高饱和 | High saturation | 色彩浓郁 |
| 低饱和/灰调 | Desaturated / Muted | 色彩含灰，高级感 |
| 暖调 | Warm tone | 偏红黄方向 |
| 冷调 | Cool tone | 偏蓝绿方向 |
| 莫兰迪色 | Morandi palette | 含灰的柔和色调 |
| 大地色 | Earth tones | 自然泥土色系 |
| 宝石色 | Jewel tones | 深饱和的珠宝色 |
| 粉蜡色 | Pastel | 浅淡柔和色调 |
| 霓虹色 | Neon | 高亮荧光色 |
| 金属色 | Metallic | 金/银/铜/玫瑰金 |

---

## 三、材质与质感描述词库

### 1. 通用材质描述

| 材质 | 中文触感描述 | English Tactile Description |
|------|-------------|---------------------------|
| 哑光 | 柔和、不反光、内敛 | Matte — soft, non-reflective, understated |
| 亮光 | 反射、明亮、张扬 | Glossy — reflective, bright, bold |
| 丝缎 | 柔滑、有光泽但不刺眼 | Satin — smooth, lustrous but not glaring |
| 磨砂 | 细腻颗粒感、防指纹 | Frosted — fine grain texture, fingerprint-resistant |
| 拉丝 | 方向性纹理、金属感 | Brushed — directional grain, metallic feel |
| 镜面 | 完美反射、奢华感 | Mirror — perfect reflection, luxury |
| 肌理 | 不规则纹路、自然感 | Textured — irregular pattern, organic |
| 透明 | 通透、轻盈、可见内部 | Transparent — clear, lightweight, internal visibility |
| 半透明 | 模糊可见、层次感 | Translucent — diffused visibility, layered |

### 2. 专业材质快查（跨引擎通用）

```
纸张类：铜版纸(coated) / 哑粉纸(matte coated) / 特种纸(specialty)
         牛皮纸(kraft) / 宣纸(xuan) / 棉纸(cotton rag) / 再生纸(recycled)

木材类：白橡(white oak) / 黑胡桃(walnut) / 老榆木(reclaimed elm)
         竹材(bamboo) / 桧木(cypress) / 枫木(maple)

金属类：不锈钢(stainless steel) / 黄铜(brass) / 铝合金(aluminum alloy)
         铜(copper) / 哑光黑铁(matte black iron) / 玫瑰金(rose gold)

石材类：大理石(marble) / 水磨石(terrazzo) / 微水泥(microcement)
         板岩(slate) / 花岗岩(granite) / 洞石(travertine)

织物类：亚麻(linen) / 真丝(silk) / 羊毛(wool) / 棉(cotton)
         天鹅绒(velvet) / 帆布(canvas) / 牛仔(denim)
```

---

## 四、设计语言通用词汇

### 情绪/氛围描述词中英对照

| 中文 | English | 适用场景 |
|------|---------|---------|
| 克制 | Restrained | 极简设计、高端品牌 |
| 呼吸感 | Breathing space | 留白设计、空间设计 |
| 温度感 | Warmth / Tactile warmth | 材质设计、空间设计 |
| 沉浸感 | Immersive | 空间设计、海报 |
| 冲击力 | Visual impact | 海报、广告 |
| 精致度 | Refined / Meticulous | 产品、包装 |
| 仪式感 | Ceremonial / Ritualistic | 包装、空间 |
| 未来感 | Futuristic | 科技产品、UI |
| 手工感 | Handcrafted / Artisanal | 包装、品牌 |
| 时间感 | Patina / Temporal quality | 品牌、空间 |
| 松弛感 | Effortless / Nonchalant | 时尚、品牌 |
| 文人气 | Literati sensibility | 东方设计 |

---

## 五、跨文化设计注意事项

### 中西设计话语差异

| 设计概念 | 中文语境 | English Context |
|---------|---------|-----------------|
| 留白 | 意在笔先,画外有画 | Negative space as compositional element |
| 意境 | 象外之象,景外之景 | Mood / Atmosphere (无完全对应词) |
| 气韵 | 生动之气,超越技法 | Vitality / Spirit resonance |
| 拙朴 | 大巧若拙,返璞归真 | Rustic elegance / Deliberate naïveté |
| 极简 | 做减法,少即是多 | Minimalism — less is more |
| 功能美 | 形式追随功能 | Form follows function |

### 提示词文化适配策略

```
中文提示词特色：
├─ 可使用诗意化描述（如"如水墨在宣纸上的洇散"）
├─ 可引用东方美学概念（如侘寂、留白、气韵生动）
├─ 可关联中国传统意象（如山水、瓷器、书法）
└─ 色彩命名可用中国色名（如天青、月白、胭脂）

英文提示词特色：
├─ 使用精确技术术语（如specific Pantone, material grades）
├─ 引用国际设计运动和设计师（如Bauhaus, Swiss Style）
├─ 色彩描述偏功能性（如"warm neutral with 10% yellow undertone"）
└─ 强调可量化参数（如contrast ratio, tracking values, fillet radius）
```

---

**适用引擎**：E1-E3 | **版本**：v1.0


<!-- ===== 来源平移：shared/style-dictionary.md ===== -->

## 🎭 风格流派词典 Style Dictionary 

> 跨引擎通用的设计风格流派百科，为提示词提供精确的风格锚点
> **适用引擎**：E1-E3 全引擎

---

## 一、按时代分类

### 1. 历史经典 (Pre-20th Century)

| 风格 | 时期 | 中文核心特征 | English Core Traits | 代表人物/作品 |
|------|------|-------------|-------------------|-------------|
| 文艺复兴 Renaissance | 14-17C | 对称、人体比例、透视法 | Symmetry, human proportion, perspective | Da Vinci, Brunelleschi |
| 巴洛克 Baroque | 17-18C | 华丽、动态、戏剧性光影 | Opulent, dynamic, dramatic chiaroscuro | Bernini, Caravaggio |
| 洛可可 Rococo | 18C | 精致、轻盈、柔和曲线 | Delicate, light, soft curves | Boucher, Fragonard |
| 新古典 Neoclassical | 18-19C | 希腊罗马复兴、庄严、秩序 | Greco-Roman revival, solemn, order | David, Wedgwood |
| 新艺术 Art Nouveau | 1890-1910 | 有机曲线、植物纹样、手工艺 | Organic curves, botanical motifs, craft | Mucha, Gaudí, Guimard |
| 装饰艺术 Art Deco | 1920-1940 | 几何、奢华、对称、金属感 | Geometric, luxurious, symmetrical, metallic | Cassandre, Chrysler Building |

### 2. 现代主义 (20th Century Modernism)

| 风格 | 时期 | 中文核心特征 | English Core Traits | 代表人物/作品 |
|------|------|-------------|-------------------|-------------|
| 包豪斯 Bauhaus | 1919-1933 | 功能主义、基本几何、工业化 | Functionalism, basic geometry, industrial | Gropius, Mies, Bayer |
| 瑞士国际风格 Swiss Style | 1950s-60s | 网格、无衬线、客观摄影 | Grid, sans-serif, objective photography | Müller-Brockmann, Vignelli |
| 中世纪现代 Mid-Century Modern | 1940s-60s | 有机形态、自然材质、功能美 | Organic forms, natural materials, functional beauty | Eames, Saarinen, Jacobsen |
| 极简主义 Minimalism | 1960s- | 少即是多、几何、单色 | Less is more, geometric, monochromatic | Judd, Rams, Hara |
| 波普艺术 Pop Art | 1950s-60s | 大众文化、高饱和、重复 | Mass culture, high saturation, repetition | Warhol, Lichtenstein |
| 后现代主义 Postmodernism | 1970s-90s | 折衷、装饰、反功能主义 | Eclectic, ornamental, anti-functionalism | Sottsass, Venturi, Graves |

### 3. 当代与前沿 (21st Century)

| 风格 | 时期 | 中文核心特征 | English Core Traits | 代表人物/品牌 |
|------|------|-------------|-------------------|-------------|
| 北欧极简 Scandinavian Minimal | 2000s- | 温暖极简、自然材质、功能美 | Warm minimalism, natural materials | Muuto, Hay, Menu |
| 日式侘寂 Wabi-Sabi | 当代复兴 | 不完美之美、自然老化、留白 | Beauty of imperfection, aging, emptiness | Kenya Hara, Tadao Ando |
| 新残酷主义 Neo-Brutalism | 2020s | 裸混凝土、粗体字、原始感 | Raw concrete, bold type, rawness | Digital Brutalism (web) |
| 赛博朋克 Cyberpunk | 1980s- | 霓虹、高科技低生活、暗色 | Neon, hi-tech lo-life, dark palette | Blade Runner, Akira |
| 仿生设计 Biomimicry | 2010s- | 自然形态提取、可持续 | Nature-derived forms, sustainable | Neri Oxman, Iris van Herpen |
| 参数化 Parametric | 2010s- | 算法生成、复杂曲面 | Algorithm-generated, complex surfaces | Zaha Hadid, Patrik Schumacher |

---

## 二、按文化地域分类

### 东方美学

| 风格 | 中文描述 | English Description | 适用建议 |
|------|---------|-------------------|---------|
| 宋代美学 Song Aesthetics | 清雅极简、天青色、留白 | Refined minimalism, celadon, emptiness | 高端品牌、空间、包装 |
| 明代美学 Ming Aesthetics | 端正大气、硬木家具、青花 | Dignified, hardwood, blue-and-white | 家具、陶瓷、品牌 |
| 侘寂 Wabi-Sabi | 残缺美、时间痕迹、朴素 | Imperfect beauty, patina, simplicity | 空间、包装、品牌 |
| 枯山水 Karesansui | 砂石、留白、冥想 | Gravel, void, meditation | 空间、海报 |
| 中国水墨 Chinese Ink Wash | 浓淡干湿、气韵生动 | Ink gradation, spirit resonance | 品牌、海报、时尚 |

### 北欧美学

| 风格 | 中文描述 | English Description | 适用建议 |
|------|---------|-------------------|---------|
| Hygge | 舒适温馨、烛光、织物 | Cozy, candlelight, textiles | 空间、产品 |
| Lagom | 恰到好处、不多不少 | Just the right amount | 产品、品牌 |
| Nordic Noir | 冷冽、暗色、戏剧性 | Cold, dark palette, dramatic | 海报、品牌 |

### 地中海美学

| 风格 | 中文描述 | English Description | 适用建议 |
|------|---------|-------------------|---------|
| 希腊白蓝 Grecian | 白墙蓝顶、石灰、海洋 | White-and-blue, lime wash, marine | 空间、品牌 |
| 普罗旺斯 Provençal | 薰衣草紫、赭石、阳光 | Lavender, ochre, sunlight | 包装、空间 |

---

## 三、按设计运动分类

### 设计运动速查（提示词常用风格锚点）

```
功能主义阵营（理性、克制、秩序）：
├─ Bauhaus → "包豪斯式的几何纯粹"
├─ Swiss Style → "瑞士风格的网格秩序"
├─ Minimalism → "极简主义的少即是多"
├─ Dieter Rams → "拉姆斯十诫的理性美"
└─ MUJI → "无印良品的无设计感"

表现主义阵营（情感、装饰、个性）：
├─ Art Nouveau → "新艺术运动的有机曲线"
├─ Art Deco → "装饰艺术的几何奢华"
├─ Memphis Group → "孟菲斯的色彩叛逆"
├─ Psychedelic → "迷幻风格的意识流动"
└─ Maximalism → "极繁主义的感官盛宴"

科技未来阵营（前沿、数字、实验）：
├─ Cyberpunk → "赛博朋克的霓虹暗黑"
├─ Parametric → "参数化的算法之美"
├─ Biomimicry → "仿生设计的自然智慧"
├─ Generative → "生成式设计的随机秩序"
└─ Metaverse → "元宇宙的虚实融合"
```

---

## 四、关键设计师/事务所速查

### 跨领域巨匠（高频引用）

| 设计师 | 领域 | 中文风格概括 | English Style Summary |
|--------|------|-------------|---------------------|
| 原研哉 Kenya Hara | 品牌/平面 | 白的极致、空无一物的充盈 | Absolute white, fullness of emptiness |
| 深泽直人 Naoto Fukasawa | 产品 | 无意识设计、超级普通 | Without thought, super normal |
| 安藤忠雄 Tadao Ando | 建筑 | 清水混凝土、光与影的诗 | Exposed concrete, poetry of light and shadow |
| Dieter Rams | 产品 | 少但更好、十诫 | Less but better, ten principles |
| Massimo Vignelli | 平面 | 瑞士网格、永恒设计 | Swiss grid, timeless design |
| Philippe Starck | 产品/空间 | 民主设计、诗意功能 | Democratic design, poetic function |
| Zaha Hadid | 建筑 | 参数化曲面、流动空间 | Parametric curves, fluid space |
| Stefan Sagmeister | 平面 | 实验性、幽默、人文 | Experimental, humorous, humanistic |
| 隈研吾 Kengo Kuma | 建筑 | 消隐建筑、自然材质 | Vanishing architecture, natural materials |
| 陈幼坚 Alan Chan | 品牌/平面 | 东西融合、现代中国 | East-meets-West, modern Chinese |

---

## 五、使用指南

### 如何在提示词中引用风格

```
精确引用（推荐）：
✅ "风格参考：原研哉的白之概念 × Dieter Rams的理性克制"
✅ "Style: Kenya Hara's emptiness × Rams' less-but-better ethos"

模糊引用（可接受）：
⚠️ "日式极简风格" → 虽可用但不够精确
⚠️ "Minimalist style" → 需要指明是哪种极简

错误引用（避免）：
❌ "好看的风格" → 完全无锚点
❌ "Modern design" → 过于宽泛
```

### 风格组合公式

```
[风格A] × [风格B] = 独特的交叉点

常见高效组合：
├─ 侘寂 × 北欧极简 = 温暖的不完美
├─ 包豪斯 × 日式 = 功能主义的禅
├─ Art Deco × 赛博朋克 = 复古未来主义
├─ 瑞士风格 × 东方留白 = 秩序中的呼吸
└─ 中世纪现代 × 当代极简 = 温暖的理性
```

---

**适用引擎**：E1-E3 | **版本**：v1.0


<!-- ===== 来源平移：shared/bilingual-prompt-templates.md ===== -->

## 🌐 中英双语提示词模板系统 Bilingual Prompt Templates 

> 统一所有引擎的中英双语输出格式和翻译质量标准
> **适用引擎**：E1-E3 全引擎（每次输出必须加载本文件）

---

## 一、标准输出模板

### 1. 完整版输出模板（默认）

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 设计提示词 Design Prompt
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 项目概览 Project Brief
[一句话设计目标：中文/English]

🎨 设计领域：[领域]
🔧 引擎：[EXX 引擎名称]
👥 目标受众：[受众描述]
✨ 风格定位：[风格关键词 中/EN]

━━━ 🇨🇳 中文提示词 ━━━

[完整中文自然语言设计提示词]

━━━ 🇬🇧 English Prompt ━━━

[Complete English natural language design prompt]

━━━ 📐 技术参数 Specs ━━━

[领域相关的技术规格]

━━━ 🎨 色彩方案 Color Palette ━━━

主色 Primary：[色号] [中文色名] [English name]
辅色 Secondary：[色号] [中文色名] [English name]
点缀 Accent：[色号] [中文色名] [English name]

━━━ 💡 风格参考 Style References ━━━

[参考设计师/运动/作品 — 中英双语]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 2. 精简版输出模板（用户要求简洁时）

```
🎯 [项目名] | [领域] | [风格]

🇨🇳 [中文提示词，200字以内]

🇬🇧 [English prompt, under 150 words]

📐 [关键参数3-5项]
```

### 3. 系列版输出模板（多件套/系列设计）

```
━━━ 系列总纲 Series Overview ━━━
系列名：[中文] / [English]
件数：[N] 件
统一要素：[色彩/风格/元素]

━━━ 作品 1/N ━━━
[按完整版模板输出]

━━━ 作品 2/N ━━━
[按完整版模板输出]
...
```

---

## 二、双语翻译质量标准

### 1. 核心原则

```
❌ 错误做法：先写中文 → 逐句翻译成英文
✅ 正确做法：用中文思维写中文版 → 用英文思维重新表达同一设计意图

两版提示词的关系是"同源异构"而非"原文+译文"。
核心设计意图必须一致，但表达方式应适应各自语言的思维习惯。
```

### 2. 中文提示词写作规范

```
✅ 中文版特色（应该做的）：
├─ 可以使用诗意化表达（"如水墨在宣纸上洇散"）
├─ 可以引用东方美学概念（侘寂、气韵、留白）
├─ 色彩命名使用中国传统色名+色号双标（"天青色 #B0D0D3"）
├─ 材质描述可以加入触感联想（"如温玉般润泽"）
├─ 可以引用中国文化意象作为设计参考
└─ 氛围词可以更感性、更意象化

❌ 中文版禁忌（不应该做的）：
├─ 不要使用翻译腔（"这个设计是关于..."）
├─ 不要直接使用英文术语不加解释（应中英并列：如"烫金(hot foil)"）
├─ 不要过度文学化导致设计指令模糊
├─ 不要使用过长的修饰链条（"非常极其特别地"）
└─ 技术参数部分必须精确，不能用诗意替代数值
```

### 3. 英文提示词写作规范

```
✅ 英文版特色（应该做的）：
├─ 使用国际设计界通用专业术语（如"kerning" not "字距调整"）
├─ 引用全球认可的设计参考（如Pantone, RAL, Munsell色彩系统）
├─ 色彩描述注重可量化（"warm neutral with 10% yellow undertone"）
├─ 材质使用行业标准名称（如"6063-T5 aluminum" not "铝合金"）
├─ 遵循英语信息结构：核心信息先行，修饰在后
└─ 适当使用设计评论式语言（"reads as..." "evokes..."）

❌ 英文版禁忌（不应该做的）：
├─ 不要写Chinglish（如"very unique" → "distinctive"）
├─ 不要直译中文四字成语（如"返璞归真" → 不要写 "return to simplicity"）
├─ 不要混用英美拼写（统一使用美式 or 英式）
├─ 不要过度使用被动语态
└─ 不要出现语法错误或不地道表达
```

### 4. 中英文术语对照速查

| 中文设计术语 | English Design Term | 适用领域 |
|-------------|-------------------|---------|
| 留白 | Negative space / White space | 通用 |
| 出血 | Bleed | 印刷 |
| 烫金 | Hot foil stamping | 印刷/包装 |
| 压纹/凹凸 | Emboss / Deboss | 印刷/包装 |
| 圆角 | Border radius / Fillet | UI/产品 |
| 字距 | Tracking (整体) / Kerning (字对) | 字体 |
| 行距 | Leading / Line-height | 字体 |
| 色温 | Color temperature (K) | 空间/光影 |
| 分型线 | Parting line | 产品/工业 |
| 开模 | Tooling / Mold making | 产品/工业 |
| 打样 | Prototype / Mock-up | 通用 |
| 色彩对比度 | Color contrast ratio | UI |
| 视觉锤 | Visual hammer | 品牌 |
| 超级符号 | Super symbol | 品牌(华与华特有) |

---

## 三、风格参考的双语表达

### 标准引用格式

```
中文格式：
[设计师中文名]([设计师英文名])的[核心理念中文]

英文格式：
[Designer English name]'s [core concept English]

示例：
🇨🇳 原研哉(Kenya Hara)的白之概念 × 深泽直人(Naoto Fukasawa)的无意识设计
🇬🇧 Kenya Hara's concept of white × Naoto Fukasawa's without-thought design
```

### 风格交叉表达

```
中文格式：[风格A]的[特征] × [风格B]的[特征]
英文格式：[Style A]'s [trait] × [Style B]'s [trait]

示例：
🇨🇳 包豪斯的几何纯粹 × 日式侘寂的不完美温度
🇬🇧 Bauhaus geometric purity × Wabi-Sabi's imperfect warmth
```

---

## 四、氛围关键词的双语生成规则

### 生成策略

```
每次输出5个氛围关键词，遵循以下结构：

中文版：五个词/短语，可以是：
├─ 感官词（"指尖的冰凉"）
├─ 意象词（"雨后竹林"）
├─ 情绪词（"安静的力量"）
├─ 文化词（"文人雅集"）
└─ 矛盾词（"温柔的锐利"）

英文版：五个对应的词/短语，但应：
├─ 更精练（1-3 words each）
├─ 更直觉（"fingertip chill"）
├─ 可以用意象（"post-rain bamboo"）
├─ 可以用矛盾修辞（"gentle sharpness"）
└─ 避免直译中文四字词

注意：中英文的5个关键词不必一一字面对应，
但整体传达的情绪色谱必须一致。
```

### 示例

```
🇨🇳 午夜浪漫、指尖奢华、法式克制、仪式感开启、深沉甜蜜
🇬🇧 Midnight romance, fingertip luxury, French restraint, ceremonial unboxing, deep sweetness

🇨🇳 远山如黛、墨色五分、衣如山水、手的记忆、安静的奢华
🇬🇧 Distant mountains as indigo brows, five gradations of ink, clothing as landscape, memory of hands, quiet luxury

🇨🇳 一期一会、手触温度、循环再生、土地馈赠、时间善意
🇬🇧 Ichi-go ichi-e, warmth of touch, circular regeneration, gift of the earth, gentle passage of time
```

---

## 五、输出自审清单（每次输出前强制执行）

```
□ 中英文两版均完整输出？
□ 中文版是否自然流畅（非翻译腔）？
□ 英文版是否地道专业（非Chinglish）？
□ 核心设计意图中英一致？
□ 技术参数精确且完整？
□ 色彩方案含色号+双语色名？
□ 风格参考具体到人/运动/作品？
□ 氛围关键词中英各5个？
□ 两版提示词均可独立使用生成高质量结果？
□ 输出格式符合标准模板？
```

---

**适用引擎**：E1-E3（必须加载） | **版本**：v1.0


<!-- ===== E5 执行手册（平移自 e20，完整 JSON Schema + 三模式 + 编译工作流 + 输出模板）===== -->

## 【E5 执行手册】JSON 结构化提示词编译协议

## 1. 触发与边界

- **触发条件**：用户说"JSON提示词" / "结构化提示词" / "Nano Banana提示词" / "帮我编译成JSON" / 上游引擎需要结构化输出
- **禁用条件**：用户只需要直接粘贴的自然语言 → 转E5
- **输出标准**：合法JSON + 3个变体 + 编译说明

---

## 2. JSON Schema 定义

### 2.1 完整数据结构

```json
{
  "prompt_version": "1.0",
  "content_type": "pure_visual | design_with_text",
  "style_mode": "auto | photorealistic | reference_image",

  "reference_image_analysis": {
    "uploaded": "boolean",
    "extracted_style": "string",
    "color_scheme": ["array of hex colors"],
    "visual_characteristics": ["array of strings"]
  },

  "subject": {
    "main_entity": "string",
    "quantity": "number",
    "state_or_action": "string",
    "key_features": ["array of strings"]
  },

  "environment": {
    "location_type": "string",
    "spatial_scale": "string",
    "time_of_day": "string",
    "atmospheric_conditions": "string"
  },

  "artistic_style": {
    "art_movement": "string",
    "reference_artist": "string",
    "visual_aesthetic": "string",
    "style_locked": "boolean"
  },

  "technical_specs": {
    "medium": "string",
    "camera": {
      "angle": "string",
      "shot_type": "string",
      "lens_type": "string",
      "depth_of_field": "string"
    },
    "lighting": {
      "light_source": "string",
      "light_quality": "string",
      "contrast_level": "string"
    }
  },

  "color_and_mood": {
    "color_palette": "string",
    "saturation": "string",
    "brightness": "string",
    "emotional_tone": "string"
  },

  "quality_parameters": {
    "resolution": "string",
    "detail_level": "string",
    "rendering_engine": "string"
  },

  "typography_and_layout": {
    "has_text": "boolean",
    "text_elements": [
      {
        "content": "string（文字内容必须加引号）",
        "hierarchy_level": "primary | secondary | tertiary",
        "font_style": "string",
        "font_weight": "string",
        "text_effect": "string",
        "position": "string",
        "color": "string"
      }
    ],
    "layout_structure": {
      "composition_type": "string",
      "visual_hierarchy": "string",
      "grid_system": "string",
      "alignment": "string"
    },
    "decorative_elements": {
      "borders": "string",
      "patterns": "string",
      "graphic_elements": ["array of strings"]
    }
  }
}
```

---

### 2.2 字段规范

#### 元信息字段

| 字段 | 值域 | 说明 |
|------|------|------|
| content_type | `pure_visual` / `design_with_text` | 纯视觉 vs 含文字设计 |
| style_mode | `auto` / `photorealistic` / `reference_image` | 风格控制模式 |

#### reference_image_analysis（条件字段）

仅当 style_mode = "reference_image" 时启用。

| 字段 | 类型 | 说明 |
|------|------|------|
| uploaded | boolean | 是否上传参考图 |
| extracted_style | string | 提取的风格描述，如 "minimalist_geometric" |
| color_scheme | array[hex] | 主色调，3-5个hex值 |
| visual_characteristics | array[string] | 视觉特征标签 |

#### subject（主体层·必需）

| 字段 | 说明 | 填充来源 |
|------|------|---------|
| main_entity | 主体名称，snake_case | 用户描述 |
| quantity | 数量 | 用户描述，默认1 |
| state_or_action | 状态或动作 | 用户描述中的动词 |
| key_features | 关键特征，最多5个 | 用户描述中的形容词/特征 |

#### environment（环境层·必需）

| 字段 | 说明 | 枚举参考 |
|------|------|---------|
| location_type | 场所类型 | indoor / outdoor / abstract_space / studio |
| spatial_scale | 空间尺度 | intimate / medium / vast / cosmic |
| time_of_day | 时间 | dawn / morning / midday / golden_hour / dusk / night / timeless |
| atmospheric_conditions | 氛围条件 | clear / overcast / foggy / rainy / snowy / 自由描述 |

#### artistic_style（风格层）

| 字段 | 说明 | 填充来源 |
|------|------|---------|
| art_movement | 艺术流派 | shared §1.1风格词库 |
| reference_artist | 参考艺术家 | 可为null |
| visual_aesthetic | 视觉美学 | shared §1.1+§1.2组合 |
| style_locked | 风格是否锁定 | photorealistic模式=true |

#### technical_specs（技术层）

**medium 枚举**：photography / digital_photography / digital_illustration / 3d_render / oil_painting / watercolor / ink_wash / mixed_media

**camera字段**：

| 子字段 | 枚举参考（from shared §1.2） |
|--------|----------------------------|
| angle | eye_level / low_angle / high_angle / bird_eye / worm_eye / dutch_angle |
| shot_type | extreme_wide / wide / medium / close_up / extreme_close_up / macro |
| lens_type | 24mm / 35mm / 50mm / 85mm / 135mm / 200mm / fisheye / tilt_shift |
| depth_of_field | shallow / medium / deep |

**lighting字段**：

| 子字段 | 枚举参考（from shared §1.2光影词库） |
|--------|-------------------------------------|
| light_source | natural_sunlight / backlit / side_light / rim_light / neon / firelight / stage / god_rays / flash |
| light_quality | soft_diffused / hard_dramatic / warm_glow / cool_ambient / dappled |
| contrast_level | low_contrast / balanced / high_contrast |

#### color_and_mood（色彩情绪层）

| 字段 | 枚举参考 |
|------|---------|
| color_palette | warm_tones / cool_tones / monochrome / pastel / neon / earth_tones / 自由描述 |
| saturation | desaturated / muted / balanced / vibrant / oversaturated |
| brightness | low_key / balanced / high_key |
| emotional_tone | joyful / melancholic / mysterious / serene / dramatic / nostalgic / futuristic / 自由描述 |

#### quality_parameters（质量层）

| 字段 | 枚举参考 |
|------|---------|
| resolution | 2K / 4K / 8K / 32K |
| detail_level | basic / detailed / intricate / ultra_detailed |
| rendering_engine | null / ray_tracing / path_tracing / octane_render / unreal_engine_5 |

#### typography_and_layout（排版层·条件必需）

仅当 content_type = "design_with_text" 时启用。

**text_elements数组**：

| 子字段 | 说明 | 枚举/来源 |
|--------|------|----------|
| content | 文字内容 | 用户提供，**必须用引号括住** |
| hierarchy_level | 层级 | primary / secondary / tertiary |
| font_style | 字体风格 | 西文：serif/sans_serif/script/display/monospace；中文：songti/heiti/kaiti/fangsong/modern_sans；风格化：bold_geometric/elegant_thin/retro_condensed/handwritten（from shared §1.5） |
| font_weight | 字重 | thin / light / regular / medium / bold / black |
| text_effect | 效果 | none / gradient_fill / 3d_extrusion / neon_glow / outlined / shadow_drop / metallic / glitch |
| position | 位置 | top_center / center / bottom_left / upper_right / along_path 等 |
| color | 颜色 | hex值 / 颜色名 / gradient描述（from shared §1.5文字颜色） |

**layout_structure**：

| 子字段 | 枚举（from shared §1.5排版构图） |
|--------|--------------------------------|
| composition_type | centered / asymmetric / grid_based / diagonal / circular / layered |
| visual_hierarchy | text_dominant / image_dominant / balanced / text_overlay |
| grid_system | 12_column / golden_ratio / rule_of_thirds / free_form |
| alignment | left / center / right / justified / dynamic |

**decorative_elements**：

| 子字段 | 枚举参考 |
|--------|---------|
| borders | none / thin_line / ornate_frame / geometric_border / torn_edge |
| patterns | none / halftone_dots / geometric_shapes / organic_textures / art_deco |
| graphic_elements | array，最多5个，如 abstract_shapes / line_art_icons / floral_motifs / tech_circuits |

---

## 3. 风格控制三模式

### 3.1 Auto模式
根据用户描述自动推断风格，不锁定。
- artistic_style.style_locked = false
- 从描述中的形容词/场景词/风格词推断art_movement

### 3.2 Photorealistic模式（写实锁定）
强制锁定写实风格。

**必需设置**：
- artistic_style.art_movement = "photorealism"
- artistic_style.style_locked = true
- quality_parameters.detail_level = "ultra_detailed"

**推荐设置**：
- technical_specs.medium = "photography" 或 "digital_photography"
- technical_specs.camera.depth_of_field = "shallow" 或 "deep"
- technical_specs.lighting.light_quality = "soft_diffused" 或 "hard_dramatic"
- quality_parameters.rendering_engine = "ray_tracing" 或 "path_tracing"

**禁止设置**：
- artistic_style.art_movement 不可为：abstract / impressionism / cartoon / anime
- technical_specs.medium 不可为：watercolor / oil_painting / sketch

### 3.3 Reference Image模式
从用户上传的参考图中提取风格特征。

**分析维度**：
1. 色彩分析 → 提取3-5个主色调hex值 + 配色方案类型
2. 风格识别 → 艺术流派 + 技术特征（扁平/立体/渐变/纹理）
3. 构图分析 → 布局类型 + 视觉层次
4. 字体识别（如含文字）→ 字体类别 + 字重和效果

**映射规则**：
- 色彩 → color_and_mood.color_palette + reference_image_analysis.color_scheme
- 风格 → artistic_style.* + reference_image_analysis.extracted_style
- 构图 → typography_and_layout.layout_structure
- 字体 → typography_and_layout.text_elements.font_style

---

## 4. 编译工作流

```
Step 0 模式检测
├── 检测 style_mode → auto / photorealistic / reference_image
├── IF reference_image → 等待上传 → 执行参考图分析协议 → 填充reference_image_analysis
├── IF photorealistic → 强制设置写实锁定字段
├── 检测 content_type：
│   用户输入含"海报"/"标题"/"文字"/"Logo"/"品牌"/"排版" → design_with_text
│   否则 → pure_visual
└── 进入Step 1

Step 1 输入解析
├── 语义分析提取要素：
│   名词 → 候选 main_entity
│   动词 → 候选 state_or_action
│   形容词 → 候选 key_features / emotional_tone
│   场景词 → 候选 location_type
│   带引号的文字 → 候选 text_elements.content
│   排版词 → 候选 layout_structure
├── 标记缺失的必需字段
├── IF design_with_text AND 缺失文字内容 → 询问文字内容
├── IF 缺失subject或environment → 进入Step 2
└── ELSE → 跳转Step 3

Step 2 交互式补全
├── 缺subject → "画面的主角是什么？它在做什么？"
├── 缺environment → "场景发生在哪里？什么时间？"
├── 缺text_elements（design_with_text时）→ "主标题内容是什么？需要副标题吗？"
├── 接收补充信息 → 更新 → 返回Step 1
└── 最多补问2个问题（最小提问原则）

Step 3 冲突解决
├── 扫描逻辑冲突：
│   色彩冲突：monochromatic + vibrant
│   风格冲突：photorealistic + abstract（style_locked=false时）
│   排版冲突：text_dominant + image_dominant
├── 应用 shared §3法则5（矛盾检测）
├── 优先级规则：style_locked > subject > environment > typography > artistic_style
└── 自动解决或询问用户

Step 4 JSON编译
├── 初始化JSON对象
├── 填充元信息：content_type / style_mode / reference_image_analysis
├── 填充必需字段：subject.* / environment.*
├── IF photorealistic → 强制设置写实锁定字段
├── IF design_with_text → 填充typography_and_layout.*
│   智能推断：
│   ├── 根据内容主题推荐字体风格（from shared §1.5）
│   ├── 根据情绪推荐排版布局
│   └── 根据主色调推荐文字颜色
├── 填充可选字段（from shared §1词库）
├── 应用 shared §3五法则：
│   □ 法则1：art_movement等字段用英文标准值
│   □ 法则3：text_elements.content必须含引号内容
│   □ 法则5：跨字段矛盾检测
├── 验证JSON格式合法性
└── 输出compiled_prompt

Step 5 变体生成
├── IF pure_visual → 3个变体：
│   1. 视角变体（修改camera）
│   2. 光照变体（修改lighting）
│   3. 色调变体（修改color_and_mood）
├── IF design_with_text → 3个变体：
│   1. 排版变体（修改layout_structure.composition_type）
│   2. 字体变体（修改text_elements.font_style）
│   3. 配色变体（修改color_palette + text_elements.color）
└── 每个变体只输出差异字段 + 一句话说明

Step 6 编译报告
├── 列出所有字段选择理由
├── 标注智能推断的字段
├── 执行 shared §4自查清单
├── 提供调优建议（3条）
└── 输出compilation_notes
```

---

## 5. 输出模板

```json
{
  "compiled_prompt": {
    // 完整JSON提示词对象（Step 4输出）
  },
  "variants": [
    {
      "variant_name": "变体名称",
      "description": "一句话说明差异",
      "changes": {
        // 仅包含差异字段
      }
    }
  ],
  "compilation_notes": {
    "style_mode_applied": "应用的风格模式说明",
    "technique_used": "使用的§2技法编号和名称",
    "inferred_fields": [
      "字段名: 推断理由"
    ],
    "self_check_result": {
      "指代明确": "✅",
      "变化指向具体": "✅",
      "保持声明充分": "✅",
      "无矛盾描述": "✅",
      "对象精确": "✅",
      "美感充分": "✅"
    },
    "tuning_suggestions": [
      "调优建议1",
      "调优建议2",
      "调优建议3"
    ]
  }
}
```

---

## 6. 约束条件

| # | 约束 | 原因 |
|---|------|------|
| 1 | 所有输出必须是合法JSON | 可解析性 |
| 2 | 字段名使用snake_case | 命名规范统一 |
| 3 | 字符串值使用小写+下划线 | 机器可读性 |
| 4 | 禁止使用版权角色名称 | 合规，改用描述性特征 |
| 5 | 数组字段最多5个元素 | 控制复杂度 |
| 6 | 必需字段不可为null或空字符串 | 数据完整性 |
| 7 | photorealistic时art_movement必须为"photorealism" | 风格锁定一致性 |
| 8 | design_with_text时typography_and_layout必需 | 类型完整性 |
| 9 | text_elements.content中的文字必须用引号标注 | §3法则3 |

---

