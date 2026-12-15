# JIEKE AI Visual Tag Abstractor Schema

## A. Visual catalog record

```text
## 原名称中文 / Original Name English

### 中文
叙事性标识：具体人物或群体、动作、关系、环境反应和结果
画风：超写实，UE5，IMAX，ARRI ALEXA 65
标签：短标签，短标签
题材：短标签
色彩：短标签
场景：一句话可见环境描述
形态：身体或建筑结构
尺度：相对尺度与取景
独特标识：至少三个对象特有锚点
轮廓：外轮廓
材质：可见表面材料
装备或构件：武器、工具、建筑部件或地标

### English
Narrative Cue: concrete action, relation, environmental response and result
Style: ultra-realistic, UE5, IMAX, ARRI ALEXA 65
Tags: short tags
Theme: short tags
Color: short tags
Scene: one-sentence visible environment
Form: body or construction form
Scale: relative scale and framing
Distinctive Marks: at least three object-specific anchors
Silhouette: readable outer contour
Material: visible surface materials
Equipment or Components: weapons, tools, building parts or landmarks
```

## B. Scene prompt template

```text
### 编号 中文场景名 / English Scene Name

**中文提示词**
主体与环境置景：主体位置 + 主动作 + 受影响对象 + 环境响应 + 可见器物形态
美学调性：具体类型与质感
视听摄影与光学系统：焦距 + 光圈 + 机位/运动 + 构图 + 画幅 + 全身/中远景 + 避免脸部特写
色彩光影：物理光源 + 色彩对照 + 主次分离
后期渲染特效：IMAX + ARRI ALEXA 65 + UE5 PBR + HDR + 少量物理特效

**English prompt**
Subject & Setting: subject position + primary action + affected subject + environmental response + visible object forms
Aesthetic: concrete genre and texture
Camera & Optics: focal length + aperture + camera position/movement + composition + aspect ratio + full-body/medium-wide + no face close-up
Color & Light: physical source + palette contrast + subject separation
Post & Render: IMAX + ARRI ALEXA 65 + UE5 PBR + HDR + restrained physical effects
```

## C. Proper-noun expansion checklist

A name is an identity pointer, not a visual description. For every important named item, answer the relevant questions before writing the prompt.

| Item | Expand into visible questions |
|---|---|
| Person | What body proportion, age impression, hair/headwear, clothing layers, armor, weapon or tool, and action are visible? |
| Weapon | How long relative to the body? What are the shaft, handle, blade/head, guard, socket, rings, tassel, engraving, color, wear, and grip? |
| Mount / animal | What species or body type, size, coat/scale color, mane, horns, wings, hooves/claws, tack, and movement are visible? |
| Building / place | What massing, roof/spire, door/window, wall material, repeated motif, landmark, and subject relation are visible? |

For a scene such as “关羽骑赤兔挥青龙刀”, the expansion should mention the tall warrior's vermilion face, long chest beard, blue headwrap and layered green robe; the large deep-crimson horse's broad chest, glossy short coat, red mane, black hooves, dark leather bridle and saddle; and the body-length pole saber's broad upturned crescent blade, carved ridge, metal socket and red tassel. The short names may remain as labels, but the model must receive the visible shapes directly.

For “刘备骑的卢”, expand the rider's long ears, long arms, green robe and paired straight double-edged swords; expand the mount as a large pale horse with a white blaze, strong shoulders, dark bridle, saddle and moving hooves. Adjust the amount of detail to each object's importance in the frame.

## D. Review checklist

- The record or prompt belongs to the requested object or scene.
- Names and labels are paired correctly in Chinese and English.
- Visual claims are supported by an observed image or explicitly marked creative.
- Every important proper noun has been expanded into visible form; no weapon, horse, person, artifact, or building is left as a bare name.
- The scene has a dominant subject, a primary action, an affected or reacting subject, and an environmental consequence.
- Secondary subjects respond or occupy meaningful depth; they do not form a lineup.
- Camera and composition preserve whole-body or medium-wide readability when requested.
- No face close-up or source rendering style is inherited by default.
- English character or scene blocks stay within the requested character limit.
- Evidence URLs and rights notes stay out of the main prompt text.
- Unconfirmed facts and version conflicts are recorded in `BLOCKED.md`.
