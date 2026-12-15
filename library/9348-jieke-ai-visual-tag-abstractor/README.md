# JIEKE AI Visual Tag Abstractor

## 中文

`jieke-ai-visual-tag-abstractor` 是一个适用于不同 IP 的通用 Codex Skill，提供两项主要功能：

1. **拆解视觉元素**：从参考图片中提取角色、动物、坐骑、武器、道具、建筑、地点和场景的可见形态，并整理为证据驱动的双语视觉符号表。
2. **撰写场景提示词**：把视觉符号组合为主体关系清晰、动作明确、环境会回应动作的电影感生图提示词。

### 最重要的专名拆解规则

不要默认“关羽”“周瑜”等人名是模型能够自动理解的自然视觉描述，也不要认为“赤兔马”“方天画戟”“青龙刀”“双股剑”“的卢”等名称已经等同于形态信息。专名只能作为身份标签，不能代替视觉描述。

凡是画面中的重要人物、物品、马匹、动物、法器或建筑，都必须根据画面重要性拆解为可直接看见的内容。例如画面是关羽骑赤兔挥青龙刀，应同时写出：高大武将、枣红脸、胸前长髯、蓝巾、层叠绿袍；高大深赤色马、宽胸、短而有光泽的红色毛、红鬃红尾、黑蹄、黑革笼头和鞍具；以及与人体长度相比的长柄大刀、宽阔上挑弧刃、刀背刻纹、金属刀箍和红缨。画面是刘备骑的卢，则要写出刘备的长耳、长臂、青绿袍服和双股直刃剑，也要写出浅色高大马匹、额前白斑、强壮肩背、深色缰具、鞍垫和运动中的马蹄。

### 场景提示词五维结构

主体与环境置景、美学调性、视听摄影与光学系统、色彩光影、后期渲染特效。先确定主客体、主动作、受影响对象和环境结果，再加入镜头与渲染参数，避免把人物和道具平铺成目录。

### 证据与版权

官方文字资料只用于确认名称、类别、归属、故事或战役范围；视觉标签必须来自图片观察。图片链接、来源类型和核验状态进入证据文件，未确认细节进入 `BLOCKED.md`。图片可访问不等于获得再利用许可；公开、商业、广告、游戏资产或衍生作品使用前应核对版权、商标、品牌和授权范围。本 Skill 不提供法律意见，也不保留在世艺术家的可识别个人画风。

## English

`jieke-ai-visual-tag-abstractor` is an IP-agnostic Codex Skill with two core functions:

1. **Visual element decomposition**: extract visible forms of people, animals, mounts, weapons, props, buildings, places, and scenes from reference images into an evidence-grounded bilingual symbol catalog.
2. **Scene prompt writing**: combine those anchors into cinematic image prompts with a dominant subject, readable action, affected or reacting subjects, environmental response, and a five-dimension camera/render plan.

### The hard proper-noun rule

Do not assume names such as Guan Yu or Zhou Yu are visual nouns that an image model will understand. Do not treat Red Hare, Fangtian halberd, Green Dragon saber, paired swords, or Dilu as sufficient descriptions. A proper noun is an identity label only; it never replaces visible form.

For every important person, object, horse, animal, artifact, or building, expand the description according to its importance in the frame. For Guan Yu on Red Hare with the Green Dragon saber, describe the tall warrior's vermilion face, long chest beard, blue headwrap and layered green robe; the large deep-crimson horse with broad chest, glossy short coat, red mane and tail, black hooves, dark leather bridle and saddle; and the body-length pole saber with a broad upturned crescent blade, carved ridge, metal socket and red tassel. For Liu Bei on Dilu, describe the long ears, long arms, green robe and paired straight double-edged swords, plus the pale large horse, white blaze, strong shoulders, dark tack, saddle and moving hooves.

### Five dimensions for scene prompts

Subject & Setting, Aesthetic, Camera & Optics, Color & Light, and Post & Render. Establish the subject hierarchy, primary action, affected subject, and visible environmental result before adding camera and rendering terms. This prevents a flat inventory of names and props.

### Evidence and copyright

Use official text only for names, categories, affiliation, story or campaign scope. Visual labels require image observation. Keep image URLs, source types, and verification states in evidence files; put uncertain details in `BLOCKED.md`. Image access is not reuse permission. Review copyright, trademarks, publicity, brand, license, and derivative-use limits before public or commercial use. This Skill is not legal advice and does not preserve a recognizable living artist's personal style.
