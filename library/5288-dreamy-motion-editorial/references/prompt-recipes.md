# Prompt Recipes

## Required Prompt Order

Write prompts in this order:

1. Semantic extraction: Keep / Fade / Remove
2. Negative-space target and hero scale
3. Selective source preservation
4. Composition and camera position
5. Action and motion hierarchy
6. Lighting behavior
7. Color direction
8. Optical behavior
9. Analog texture
10. Emotional tone
11. Rendering constraints

Do not start with adjectives such as “beautiful, dreamy, cinematic.” Begin with what the image must remain.

Do not preserve the entire background by default. Extract one hero, one essential gesture or object, one native accent color, and no more than two contextual cues.

Negative space must not be blank or static. In the default dream-haze mode, use 35–55% of the frame for broad directional motion veils, stretched translucent secondary forms, and light-color trails; use only 15–30% as genuinely quiet tonal space. Preserve 2–4 secondary people, flowers, fabric edges, vehicles, papers, foliage, or architectural fragments as large blurred motion masses rather than deleting everything.

## Chinese Image-to-Image Template

```text
只严格保留原照片中的【唯一主体身份/面部特征/关键关系或动作/一个关键物体/一个原生强调色】。不要完整保留整个背景，不要逐一复刻所有建筑、招牌、车辆、行人、家具和杂物。

先进行构图提炼：Keep【主体、关键动作或物体、最多两个环境线索】；Fade【招牌、次要建筑、人群、车辆、家具、树叶和纹理】；Remove【无关小物件、重复人物、高对比杂乱元素和多余颜色】。将画面的【45–70%】重构为低信息留白，通过低对比薄雾、半透明色场、纸张般柔光、大块渐变、简化建筑残影或浅景深虚化实现。

允许重新裁切、移动主体和改变主体在画面中的占比。主体默认占画面【25–40%】，但留白不能是静止空白。画面约【35–55%】必须由具有方向性的动态模糊氛围构成，真正安静的纯色或雾面区域只占【15–30%】。

建立三个运动景深层：
- 前景掠影：使用贴近镜头的人物肩膀、衣料、花瓣、手、纸张、车辆边缘或植物形成大面积高速方向性虚影，可以部分遮挡画面边缘。
- 中景拖影：保留 1–3 个次要人物或物体，将其拉伸为半透明的运动轮廓，仍可辨认运动方向，但不出现清晰面孔和细节。
- 背景光色流：将远处建筑、灯光、树影、车辆和色块沿同一视觉方向拉成柔和光带、色彩拖尾和模糊建筑残影。

构图与镜头：【景别、机位、主体位置、运动流向】；主体的【脸部平面/眼神/手势/产品轮廓/花心】保持相对清晰，作为唯一视觉锚点。主体周围必须有明显的“清晰与高速流动”对比，而不是人物站在一块空白渐变背景前。

动态机制：【主机制具体描述】；如使用辅助机制，仅加入【辅助机制】，动态主要发生在次要人物、近景遮挡、衣料、头发、花瓣、反射光或环境中，不让整张照片均匀模糊。

光线：【原有光线方向】基础上形成【逆光边缘/窄光束/局部高光晕染】，高光周围出现克制的 halation，暗部保留有颜色的层次，不制造大面积白雾。

色彩：以【冷色环境底色】为主，使用【暖色高光】作为有限对比，保留原照片中的【身份色/服装色/物体色】，减少杂色，不做廉价全局高饱和。

光学质感：真实慢门拖影或镜头扩散，柔焦来自运动、玻璃、反射、浅景深或扩散滤镜；细到中等胶片颗粒，降低数码微对比度，轻微色散与套色偏移，克制暗角和扫描胶片质感。

整体情绪：【朦胧记忆/青春残影/诗意疏离/安静孤独】，高级、克制、梦幻但不奇幻，像偶然捕捉到的一帧旧电影，而不是套用社交媒体滤镜。

输出要求：【画幅比例】，摄影写实，主体可辨认，肢体结构正确，文字与标志保持准确，不新增人物、花朵、首饰或服装。
```

## English Image-to-Image Template

```text
Strictly preserve only the source photo's [single hero identity, facial structure, essential relationship or action, one key object, and one native accent color]. Do not preserve the entire background, reproduce every building, sign, vehicle, pedestrian, piece of furniture, or small object, or treat all source details as equally important.

First compress the scene into Keep / Fade / Remove. Keep [the hero, essential gesture or object, and no more than two contextual cues]. Fade [signage, secondary architecture, crowds, vehicles, furniture, foliage, and texture]. Remove [unnecessary small objects, duplicated people, high-contrast clutter, and excess color accents]. Rebuild 45–70% of the canvas as low-information negative space using low-contrast mist, translucent color fields, soft paper-like light, broad tonal gradients, simplified architectural ghosts, or shallow optical diffusion.

Permit reframing, asymmetric subject placement, edge cropping, and a changed subject-to-canvas ratio. Let the hero occupy roughly 25–40% of the frame by default. Negative space must not be blank or static: approximately 35–55% of the frame should be filled with broad directional motion atmosphere, while only 15–30% remains genuinely quiet tonal space.

Build three motion-depth layers:
- near-lens directional motion veil: a large blurred shoulder, body, flower, hand, fabric, paper, vehicle edge, or foliage mass crossing the frame edge;
- midground secondary-form drag: retain one to three secondary people or objects as stretched translucent moving silhouettes without readable faces or small details;
- background light and color trails: smear distant architecture, light, foliage, traffic, and color blocks into directional bands, soft trails, and atmospheric ghosts.

Composition: [camera distance, angle, hero placement, and motion direction]. Keep the [face plane, eye line, hand gesture, product contour, label, or flower center] relatively legible as the single visual anchor. The visual impact must come from the contrast between the stable hero and surrounding high-energy movement, not from placing the hero against an empty gradient.

Primary optical mechanism: [specific mechanism]. If needed, add only [one support mechanism]. Place motion mainly in secondary figures, near-lens obstructions, fabric, hair, petals, reflected light, or environmental movement; never blur the entire frame uniformly.

Lighting: build from the existing [light direction] with [rim light, narrow shafts, or localized highlight bloom]. Add restrained halation only around credible highlights. Retain colored information in the shadows and avoid global white fog.

Color: use [cool environmental field] with limited [warm luminous accents]. Preserve the native [clothing, skin, flower, or product accent]. Reduce miscellaneous hues instead of applying global saturation.

Optical and analog texture: physically believable slow-shutter drag or lens diffusion, softness motivated by movement, glass, reflection, shallow depth of field, or a diffusion filter; fine-to-medium film grain, reduced digital micro-contrast, mild chromatic aberration, slight color-registration imperfection, restrained vignette, subtle scanned-film texture.

Emotional tone: [fragmented memory, youthful transience, poetic distance, quiet loneliness]. Premium, restrained, dreamlike but not literal fantasy; an accidentally captured frame from an old film rather than a social-media filter.

Output: [aspect ratio], photographic realism, recognizable subject, correct anatomy, accurate text and logos, no invented people, flowers, jewelry, costumes, or props.
```

## Universal Negative Prompt

```text
literal full-scene reconstruction, busy detailed background, equal-detail composition, static empty background, no motion atmosphere, insufficient dynamic blur, weak motion coverage, tiny insignificant motion streaks, all secondary people removed, cluttered signage, too many readable objects, identity drift, different person, face replacement, beautified generic face, altered age, altered ethnicity, duplicated subject, extra person, extra limbs, extra fingers, fused hands, broken anatomy, melted face, unreadable product label, warped architecture, uniform Gaussian blur, subject fully out of focus, excessive fog, white haze covering the image, fantasy sparkles, fairy dust, magical portal, dream clouds, random flowers, random petals, invented jewelry, invented costume, plastic skin, waxy skin, beauty retouching, HDR halos, crunchy clarity, oversharpening, extreme teal-orange grade, neon cyberpunk, cheap wedding photography, cosplay, stock-photo smile, generic social-media filter, heavy grunge, large fake light leak, dense poster text, watermark, logo mutation
```

## Preservation Add-ons

### Portrait

```text
Preserve exact facial proportions, eye spacing, nose and mouth shape, hairstyle, age, skin tone, expression, and clothing. Keep one face plane readable; place blur in surrounding layers.
```

### Couple or Group

```text
Preserve the number of people, each person's identity, relative height, spacing, gaze, and interaction. Do not merge bodies or duplicate faces. Choose one shared gesture or central face as the sharpness anchor.
```

### Product or Object

```text
Preserve silhouette, proportions, materials, label placement, typography, logo geometry, and functional details. Use reflections or passing light around the object, not across critical text.
```

### Flower or Plant

```text
Preserve species cues, petal count impression, stem direction, and dominant native color. Keep one blossom center or petal edge readable while foreground blooms dissolve into optical color.
```

## Mechanism Modules

### Crowd Drift

Chinese:

```text
主体保持稳定，周围经过的人群、肩膀、衣袖和近景轮廓形成具有方向性的慢门拖影，运动轨迹沿街道透视掠过主体，像真实手持相机在拥挤环境中使用较慢快门拍摄；禁止软件径向模糊。
```

English:

```text
Keep the hero stable while passing bodies, shoulders, sleeves, and near-lens silhouettes form directional slow-shutter trails following the street perspective, as if captured handheld with a genuinely slow shutter; no software radial blur.
```

### Floral Diffusion

```text
利用画面中真实存在的花朵和叶片构成贴近镜头的彩色虚焦层，花色在深绿或蓝黑暗部中形成蜂蜜黄、珊瑚橙和花粉色光晕，至少保留一个花心、花瓣边缘或主体手势清晰，不增加不存在的花种。
```

### Glass Memory

```text
通过真实窗玻璃或镜面形成一层克制的错位反射，让环境灯光和色彩轻轻穿过主体，只出现一次可解释的面部或轮廓叠影，保持透视、窗框和人物肢体结构正确。
```

### Backlit Halation

```text
沿原有逆光方向强化发丝、肩线、花瓣或物体边缘的暖金色轮廓光，高光周围产生扩散滤镜般的局部晕染和少量窄光束，暗部仍保留冷色细节，不把整张图漂白。
```

### Low-Angle Color Field

```text
使用低机位仰拍，让主体压在大面积钴蓝、深青或墨绿色负空间前，前景保留少量植物、衣摆或物体边缘形成深度，画面图形感强但仍像真实摄影。
```

### Passing Gesture

```text
使用原场景中合理存在的手、衣料、头发、纸张、叶片或掠过的光线，在画面一侧形成方向性虚影；主体脸部、关键姿势或产品轮廓保持稳定，不改变故事内容。
```

## Worked Examples

### Flat Indoor Selfie

Route: Passing Gesture + restrained Backlit Halation.

Preserve the face, hairstyle, shirt, seated posture, and room. Introduce a soft near-lens curtain or hair-edge sweep on one side only, then shape a plausible warm window glow behind the cheek and shoulder. Use dusty cyan shadows, warm cream light, gentle grain, and low micro-contrast. Do not add crowds, flowers, mirrors, or fantasy particles.

### Night Street Portrait

Route: Glass Memory + subtle Crowd Drift.

Preserve the person's face, clothing, and street location. Use one window or vehicle reflection crossing the frame and allow distant passersby or lights to drag horizontally. Keep the face plane readable through the reflection. Use ink blue, deep cyan, restrained amber, and coral light.

### Product Photo

Route: Passing Gesture or Backlit Halation.

Preserve exact geometry and label text. Sweep reflected light or translucent fabric around the object perimeter while keeping logos untouched. Use a controlled cool field with one warm highlight, subtle diffusion, and fine grain. Never add flowers unless present in the source or requested.

## Poster Copy Module

When requested, provide:

- title: 1–6 words
- optional subtitle: one short line
- metadata: date, location, or edition number
- placement: use existing negative space
- type direction: restrained serif, neo-grotesk, or narrow sans

Do not ask the image generator to render long exact text. Recommend adding final typography in a design tool when spelling matters.
