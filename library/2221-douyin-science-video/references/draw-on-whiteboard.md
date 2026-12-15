# 共享画布累积绘制｜G4–G6 接口与实现

本附录统一定义原画显露、知识标注、指认和保持。画风、事实核验、旁白、确定性字幕、声音、G1–G6六个制作确认点及统一标题确认沿用主文件。一个 `comicPanels` 项代表一张持续画布，可承载多个关联知识章节与 beat；章节划分不触发换图，只在 G4 已说明不可合并原因的画布边界切换。

## 1. 唯一生产数据

生产输入维护在 `assets/镜头图层清单.json`：`schemaVersion=7`、`visualMedium=whiteboard-ink-explainer`、`referenceGrammar.mode=narrated-whiteboard-build`、`channelVisualProfile={"id":"zh-ink-explainer-v5","version":5}`，画布 `canvas={width:1080,height:1920,fps:30}`。`presentation` 必须显式填写 `draw-on` 或 `static`；有旁白正文只能使用 `draw-on`，`static` 只允许无旁白的确定性 CTA 或明确无声转场。新故事的图片生成输入同时维护顶层 `sourceAssets[]`；已有故事没有该字段时不迁移。

保留既有 `comicPanels`、语义 cue、声音与视听索引。每项的 `file` 是实际原画，`startFrame/endFrame` 是全局半开区间；`drawPlan` 和事件使用**画布内**整数帧，局部帧等于全局帧减画布起点。`static` 无需 `drawPlan` 或绘制输出，但其区间不得与任何旁白 cue 相交。

绘制画布的 TypeScript 类型与手笔变换维护在 [draw-on-geometry.ts](../assets/draw-on/draw-on-geometry.ts)。通用结构如下；标记v2的ink/fill字段保留旧契约，v3引入且v4沿用的字段与source模式以文末契约为准：

- `drawPlan.baseColor`：必填 `#RRGGBB` 底色，新故事默认显式填写 `#E8DFCF`；用户指定其他颜色时沿用其选择。完成态、绘制画布与静态片尾保持本期底色一致；这是新故事制作默认值，不改变已有清单或组件回退行为，沿用 `schemaVersion=7`。
- `drawPlan.baseFile?`：可选的精确画布尺寸纯色文件；默认省略，直接从 `baseColor` 开始。背景不包含建筑、家具、自然环境、人物、标题或关系；所有知识内容通过绘制事件建立。纯底不加入逐笔墨线 mask；已启用的顶部辅助标题仅在独立合成层读取，不进入baseFile或本附录知识绘制数据，见[动画技术附录第13节](local-remotion-visual-workflow.md#13-统一标题与顶部标题层)。
- `drawPlan.completeFrame`：最后一个新增内容或标注完成后的理解窗口起点。每张画布至少60帧，结束与此时点之间至少30帧；该窗口可指认已有内容，不能再新增绘制。
- `drawPlan.regions`：原画内容区域，字段为 `id`、新故事必填的 `semanticObjectId`、`shape`、可选 `protectedRegions`。`shape` 使用矩形 `[x,y,width,height]` 或多边形点数组。需要分时出现、与其他对象接触、遮挡或组合的独立对象，优先在区域中提供 `sourceFile`、`inkMaskFile`、可选 `accentMaskFile`，v2复用同尺寸 RGB 与二值mask输入，无独立源时仅在无歧义对象沿用画布原画；v3–v5每个对象提供RGBA源层、真实线稿和sourceToneMaskFile，按文末源色契约落实。
- `drawPlan.layoutPolicy`：新故事必填 `objectClearancePx=16`、`complexOutlineTargetPx=24`、包含全部 `semanticObjectId` 的 `objectOrder`、`overlapExceptions`、`mobileMinVisibleObjectWidthPx`和 `mobileContentMinSpanPx=[width,height]`。后两项约束手机端实际对象宽度及完成态包络，默认基线200 px、`[850,950]`。旧可选字段 `maxPassiveNarrationFrames` 仅用于明确约定过该上限的设计；新编排使用讲解用途，不默认设置统一停留秒数。每个重叠例外包含两个对象 ID、`contact/holding/occlusion` 类型与事实理由；例外双方所有区域必须使用独立 `sourceFile` 和 `inkMaskFile`。
- `drawPlan.annotations`：独立的关系路径、圈选或文字定义。
- `drawPlan.events`：按开始帧排序的事件，统一包含 `id`、`kind`、`targetIds`、`semanticCueIds`、`startFrame/endFrame`。
- v2的 `inkMaskFile` 必填，为与画布等大的二值灰度 PNG，白色标记实际墨迹；`accentMaskFile` 可选，只标记实际点彩范围，不能与墨迹重叠。两种 mask 均不包含纸底、预置底板环境或未画的矩形空白；需要后续绘制的环境对象按实际语义另行归属。
- v2的 `inkPath` 只允许 `skeleton`；`inkRadius`（默认4）、`brushRadius`（默认24，本期按点彩细度选择）单位为画布像素。沿连续线段落墨，残余墨点提前编入实际路径；同一区域按事先编排的结构顺序选择起点与后续笔画，不因端点更近而反转有明确方向的笔画；不采用网格整块补线。

顶层 `annotationFontFile` 在使用文字标注时必填，引用本地环境中的真实 Wawati SC 字体绝对路径。仅在渲染进程内读取，不复制字体进故事交付目录。字幕也使用同一字体身份；笔杆文字直接绘入手笔 PNG，不受此字库限制。

### 原画区域与事件分离

知识上有先后意义的部件拆成独立区域，再用事件指定顺序；区域内部骨架只能提供候选墨迹几何，必须另行编排正常结构顺序；骨架不能证明真实笔顺，也不能决定跨对象的绘制顺序。同一 `semanticObjectId` 的全部 `reveal` 必须形成一个连续对象块并服从 `objectOrder`：按具名局部结构完成该完整小图后才写关联标注或转向下一个对象；不要跨全身分轮廓、身体和最后补脸三遍。对象块内可以保持或指认；下一对象开始后禁止返回前一对象补普通结构。只有旁白明确按部件讲解时，才拆成名称和职责清楚的子对象。

对象间距、复杂轮廓目标、接触对象分层和完成态总图用途沿用主文件基线。这里的可见间距按最终画布中的完整前景（线稿、颜色及明暗）像素计算；使用独立源层时仍以同尺寸全画布 mask 保持统一坐标，不能依靠矩形所有权或连通域自动拆分。

### 正常笔顺的执行边界

汉字逐笔资料优先复用本机已有数据，固定仓库、逐字文件位置、离线加载和缺字处理见[本机汉字笔顺数据](local-environment.md#汉字笔顺数据的本机优先复用)。本机可用时直接使用，不为读取或复制已有数据询问网络下载。

主文件“正常绘画、书写与有效移动”是制作要求。现有 `render_draw_on.py` 的 `covered_ink_strokes`、`_group_skeleton_strokes` 和文字骨架遍历只提供几何候选，不具备汉字规范笔顺或对象结构理解能力；原有 `--check` 成功不能证明符合该要求。不得直接将其自动排序结果作为新制作的最终书写路径。

在制作数据中为绘画保存对象、部件、阶段及有序笔画；为文字保存字符序号、字符、笔顺依据和逐笔有序路径、对应笔画覆盖范围。数据属于直接制作内容，和实际资源映射关联维护，不另建审计文档。保留各笔方向；骨架提取不得重新排序这些已编排路径。真实字体层决定最终外观，每笔只显露本笔尚未覆盖的字形像素，不能因宽笔刷提前揭开相邻或相交的后续笔画。

使用前必须让实际绘制入口消费这些数据，并使预检查和实际渲染共同检查：字符序号与原文一致；笔画序号完整且不回跳；笔画起终点和方向与输入一致；墨迹与笔尖使用同一进度；抬笔不落墨、只连接相邻两笔；不重复描画无新增内容的路径；本笔结束再进入下一笔，全部完成后不存在突然补齐。部件级路径同样按结构顺序消费，禁止末尾遍历残余像素回补已结束部件。

绘画入口已支持下文drawingOrderVersion=2的完整区域层级与实际完成边界，文字入口消费有依据的ordered-text数据。正常顺序仍须先由G4/G5编排，不能把几何候选自动命名后当成结构依据。执行新制作时用有交叉笔画、连续折笔、多字标注和跨部件绘画的实际行为测试验证；缺少可靠路径时报告缺项，不回退为骨架排序、网格擦除或剩余像素兜底。现有故事不自动重渲染。

### 单图与素材板

`sourceAssets[]` 每项包含 `id`、`mode=single|grid`、`file`、`size`、`backgroundColor`、`rows`、`columns`、`outerPaddingPx`、`gutterPx`、`cellSafeInsetPx` 和 `cells`。只允许 `1×1`、`1×3/3×1`、`2×3/3×2`、`3×3`，对应1、3、6、9个单元。每个 cell 包含全板坐标 `cropRect`、全板尺寸二值 `contentMaskFile`、裁切后的 `outputFile/outputMaskFile`、`semanticObjectId`、`targetPanelId` 和 `targetRegionId`。

素材板外边距、格缝及内容安全内缩均至少16 px；裁切框必须是规则网格计算出的精确单元，不接受跨格宽矩形。内容 mask 必须完全落在本格安全区且非空，不能进入外边距、格缝或其他格；mask 之外的可见像素必须等于 `backgroundColor`，防止遗漏的对象或背景串格。原始素材板保留，裁切输出使用 mask 生成透明 RGBA 单图及同尺寸二值 mask：

```bash
"$SKILL_PYTHON" \
  "$SKILL_DIR/scripts/prepare_asset_sheet.py" \
  "$STORY_OUTPUT_ROOT/故事名称/assets/镜头图层清单.json" \
  --root "$STORY_OUTPUT_ROOT/故事名称" --check
```

检查通过后去掉 `--check` 正式导出。裁切输出不是最终 draw-on 输入；G5 再把单图按设计坐标放入同尺寸全画布源层和 mask。必须接触、握持或遮挡的组合场景只用独立单图，不拆进素材板的不同格。

v2区域绘制范围与墨迹或点彩mask相交，每个对象先ink、后可选fill；禁止仅填充。v3–v5使用下方源色契约中的完整前景与source有序结构笔迹，不用矩形显露替代逐笔。

区域不必覆盖整个画布；没有归属的像素保持统一纯色背景。区域所有权按 `(sourceFile, inkMaskFile, accentMaskFile, sourceToneMaskFile)` 的显式组合分组。未覆盖源与 mask 的普通画布区域仍共享原有矩形/多边形所有权；同组区域重叠时，数组中后面的区域拥有重叠像素，保护区必须由同组后续区域接管，不能用无归属保护掩盖错误。同一 `sourceFile` 下使用不同显式 mask 的语义区域是独立源层，即使包围矩形相交，也不能扣除彼此 mask 内的真实墨迹。独立 `sourceFile` 同样属于另一源层，不扣除已有图层的像素：例如房间先完整绘出，人物随后按自己的墨迹与点彩叠上，不能提前挖出人形或矩形空位。每个区域必须有可用墨迹并被显露事件引用；区域顺序决定同组归属，事件决定实际绘制先后。

环境不得由底板预置；解释需要的地面线、建筑或其他环境对象另设区域并按语义绘制。所有主体共用坐标，空间和接触关系必须清楚；细节按知识辨识需要选取，留白供后续补充，不规定低笔画数或追求满屏复杂插画。原画始终提供真实 RGB 像素，显露阶段不重染或强制黑白化。

### 四种事件

| kind | targetIds 与附加字段 | 行为 |
|---|---|---|
| `reveal` | 恰好一个区域；v2为ink/fill，v3–v5为source | v2先描线后可选点彩；v3–v5在具名结构内逐笔形成真实线稿和源色，每个对象恰好一次source |
| `annotate` | 恰好一个标注 ID | 逐步绘出路径或真实字体文字，之后持续保留 |
| `point` | 一个或多个已显露目标；`points` 为指认路径，`pointReason` 为明确提醒理由 | 只在需要观众查看指定内容时沿路径引导注意；手笔可见但不产生墨迹 |
| `hold` | 已显露目标列表，或空列表 | 画布不变；较长读图隐藏手笔，已编排短间隔可抬笔衔接 |

`reveal`、`annotate` 和 `point` 必须引用本画布的有效语义 cue，且全片区间完全位于所引 cue 的真实配音窗口内。多个 cue 只有在时间上相邻或重叠时才形成联合窗口，禁止用最早开始至最晚结束的大包络跨过无关 cue；`alignedPause/visualHold` 不得绑定或延长活动事件。每个有旁白的 cue 必须从开始到结束被引用同一 cue 的活动事件或显式 `hold` 完整覆盖。旁白 hold 必填 `holdReason`，可覆盖真实讲解所需时长；不得为了时间覆盖伪造 `point`。独立无声区段只保持或切镜，末页过渡按下文片尾规则合成；同一连续语义窗口内换气不冻结绘画，也不要求拆成静音hold。事件串行且不重叠；显露、标注和指认至少2帧，保持至少1帧。

显露及标注不强制逐事件隐藏。当前引入段可先完整准备所需主体，后续按原句补名称、关系和指认，不在开场预画无关后文答案。事件末帧完成预期覆盖，`endFrame`为下一状态起点；新增内容仍在 `completeFrame` 前完成。普通抬笔可见且不落墨，相邻短动作可连续衔接，较长读图隐藏。时序问题在G4/G5修正，不挪动旁白或增加总时长。

### 固定画板

每个 draw-on 画板从进入到离开始终使用1080×1920最终坐标、`scale=1` 和零位移。生产数据禁止 `openingCamera`、`cameraMoves` 或其他画布变换字段；Remotion 不得对画板视频添加缩放、平移、回落、推拉或关键帧变换。首个实际发声cue之前主画板保持纯底并隐藏手笔，独立顶部标题可从第0帧显示；开始绘画后使用真实笔尖位置和同源轨迹，不额外等待以造成空开场。首个或低位主体尺寸不合适时返回G4调整最终固定布局，不能移动画板补救。

卡通手笔是唯一允许移动的画面层。真实笔尖始终与新增墨迹或指认目标同坐标；对象、知识文字、关系线和笔尖不得进入字幕硬保护区。手笔整体位于字幕层下方，手腕或前臂可以从字幕后方经过，但不产生墨迹、不影响字幕坐标，也不带动画板。

### 独立标注

所有标注包含唯一 `id`、关联的 `subjectIds`、解释含义 `meaning` 和颜色 `color`。区域和标注 ID 在画布内不能重复。`meaning` 保存在制作数据中，不作为屏幕文字；说明线条表示方向、流程、因果、归类还是强调，避免视觉关系超出事实依据。给文字作引线的路径记录 `bindsTextId`，其两端必须分别实际接触关联对象和该文字的实际字形边界或文字框边缘；提示文字须放在对象邻近留白，以局部短线连接，禁止横跨画板的长引线、悬空折线或只停在文字附近。`drawPlan.leaderMaxLengthPx` 控制引线折线总长，1080×1920 画布省略时为 180 px；超过即报错并要求把文字移近。除对象端按线宽容差接触的小区外，引线路径不得覆盖任何插画可见像素。

- 路径：`kind=path`、`points`、`width`，可选 `closed=true` 绘制闭合圈选，或 `arrow=true` 在最后一段添加箭头；两者不同时使用。圆/弧通过足够平滑的点列表示，算法不猜关系走向。路径和箭头含线宽后的完整范围必须在画布内。
- 严格布局中的开放关系路径若连接两个或更多对象，须用 `fromSubjectId` 和 `toSubjectId` 明确首尾对象；首末点分别接触对应对象的实际可见像素，线路与其他文字、路径及第三方对象保持 `objectClearancePx`。文字引线继续使用 `role=leader` 与 `bindsTextId`，不填写关系线端点字段。
- 文字：`kind=text`、`text`、`rect=[x,y,width,height]`、`fontSize`、`color`、`strokeColor`、`strokeWidth`。只用理解确需的名称及少量关键词，单行且不得用全文代替图解。普通知识标签沿用主文件基线的颜色、字号、描边和例外语义，不继承正文的白字黑粗边。正文字幕样式独立保留。
- 文字由真实字体独立生成 RGBA 图层，包含描边的字形边界必须落在 `rect` 内；缺字、字体身份不符或尺寸不足直接失败，不压扁文字或回退字体。`revealStyle=draw` 是唯一允许的知识文字显露方式（省略时仍为 draw）；`appear` 明确报错，不自动迁移。全部知识文字从真实落笔位置沿笔尖轨迹渐进写出，可有至多一帧准备状态，必须按正常阅读顺序逐字书写，汉字采用有依据的规范笔顺，写完一字再写下一字。禁止整词突然显示、文字先出现后补手笔或笔尖与显字脱节。名称可在解释后的节点写出，但必须安排足够书写和阅读时间，不以2帧整词显露冒充逐笔书写；完成文字持续保留供回指。正文字幕与静态片尾 CTA 不属于此接口。
- 标注位于原画上方、手笔下方，但层级不能成为压图的理由。存在知识文字时必须显式填写 `drawPlan.textClearancePx`，1080画布不得低于16；每条知识文字的实际字形外扩该值后必须与本画布全部插画墨线和点彩可见像素分离，不能用0或省略字段规避肉眼可见的碰撞。预检查与实际渲染入口使用真实字形和真实原画 mask 执行同一检查，报错包含画布、文字 ID、留白值和重叠像素数，不自动移动文字。已经完成的标注不会被后续原画显露覆盖；后续对象也不得画入标注保留区，底部字幕不重复绘制这些图中名称。

### 示例

以下仅展示字段与依赖关系，不预设故事时长、字号、区域数或实际坐标；G4 按旁白设计，G5 根据实际图片落实。

```json
{
  "id": "chapter-a",
  "file": "assets/panels/chapter-a.png",
  "presentation": "draw-on",
  "startFrame": 0,
  "endFrame": 180,
  "semanticCueIds": ["intro", "explain", "name", "relation", "recall"],
  "drawPlan": {
    "baseColor": "#E8DFCF",
    "inkMaskFile": "assets/panels/chapter-a-ink.png",
    "accentMaskFile": "assets/panels/chapter-a-accent.png",
    "completeFrame": 120,
    "textClearancePx": 16,
    "layoutPolicy": {
      "objectClearancePx": 16,
      "complexOutlineTargetPx": 24,
      "mobileMinVisibleObjectWidthPx": 200,
      "mobileContentMinSpanPx": [850, 700],
      "objectOrder": ["subject-object"],
      "overlapExceptions": []
    },
    "regions": [
      {"id": "subject", "semanticObjectId": "subject-object", "shape": {"rect": [240, 600, 300, 400]}}
    ],
    "annotations": [
      {"id": "name", "kind": "text", "text": "主体", "rect": [250, 1050, 280, 80], "fontSize": 48, "color": "#B34A42", "strokeColor": "#B34A42", "strokeWidth": 0, "subjectIds": ["subject"], "meaning": "识别当前对象"},
      {"id": "direction", "kind": "path", "points": [[550, 800], [800, 800]], "width": 6, "color": "#784C40", "arrow": true, "subjectIds": ["subject"], "meaning": "当前对象的方向"}
    ],
    "events": [
      {"id": "outline", "kind": "reveal", "revealMode": "ink", "targetIds": ["subject"], "semanticCueIds": ["intro"], "startFrame": 0, "endFrame": 20},
      {"id": "explain", "kind": "hold", "targetIds": ["subject"], "semanticCueIds": ["explain"], "holdReason": "保留已画主体供旁白解释", "startFrame": 20, "endFrame": 40},
      {"id": "color", "kind": "reveal", "revealMode": "fill", "targetIds": ["subject"], "semanticCueIds": ["explain"], "startFrame": 40, "endFrame": 70},
      {"id": "name", "kind": "annotate", "targetIds": ["name"], "semanticCueIds": ["name"], "startFrame": 70, "endFrame": 90},
      {"id": "relation", "kind": "annotate", "targetIds": ["direction"], "semanticCueIds": ["relation"], "startFrame": 90, "endFrame": 120},
      {"id": "recall", "kind": "point", "targetIds": ["subject", "name"], "pointReason": "旁白明确要求观众对照主体与名称", "points": [[390, 750], [390, 1090]], "semanticCueIds": ["recall"], "startFrame": 120, "endFrame": 145},
      {"id": "hold", "kind": "hold", "targetIds": ["subject", "name", "direction"], "semanticCueIds": ["recall"], "holdReason": "保留完成态供旁白回指", "startFrame": 145, "endFrame": 180}
    ]
  },
  "drawOutputs": {"video": "animation/draw-on/chapter-a.mp4", "tipTrack": "animation/draw-on/chapter-a.tip.json"}
}
```

## 2. 固定卡通手笔

随包默认源为 `$SKILL_DIR/assets/drawing-tool/pen.png`。G5 逐字节复制到当前故事 `assets/drawing-tool/卡通手笔.png`；不得生成、寻找、编辑、重编码、裁边、抠图、压缩、改字或从旧故事回退。

顶层 `drawingTool` 的资产身份与几何基线固定如下；每期只增加 `displayWidth` 和路径，`rotationDeg` 必须保持为 `0`：

```json
{
  "assetId": "whiteboard-hand-pen-v1",
  "file": "assets/drawing-tool/卡通手笔.png",
  "assetSha256": "f38a1fc0d204576d34560ca19ca41565e7193f9478b409b3ee686ec15038c6e9",
  "sourceSize": [260, 260],
  "displayWidth": 240,
  "tipAnchor": [20, 20],
  "rotationDeg": 0
}
```

手笔只能做等比缩放和平移，禁止旋转、翻转、镜像、倾斜、裁切或重编码。竖屏中始终保持权威 PNG 的正向：笔尖在左上，手腕和前臂向右下延伸。布局与碰撞必须使用透明像素真实外框，不能只按笔尖或名义矩形估算。

## 确定性片尾 CTA

生产数据顶层必填；以下展示用户明确选择默认文案时的数据，实际两行读取本期制作选择：

```json
{
  "productionChoicesVersion": 1,
  "fixedCta": {
    "lines": ["关注我", "带你了解更多 AI 知识"],
    "fontFamily": "Wawati SC",
    "fill": "#FFFFFF",
    "stroke": "#000000",
    "strokeWidth": 4,
    "center": [540, 960],
    "minDurationFrames": 30
  }
}
```

新制作使用 `minDurationFrames=30`（30 fps 下 1 秒）；旧数据中显式声明的 `minDurationFrames=60` 继续按 60 帧校验，不自动改写旧产物。正文画布与其他独立场景的最短 60 帧规则不套用于 CTA。

全片恰好一个 `presentation=static`、`staticKind=fixed-cta` 的末页，必须在完整旁白文件（含尾部静音）结束后从末页切入，首帧完整显示，持续至少30帧（1秒）。前一画板的纸底淡出和配乐延续按[片尾过渡规则](local-remotion-visual-workflow.md#8-换页与片尾)实现。CTA 由 Remotion 按上述固定样式及本期确认的 `fixedCta.lines` 绘制，不接受 `file`，不从图片识别文字，也不得擅自改为同义文案。`productionChoicesVersion=1` 允许默认或自定义的两行文字，必须与 `故事设计.md` 的本期选择一致；未声明版本的旧故事保留原固定文案校验。其他明确无声转场如需静态图片，必须填写 `staticKind=image` 和 `file`，不能冒充 CTA。

随包手笔的源和运行副本都是260×260、8-bit RGBA、24284 bytes，具有上述 SHA-256。自有手笔按 [G5](../steps/G5.md#2-固定卡通手笔运行副本) 配置独立的资产 ID、源路径及实际参数。PNG 同时包含透明背景和可见手笔，不按白色阈值抠图、不裁去透明边界。所有几何均以未裁切源像素计，不维护笔杆文字框、字号或独立旋转。

整张 PNG 使用 `toolMatrix`：按 `displayWidth/sourceWidth` 缩放，再旋转，最后平移使锚点直接对齐轨迹坐标；手笔自身缩放与旋转保持不变，画板不参与任何坐标变换。修改源图或锚点时同步更新唯一映射。旧 `drawingTool.label` 被校验器明确拒绝，使用独立透明 PNG，删除该字段。

逐帧轨迹中的 `visible` 决定手笔显示，`penDown` 表示落笔。绘画、书写和普通抬笔持续可见，不强制事件边界隐藏；较长hold隐藏，短衔接hold可输出 `phase=pen-up-transition,penDown=false`，不新增墨迹或冒充指认。显式 `point` 仍须有非空 `pointReason`，按24px容差触达声明目标并停在最后目标附近，拒绝绕远路线。活动可见手笔连续低于1px的静止上限仍为12帧；程序还核对绘画进度没有反复冻结。

### 连续绘画与短移笔的执行

新设计在 `drawPlan.handContinuityPolicy` 填写 `shortTransitionMaxFrames`，默认27帧（30fps下约0.9秒），可按动作间距调整；只控制相邻已安排动作的衔接，不决定讲解或读图时长。同一准备/讲解单元内的下一动作已确定且路线直接时才衔接，不把长hold拆短以维持可见。

完整绘画段按事件 `[startFrame,endFrame)` 连续推进，不从音量或字词起止另建“可绘帧”集合。沿具名部位及规范笔顺建立路径，再计算累计弧长；墨迹覆盖与笔尖共用同一单调进度。几何插值在绘制器内完成，保留笔画方向、字序、覆盖归属和抬笔标志；不对Remotion手笔另加滤波，不把抬笔终点改回最近新墨迹点。弧长恒速为默认实现；有意调速仍须连续，不以换气为停笔开关。

共享绘制器提供 `path_arc_lengths()`、`sample_path_at_distance()`、`short_transition_limit()` 供有序适配器复用。实际轨迹保存 `pathProgress`；机械检查核对无逐事件闪现、进度单调、短移笔不落墨、较长hold隐藏、末帧覆盖和字幕保护区。原色与笔顺检查不变，连续轨迹不代表用户已认可观感。

## 3. 本地渲染与机械校验

先读[本地环境](local-environment.md)。使用现有 OpenCV、NumPy、Pillow、fontTools 与 FFmpeg/ffprobe，不安装依赖、不下载模型。输入中的媒体和输出路径相对故事根目录；系统字体使用明确绝对路径。生产检查同时读取 `captions/语义字幕.json`、`story/配音稿.md` 和 `story/视听时间轴.json`；缺失时停止。G5 只检查全部输入并制作全部素材，G6 渲染用户已确认素材对应的全片：

```bash
"$SKILL_PYTHON" \
  "$SKILL_DIR/scripts/render_draw_on.py" \
  "$STORY_OUTPUT_ROOT/故事名称/assets/镜头图层清单.json" \
  --root "$STORY_OUTPUT_ROOT/故事名称" --check
```

G6 移除 `--check`；局部修复加 `--panel <画布ID>`。输入检查包括素材板、固定画风版本、固定手笔契约、路径、区域归属、语义对象顺序、主内容 `x=80–1000` 真实可见像素边界、真实像素间距、声明式重叠、关系线端点、确定性字幕映射、字幕首字发声帧、双向 cue 覆盖、连续 narrated hold 上限、手机端对象最小可见宽度、完成态内容包络、读图保持与短移笔、`pointReason`、独立无声区段与连续段内换气的区分、字体身份与字形边界、事件和画布时序。安全区使用原画 ink/accent mask 与标注 RGBA alpha，不使用名义矩形代替实际像素。实际渲染时才创建输出目录。

实现边界：

- [render_draw_on.py](../scripts/render_draw_on.py) 为唯一入口。v2原画墨迹与点彩mask分离；v3真实线稿与原图源色明暗mask分离；实际原画像素沿连续笔迹进入持久底层，独立标注使用持久 RGBA 上层，最终按层合成。后续原画显露不会擦除已有标注。
- [whiteboard_paths.py](../scripts/whiteboard_paths.py) 保留骨架细化、8邻域追踪与路径排序，来源提交 `696a7243c0e6ffb6827676e539c2ca5ebae2bf6b`，许可证为 [whiteboard-LICENSE.txt](../scripts/whiteboard-LICENSE.txt)。不从 Downloads 动态导入代码。
- 墨迹mask在G5按实际线稿落实，不从复杂风景的纹理推断笔画。`inkMaskFile` 只能来自素材中真实存在的深色线稿或作者提供的独立墨线层，禁止把 alpha/support 外轮廓、腐蚀边界、膨胀边界或对象剪影合成进墨线 mask；素材没有真实墨线时直接失败，不得回退为自动描边。v2沿骨架候选线段显露原RGB墨迹；v3按有序真实墨线与局部上色数据推进；零散墨点仍逐点纳入轨迹，不整格补出图片。v2上色笔刷只能作用点彩mask，抬笔不留连接线。
- 独立 `sourceFile` 为 RGBA 时，必须先用其原 alpha 与 `baseColor` 正确合成再进入逐笔显露；禁止直接 `.convert("RGB")` 丢弃 alpha。半透明抗锯齿边缘不得被当成不透明深色像素，否则会形成统一加粗外框和模糊边缘。完成帧的对象像素须与同一 RGBA 源层在纸色上的标准 alpha 合成结果一致。
- 关系路径使用明确点列；文字从真实字体生成独立层，再按字序显露。完成事件时检查该事件预期的原画像素或标注覆盖，不要求整张画布恢复原图的所有像素，也不在末尾整图补洞。
- 缺覆盖、未知目标、对象顺序回跳、未声明重叠、间距不足、关系线错绑或交叉、抢先标注、越界、事件重叠、活动事件超出语义窗口、知识文字压图、字幕保护区碰撞、指认未触达目标或活动手笔停顿超限均直接报错，不自动改时长或移动标注。保持阶段不作新的像素修改，指认仅更新手笔轨迹。
- 使用独立 FFmpeg 进程编码静音 H.264、30fps、精确画布尺寸与帧数。逐笔中间片必须使用 `libx264 -crf 0 -pix_fmt yuv444p`，禁止先压成低码率 `yuv420p` 后再由 Remotion 二次有损编码；最终发布成片再按兼容要求编码一次。不在 OpenCV 进程导入 PyAV。原色精确性指编码前数组。

`tip.json` 是派生逐帧数据：`panelId,width,height,fps,durationInFrames,frames`。每帧包含 `x,y,visible,penDown,phase,regionId,eventId`；活动绘画段还记录 `pathProgress`；`regionId` 可指当前区域、标注或首个指认目标。轨迹不复制生产坐标、语义字幕或事件计划，不能手改轨迹掩盖原计划错误。

## 4. Remotion 接入

将 [ComicDrawOnSequence.tsx](../assets/draw-on/ComicDrawOnSequence.tsx) 和 [draw-on-geometry.ts](../assets/draw-on/draw-on-geometry.ts) 复制到本故事 `animation/` 并在实际入口导入。预先加载各画布轨迹，以 panelId 组成 tracks；不要让异步加载时间控制绘制进度。

```tsx
<AbsoluteFill>
  <ComicDrawOnSequence panels={manifest.comicPanels}
    drawingTool={manifest.drawingTool} tracks={tracks} />
  <AbsoluteFill style={{zIndex: 2}}>{/* 正文字幕与 CTA */}</AbsoluteFill>
  {/* 旁白、BGM、事件音效按已有映射独立接入 */}
</AbsoluteFill>
```

在 composition 的0帧挂载一次；内部 Sequence 使用画布全局起点，子组件读取画布内帧，不二次减起点。画布视频内已经包含知识标注，Remotion 不另画一遍；手笔位于其上，字幕和 CTA 最上层。

视频静音，public 根指向本故事，画布与 composition 完全一致；不额外 cover 裁切、拉伸、缩放、平移或推拉。Remotion 直接读取 `tip.json` 原始逐帧位置，禁止对手笔单独平滑、限速、补点、延迟或重定时。字幕留在固定画板容器外的最上层；手笔仅按原始笔尖坐标移动。同一画布跨章节的语义变化不重挂画布；只有下一项 `startFrame` 才切换。静态画面明确填写 `static`。回顾页、总结页或片尾复用 draw-on 完成态时，静态文件必须在来源画布最后一次渲染后从最新输出的指定完成帧重新生成；来源对象、mask、标注、颜色、箭头或事件变化时，所有下游复用文件同时失效并刷新。

最终 Remotion 只执行工程与媒体机械校验；AI/子代理不播放、试听、抽帧评价或审核画面与听感。正文和 CTA 入口仍须注册并等待真实本地 Wawati SC。手笔组件不接收 `fontFamily`，不加载字体或叠加 SVG 文字，只显示固定一体 PNG。

## 5. 辅助工具验证

仅在绘制工具变化时运行，不给正常制作添加额外流程：

- `scripts/test_draw_on.py`：原色、累积、活动事件首帧准备位置、笔尖与新增像素同源、旧几何算法的最近端点续画与反向（仅历史实现测试，不作为正常笔顺依据）、晚出现标注、持久覆盖、字形精确恢复、16px知识文字留白、语义窗口、字幕硬保护、指认触达与绕路拒绝、活动跳距与停顿、保持、纯色背景保留与预画底板拒绝、独立对象出现前无挖洞、时序与依赖失败、真实编码。
- `scripts/test_asset_sheet.py`：单图与3/6/9格、16px外边距/格缝/内容安全区、规则裁切框、跨格与贴边拒绝、原板保留、透明单图/mask导出，以及裁切素材进入全画布 draw-on 的集成回归。
- `scripts/test_draw_on_geometry.cjs`：一体 PNG 锚点、固定画板、原始笔尖坐标、手笔大小不变、半开画布切点与层级。
- `scripts/test_draw_on_integration.py`：临时合成素材通过真实1080×1920、30fps Remotion合成，覆盖共享画布内多个语义阶段、文字、关系路径、跨阶段指认、必要换图和静态结尾，并作 TypeScript 检查；开场增加真实合成帧的笔尖、主体位置、固定字幕、开始描线及固定画板检查。

合成回归测试媒体自动清理，不使用 ImageGen、不改现有故事。它只是短时程序接口夹具，不属于故事交付、不交付用户、不形成确认步骤，也不评价内容或观感。

### 引线与提示文字对应

新设计的文字引线以 `kind=path`、`role=leader` 明确用途，并必须用 `bindsTextId` 绑定同画布的文字，不能绑定自身、未知 ID 或非文字；普通关系线、流程箭头、圈选不强制绑定。引线与文字的 `subjectIds` 必须一致且仅引用对象区域。提示文字安排在对象邻近留白，以不跨越其他内容的局部短线连接，禁止横跨画板的长引线。路径从对象画向文字，对象端接触已显露的实际墨线或点彩像素，文字端接触实际字形边界或文字框边缘，栅格容差为线宽一半加1像素；除对象端允许的接触小区外，引线的实际线条像素不得覆盖任何插画可见像素。预检查与渲染入口共同用真实原画 mask 校验，不以对象区域框代替实际内容。对象必须先完整；引线在紧邻相关准备段依次画出，紧接手写文字，中间无其他事件或空档。版本3文字实际完成时对应口播开始；版本1、2保留原触发契约，不能借大窗口拖入下一项内容。程序只机械校验绑定、端点、第三方穿越、线条交叉、顺序和碰撞，实际指引效果由用户确认。

`role=leader` 漏填 `bindsTextId` 时明确报错；已有显式 `bindsTextId` 的路径同样执行全部引线校验，不需要自动迁移。未声明引线用途且没有绑定的路径按普通关系线处理，绘制器不从 `meaning` 文案猜测用途；G4/G5 须核对文字引线已明确标记。


## 讲解编排契约

新制作及以后明确授权的讲画重排显式填写顶层 `teachingPlanVersion=3`，保持schemaVersion=7与视觉版本不变。版本1、2及未声明契约的旧故事继续按原接口校验，不自动迁移或改写。原词文案及完成对齐的创作要求只维护在主文件“引导文案与口播完成对齐”；这里定义执行字段和时间边界。

所有正文范围按Unicode码点半开区间引用已确认原稿，窗口使用全片整数帧，事件使用画布局部帧。计时来自同一真实字词时间轴；不得从已经排好的事件倒推原文或伪造时间。

- drawPlan.teachingUnits及readyObjects沿用现有结构：所有对象须有唯一准备截止点及setupSourceTextRange、requiredSourceTextRange，所有有声cue归属一个单元；对象在首次观察节点前完整，关联文字不得打断未完成对象。准备段及活动事件只引用同一单元内连续、有实际声音覆盖的cue。
- 文字annotation新增textSourceRanges：按原文顺序列出非空、互不重叠的正文范围，来源为speechAnchor.sourceTextRange及同一讲解单元已引入的相关对象名称，不得引用该对应范围之后的后文；至少一段须覆盖本次对应口播的具体出现位置，不能从别处凑同音或相同词。annotation.text删除空白及展示标点后，须严格等于这些原文片段的顺序拼接；允许删减与标点排版，不同义改写、换词或改数字；片段边界不得截断captions.protectedSourceRanges中的术语、数字与单位。条件、否定、数量和单位不可因精简而失去原意，这项语义取舍由制作及用户确认负责。
- 用户明确指定或采纳改写时，可在该条文字中增加`userApprovedText={text,approvedBy:"user",approvalContext}`，text必须与实际显示文案完全相同，approvalContext记录本次明确确认的上下文。此时textSourceRanges仍指向真实对应原句，作为依据而非逐字来源；仅免除原词拼接相等检查，真实口播锚点、准备窗口、完成帧、对象与空间约束全部保持。不因题材或模型建议自动填写用户授权，也不改确认旁白及字幕。
- speechAnchor继续使用cueIds、sourcePhrase、sourceTextRange、startFrame、endFrame定位“开始讲对应内容”的原文及真实口播窗口。sourcePhrase须严格等于原文切片，范围须被cueIds完整覆盖；cueIds按字幕顺序连续且属于同一单元。startFrame/endFrame是对应口播的窗口，不再用作提前书写事件的包络。
- speechAnchor新增preparationSourceTextRange：提前书写使用的紧邻相关原文范围，必须在对应原文之前，二者之间只允许空白或展示标点。范围由书写事件semanticCueIds覆盖，同一单元内连续，不跨独立无声段。事件semanticCueIds引用实际正在书写时的准备段cue，可以包含完成帧相交的对应口播cue，不强制与speechAnchor.cueIds相同。
- 将对应原文首个实际发声字符向下取整为目标帧T。文字事件最后绘制帧为panel.startFrame+event.endFrame-1，须为T或T-1；起点不早于准备段实际发声起点及当前画板。G5用真实字形覆盖和规范末笔预测，G6从同源绘制输出核对首次完整字形与末笔实际完成，两者均须为T或T-1；不能仅检查声明的endFrame。
- 普通关系路径也绑定其对应口播及准备段；文字引线与目标文字共用完全相同speechAnchor，在对象完整后先画线再紧接写字。引线不单独要求在T结束，文字负责组内完成对齐；路径端点、接触、避让、连续事件及共享语义窗口仍按引线规则检查。
- speechAnchor.revealMode仍可为synchronous或delayed；delayed须有revealReason并选择真正揭示的原句。版本3两种模式都按该原句起点检查完成，不放宽为“说完后再写”。
- 每个活动事件仍引用teachingUnitId与teachingIntent，hold/point使用已完成焦点及具体理由；逐句覆盖、正常笔顺、完整字形、对象顺序、字幕保护与同源手笔仍强制检查。每段文字至少安排“规范笔画数+1”帧，作为拒绝极短整词闪现的最低机械边界，不能作为正常书写速度目标。
- 缺失、异常或未解决字词计时不能用于编排，禁止自动重识别、对齐或重试。窗口不足按主文件的精简、拆分、相关重排处理，仍不可行则明确报告原句及所缺窗口。

旧契约：版本1保留speechAnchor.cueId与单cue窗口；版本2保留cueIds与事件semanticCueIds一致、触发范围在首条cue内、首次落墨在触发词发声期间（允许向前一帧），跨相邻cue写完及原有delayed检查。版本3不能通过省略版本、字段或沿用旧检查回退。

scripts/teaching_plan.py检查来源、准备窗口、对应口播及对象依赖；ordered_text.py以真实字形/笔顺预测并复核完整像素与末笔；render_draw_on.py将版本传入实际入口。轨迹新增annotationVisiblePixels、annotationTotalPixels、annotationStrokeComplete，数值由真实累积字形alpha、完整源层和末笔路径进度产生，不读事件结束时间填造。程序不判断语义相关性、观感或替用户放行。

## v3–v5共用的源色逐笔与首次布局接口

新默认为 `channelVisualProfile={id:zh-ink-explainer-v5,version:5}`，具体画风见[栏目视觉档案](channel-visual-profile.md)。v3、v4、v5 共用源色逐笔、规范文字、布局与开场检查，v2 沿用 ink/fill。继续按工程锁定的版本读取，`schemaVersion=7`，新讲画编排为 `teachingPlanVersion=3`。

- 每个region必填sourceFile（全画布RGBA）、inkMaskFile（真实线稿二值mask）、sourceToneMaskFile（包括肤色、服装、器物与柔和明暗的其余前景二值mask，可为空）、orderedSourceFile及plannedVisibleSize=[width,height]。两mask互斥，联合严格等于源层alpha>0，完整前景必须处于本区域所有权内；全页ink为各层ink联合，全页sourceTone为各层tone联合扣除全页ink。v3–v5不同时提供accentMaskFile。
- plannedVisibleSize是G4的实际可见宽高设计目标，正数；G5/G6按完整前景包络计算，每个维度偏差不得超过10%，不提供可增大的容差字段。
- 每个对象恰好一个revealMode=source事件，沿局部结构连续完成；v3–v5不能混用ink/fill事件。对象完成及cue窗口仍服从现有讲解编排契约。
- 新制作的orderedSourceFile采用下文schemaVersion=2与drawingUnits层级。已有schemaVersion=1、structureOrder、part数据按原契约读取，不自动转换。两版均保留连续strokeIndex、paintRole=ink或tone、points、lockedStart、lockedEnd、directionRule、coverageRadiusPx和coverage=[[x,y,pointIndex],...]；路径、像素及源色约束不变。
- coverageRadiusPx以实际画布为单位；最大局部半径按1080宽为ink=4px、tone=24px同比换算。覆盖像素距对应真实笔迹点不得超半径，不能把整块像素挂在远处或末尾笔迹上。抬笔只沿直接路径移动，不留连接色；新墨迹和笔尖使用同一弧长进度。完成帧必须自然达到源层在纯纸底上的标准alpha合成结果，缺覆盖立即失败，禁止补图。
- 依附插画的v3–v5文字annotation必填anchorSubjectId，须为本画板region.id且属于subjectIds。原典引文、条款等自身即可表达知识的独立文字可显式使用standalone=true，此时subjectIds必须为空且不得填写anchorSubjectId或绑定引线；仍完整执行原文来源、规范笔顺、口播完成时点、文字避让与字幕检查，不为满足锚点而增加无用途图形。以实际字形至该完整前景的最近欧氏距离检查，1080宽最多100px（同比缩放），保留已有16px文字避让及字幕保护；不得用增大文字框或长引线规避。语义归属由设计负责，程序不自动评语义。
- compositionPlan.openingStates为各画板所属的开场检查数组，每项为{globalFrame,requiredReadyIds,purpose}。requiredReadyIds非空且仅引用本板真实对象区域；purpose说明具体观看任务。首次检查在首个实际发声cue起点后60–120帧，再在150帧及300帧附近检查（后两点允许1帧取整差，仅在旁白仍持续时安排）。跨板时放到实际所属画板；声明对象的source事件最后一帧须不晚于检查帧，并满足plannedVisibleSize及其他尺寸要求。不得以文字、空区域或未来对象替代已形成主体。程序不判断数量是否丰富或观看效果。

共用prepare_source_layers.py接受--source、--ink-mask、可选--content-mask、--output-dir、--canvas-size及--rect。透明原图复用原alpha，不透明原图必须提供明确完整对象mask；RGB不经颜色筛选或重染。输出source.png、ink.png和tone.png，用返回路径写入现有素材映射，不另建运行记录。具名结构及原图mask由制作阶段编排，脚本不自动决定叙事顺序、不对素材审美评分。

G4负责预期比例、可见尺寸、图文组和开场观看任务；G5依据真实原图落实并更新两套完成态；G6消费同一有序数据，不重新决定顺序或调色。机械检查通过不替代G1–G6制作确认及统一标题确认。

### v3–v5规范文字的实际入口

v3–v5文字annotation还须提供orderedStrokeFile，实际入口无可靠资料时失败，不回退文字骨架。沿用ordered-text数据：text、fontIdentity=DFWaWaSC-W5、characters（characterIndex、character、source、strokeCount）及strokes（characterIndex、character、strokeIndex、source、points、lockedStart、lockedEnd、coverage）。source指向本机逐字笔顺资料或有依据的数字/符号资料；程序核对原字符、资料笔数、逐字逐笔顺序、锁定方向及与实际字体层完全一致的唯一像素归属。每笔覆盖必须位于真实字形内，距对应路径点不超过字号的四分之一；交叉像素归属后续笔时不得提前显示。该数据是G5制作资料，共用入口消费并以同一进度生成笔迹与笔尖；规范依据由制作负责，程序不将骨架连续视为笔顺证明。


## 完整绘制区域契约：drawingOrderVersion=2

新制作顶层显式填写drawingOrderVersion=2，保持schemaVersion=7、teachingPlanVersion=3及默认视觉v4；所有对象的orderedSourceFile必须为schemaVersion=2、kind=ordered-source、objectId=region.id。未声明或明确为1的旧故事继续按原契约处理，不迁移其他故事。

ordered-source v2包含有序drawingUnits数组和strokes。每个单元为{id,name,maskFile,children?}：id稳定且在文件内唯一，name表明真实内容，maskFile相对该orderedSourceFile所在目录，必须为同画布尺寸、0/255二值PNG；children为有序子单元数组，省略表示叶单元。顶层mask互斥且联合严格等于sourceFile的alpha>0；每个父mask严格等于其子mask的无重叠联合，原图真实透明空隙不进入mask。单元是素材内部的绘制范围，不是新画布对象，不对相接的内部单元强加16px分离。

每笔新增unitId，仅绑定叶单元。叶单元顺序取drawingUnits树的深度优先顺序，不另以生成编号或自由文字覆盖。每叶先真实ink后tone；实际没有ink像素的叶可只有tone，不伪造墨线。编译前核对整个区域层级；编译时要求每笔路径和coverage属于该叶的真实mask、保持锁定方向、唯一像素归属与笔刷距离。进入下一叶前必须完整覆盖当前叶，并关闭已经完成全部孩子的父单元。旧structureOrder/part不作为v2顺序依据；不能借改名把已关闭父区域的像素放进后文。

实际渲染使用同一编译路径、弧长、像素归属和单元结束边界；到达边界时检查已经形成的实际像素mask是否覆盖该单元及已完成父单元。缺口在转移时即失败，即使最终图完整也不能继续。禁止自动追加“剩余/连接/补色”单元，禁止完成帧贴图。mask只校验归属，绝不作为整块显露或擦除形状。

G4确定自然起点、相邻区域推进和主题例外；G5按真实原图落实完整单元mask及有依据的结构路径。骨架、最近端点及坐标只可辅助提取或适配几何，不能决定最终跨结构顺序或反转方向。程序不推断哪一块地形属于哪一人物，也不将单元名、位移统计、最终图片一致当作自然绘画的证明；真实范围与观看效果仍由制作和用户确认负责。

几何准备辅助入口为scripts/prepare_source_order.py的build_source_order(object_id, ink, tone, drawingUnits, base_dir)。先由制作给出完整单元mask树，并在每个叶单元提供有序strokeGuides=[{id,name,direction:"as-authored",points:[[x,y],...]}]，坐标为全画布实际像素。辅助脚本只在该实际mask内提取几何候选、按具名引导适配方向与局部进度，不生成语义分区、不进行最近端点贪心选路，也不自动追加残余单元。缺少具名引导即失败；手工已编排的可靠路径也可直接写入v2 strokes，不强制走此辅助入口。
