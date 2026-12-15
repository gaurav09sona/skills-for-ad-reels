# G4–G6 技术附录｜本地 Remotion 漫画页与视听合成

本文件只保存本地 Remotion 的数据结构、坐标和实现原语。G4、G5、G6 的完整流程和用户确认规则分别位于 [`../steps/G4.md`](../steps/G4.md)、[`../steps/G5.md`](../steps/G5.md)、[`../steps/G6.md`](../steps/G6.md)。本附录不新增确认步骤，也不是另一套制作流程。

机械校验边界统一见[主文件](../SKILL.md)“机械校验与交付”。本附录的帧、采样、接缝检查仅指时间索引与属性数值计算；生成后的画面与听感只由用户人工确认，代理不抽帧、试看、试听或评价。

## 1. 统一坐标常量

```text
composition: 1080 x 1920
fps: 30
criticalTopBoundary: 196 for headerTitle.layoutVersion=2, otherwise 252
safeLeft: 80
safeRight: 1000
captionMaxWidth: 920
subtitleBottomMargin: 500
subtitleBottomY: 1420
ctaCenterX: 540
ctaCenterY: 960
defaultCaptionFontSize: 76–84
minimumCaptionFontSize: 68
```

所有完整漫画页使用统一画布坐标。1080×1920 成片中，讲解主体、关键部位及动作关系应完整呈现在 x=80–1000 内，即左右各留 80 px；同时保护动作双方及接触关系，不能只让主体中心落在范围内。局部特写保护本页正在讲解的结构及必要连接，不要求整个对象入镜；背景和非关键陪衬可铺满画面。其他画布宽度 W 按比例换算为 x∈[W×80/1080, W×1000/1080]，提示词同时表述为“左右各预留约 7.4% 画幅”。安全区以最终可见成片为准，源图经过适配、裁切、缩放或位移后仍须保留该构图要求；只核对源图尺寸不能证明主体安全。正文知识避让区按顶部标题布局版本确定，新排版为顶部0–196px，旧排版沿用0–252px。独立辅助标题按[第13节](#13-统一标题与顶部标题层)使用其中的专用区域，不将知识图解移入顶部。正文字幕完整可见边界底边固定为 y=1420，但每条 cue 必须按实际 `x/y`、`measuredWidthPx`、`measuredHeightPx` 与描边计算完整可见矩形，并向四周外扩24px作为字幕硬保护区；字幕显示期间，画布内容、知识标注、路径和真实笔尖不得进入。完整手笔位于字幕下方，可从字幕后方经过。除实际字幕字形及其保护区外，上方区域全部供当页布局使用，不额外保留固定空白带。画板始终固定，不允许任何缩放、平移或回落。`masterReference` 是构图、风格或人物参考，`file` 是实际参与渲染的完整页面。

正文字幕完整可见边界的底边固定为 y=1420（距底500px）。正文字幕的默认且硬性样式为白色填充 `#FFFFFF`、黑色正值描边 `#000000`，默认描边宽度 4 px；不得使用米白填充、白色描边、阴影或发光，除非用户明确改样式。CTA 的两行字形、行距和描边作为一个整体，几何中心固定为 `x=540、y=960`，无底板、无阴影、无旁白，不使用正文字幕底边约束。以下为需用户明确选择的默认候选文案，实际使用本期已确认的两行；确定性绘制、字体和位置保持固定：

```text
关注我
带你了解更多 AI 知识
```

新制作的 `productionChoicesVersion=1` 与 G2 的本期制作选择配合使用；共用校验器逐字比较 `fixedCta.lines`。未声明此版本且没有本期选择区块的旧故事继续校验原固定文案，不迁移旧数据。两行非空、无隐藏字符及换行，字体仍为真实 Wawati SC；G4 对实际字形和布局负责，不能让长文案自动溢出或变成第三行。`fixed-cta` 的“固定”指确定性呈现方式，不表示所有故事必须使用相同文案。

## 2. 共享画布清单与故事调度

G4 规划、G5 落实实际图片、G6 按全片帧读取。新制作数据在 `assets/镜头图层清单.json` 中集中维护 `sourceAssets` 与 `comicPanels`；标题、提示、字幕、CTA 及音频沿用各自的生产数据。`sourceAssets` 保存原始单图/素材板和可复现裁切关系，`comicPanels` 只引用已经裁切、定位并转换为全画布输入的生产素材。

```ts
type ComicPanelSpec = {
  id: string;
  shotIds: string[];
  beatIds: string[]; // 同一画布可承接多个知识章节中的理解步骤
  claimIds: string[];
  file?: string; // draw-on 与 staticKind=image 必填；fixed-cta 禁止填写
  masterReference?: string;
  generationPlanId: string;
  channelVisualProfileId: 'zh-ink-explainer-v5' | 'zh-ink-explainer-v4' | 'zh-ink-explainer-v3' | 'zh-ink-explainer-v2'; // 新制作 v5，旧工程按锁定版本
  panelPurpose: string;
  visualWithoutText: string;
  stateDescription: string;
  continuityNote: string;
  semanticCueIds: string[];
  startFrame: number;
  endFrame: number; // 全片半开区间 [startFrame, endFrame)
  transitionIn: 'none' | 'cut'; // 首页可为 none，后续页面使用 cut
  presentation: 'draw-on' | 'static'; // 有旁白正文只能 draw-on；static 仅无旁白 CTA/转场
  staticKind?: 'image' | 'fixed-cta';
  drawPlan?: DrawPlan;
  drawOutputs?: {video: string; tipTrack: string};
};
type SourceAssetCell = {
  id: string;
  row: number;
  column: number;
  cropRect: [number, number, number, number];
  contentMaskFile: string; // 与原始素材板等尺寸的二值灰度 mask
  outputFile: string; // 自动裁出的透明 RGBA 单图
  outputMaskFile: string;
  semanticObjectId: string;
  targetPanelId: string;
  targetRegionId: string;
};
type SourceAsset = {
  id: string;
  mode: 'single' | 'grid';
  file: string;
  size: [number, number];
  backgroundColor: string;
  rows: 1 | 2 | 3;
  columns: 1 | 2 | 3;
  outerPaddingPx: number; // >=16
  gutterPx: number; // >=16
  cellSafeInsetPx: number; // >=16
  cells: SourceAssetCell[]; // 数量只能为1、3、6、9
};
type ComicManifest = {
  schemaVersion: 7;
  drawingOrderVersion?: 1 | 2; // 新制作明确为2，旧数据不自动补值
  productionChoicesVersion?: 1; // 新制作必填；缺省仅供旧故事原契约
  visualMedium: 'whiteboard-ink-explainer';
  referenceGrammar: {mode: 'narrated-whiteboard-build'};
  channelVisualProfile: {id: 'zh-ink-explainer-v5'; version: 5} | {id: 'zh-ink-explainer-v4'; version: 4} | {id: 'zh-ink-explainer-v3'; version: 3} | {id: 'zh-ink-explainer-v2'; version: 2};
  annotationFontFile?: string; // 使用图中名称时必填，真实 Wawati SC 本机文件
  canvas: {width: 1080; height: 1920; fps: 30};
  drawingTool?: DrawingTool;
  footerIp?: FooterIpSpec; // 仅用户选择后启用；定义见第12节
  fixedCta: {
    lines: [string, string]; // 本期用户明确选择的两行，不能回填默认代替确认
    fontFamily: 'Wawati SC'; fill: '#FFFFFF'; stroke: '#000000'; strokeWidth: 4;
    center: [540, 960]; minDurationFrames: 30;
  };
  sourceAssets?: SourceAsset[]; // 新故事使用；旧故事不自动迁移
  comicPanels: ComicPanelSpec[];
};
type StoryTimelineEntry = {
  id: string;
  storyBeatId: string;
  semanticCueIds: string[];
  sourceTextRange?: [number, number];
  timingBasis: 'alignedVoice' | 'alignedPause' | 'visualHold' | 'transitionBoundary'; // 活动事件只能 alignedVoice
  startFrame: number;
  endFrame: number;
  shotIds: string[];
  panelIds: string[];
  bgmCueIds: string[];
  soundCueIds: string[];
  visualOnly?: boolean;
  holdReason?: string;
};
```

- 页面 ID 全片唯一，实际文件可读取；所有帧为整数，区间非空、单调且覆盖所需画面时间。
- 新故事的 `sourceAssets` 只允许1、3、6、9个单元，行列分别为 `1×1`、`1×3/3×1`、`2×3/3×2`、`3×3`；外边距、格缝和内容安全内缩均至少16 px。原始素材板不参与渲染，裁切输出经全画布定位后才进入 `drawPlan.regions`。
- 新故事的每个 draw-on 区域填写 `semanticObjectId`，并由 `drawPlan.layoutPolicy` 维护16 px对象间距、24 px复杂轮廓目标、对象顺序和必要接触例外；这些字段的唯一详细定义见[卡通逐步绘制附录](draw-on-whiteboard.md)。
- 每个主要 beat 对应画布中的对象、过程、关系或判断进展；多个知识章节的 beat/shot 可以引用同一画布，由 `beatIds/shotIds` 关联。`panelPurpose` 和 `visualWithoutText` 说明画布承担的叙事信息，底部字幕隐藏后仍可保留必要图中标注。
- 停留时长遵循[主文件节奏规则](../SKILL.md#漫画页覆盖与叙事节奏)，跨相邻同图同状态记录合并计算；实际时长由 startFrame/endFrame 表达，不设统一 maxStaticFrames=90。draw-on 新增内容在页面结束前至少30帧完成，holdReason 说明理解窗口，窗口内可无墨迹回指，不能突破最短停留要求，CTA 独立按至少 30 帧（1秒）保持。
- `cut` 切换帧显示进入页的初始状态（draw-on 为统一纯色背景，不含场景或文字；static 为无旁白 CTA/转场原画）；任何旁白 cue 与 static 页面相交都属于机械错误。
- `story/视听时间轴.json` 使用 `StoryTimelineEntry[]` 关联页面、字幕和声音，页面明细以 `comicPanels` 为唯一来源。
- 统一使用此结构，不维护旧版数据接口或读取分支。修改 skill 不自动改动现有故事。

`DrawPlan`、`DrawingTool` 的字段及可直接复用组件唯一维护在[卡通逐步绘制附录](draw-on-whiteboard.md)。`DrawingTool` 必须引用固定资产 `whiteboard-hand-pen-v1`、权威绝对路径、固定 SHA-256、`sourceSize=[260,260]`、`tipAnchor=[20,20]` 与 `rotationDeg=0`，只能等比缩放和平移。画布默认逐步绘出；固定 CTA 显式为 `staticKind=fixed-cta` 并由 Remotion 绘制确定性文字，不读取 CTA 图片。缺少 presentation 或事件数据即为不完整输入。

## 3. 漫画页合成

```text
Composition
├── ComicDrawOnSequence（含独立标注的画布视频 / 静态原画与 cut 时序）
│   └── DrawingHand（包含栏目文字的一体化 PNG，整图变换）
├── FooterIpLayer（仅已启用故事；在原有画板输出之上、字幕之下，保留手笔前景）
├── TextLayers（正文字幕、顶部辅助标题及 CTA；不重复画布标注）
├── CtaLeadIn（末页纸底覆层，在片尾有效时作为画面顶层）
└── AudioMix（旁白、BGM、场景拟音/动作音效）
```

Remotion 根据全片帧读取已确认的画布片段，原画区域与独立标注已经按事件累积合成；相关知识章节引用同一画布时持续保留内容，不因章节或字幕变化重置。图片适配及变换使用第 1 节定义的最终画布安全范围；若源图比例不同，不默认用居中裁切或放大铺满而破坏已设计的关键内容位置。根据既有构图和呈现参数保留受保护内容，draw-on 在 G5 按主文件例外做必要区域定位，结果只写入 drawPlan，不新增质量审核或检查文件；生成后的主体实际位置仍由用户人工审核，不能把提示词或参数核对说成视觉验收。字体和图片加载完成后提交渲染帧，文字与音频参数来自已有权威生产数据。 本期 `fixedCta.lines` 必须随同一套数据进入 `selectComposition` 和最终渲染；文案变化时重新解析 composition，不能只替换渲染调用的 `inputProps` 而沿用旧 composition 的已解析参数。

## 4. 页面叙事与节奏

按 G2 选择的主线与 G4 事件推进画面，可表达生活场景、人物行动、动物行为、结构、地图、时间线或过程对照，不统一画成关系图。保持前文对象位置及关系可回看，内部结构、地图、时间线或场景重现按知识需要组织；不强制每段配一张新的完整插画。

## 5. 素材路径与复用

角色/道具造型基准和构图参考用于保持一致性，原画显露读取每张画布的 `file`，初始背景默认采用统一 `baseColor`，可选 `baseFile` 也仅为相同纯色，知识标注读取 `drawPlan.annotations`。G5 将实际路径回填到既有页面清单，G6 复用该清单；路径、尺寸和数据检查与用户的画风、艺术及听感验收分别说明。


## 6. 固定文字样式与字幕数据形状

默认文字范围遵循 G4。普通知识标签的颜色、字号、描边、语义例外和文字留白统一遵循主文件机械基线；正文与CTA继续使用白字黑描边。笔杆栏目文字已固化在固定手笔 PNG 中；`drawingTool` 不含 `label`，程序不得叠字或修改。随讲解新增的知识标注只维护于 `drawPlan.annotations`，引用真实 Wawati SC。默认正文 `textStyles.body` 硬性为白色填充 `#FFFFFF`、黑色描边 `#000000`、正值描边宽度4 px、`background=null`、`shadow='none'`。

```ts
type TextStyle = {
  fontFamily: 'Wawati SC';
  fontPostScriptName: 'DFWaWaSC-W5';
  fontWeight: 400;
  fontFile: string; // 本次核对过身份的本地字体绝对路径
  fill: string; // 当前视频风格下锁定的文字色
  strokeColor: string; // 当前视频风格下锁定的描边色
  strokeWidth: number; // 大于 0；按文字用途、字号提前确定
  background: null;
  shadow: 'none';
};
type CaptionCue = {
  id: string;
  startFrame: number;
  endFrame: number;
  text: string; // 对应原文切片按 caption-v1 规范化后的精确结果，禁止改写
  sourceTextRange: [number, number]; // 朗读正文 Unicode 码点半开区间
  measuredWidthPx: number;
  measuredHeightPx: number;
  purpose: string;
  x: number; // 含字形与描边的完整可见边界水平中心
  y: number; // 上述可见边界底边；正文字幕固定为 1420，不是文字基线
  fontSize: number;
  maxWidth: number;
  style: string; // 引用 textStyles 的键
};
type CaptionDocument = {
  captionSchemaVersion: 1;
  sourceTextFile: string;
  sourceSection: '朗读正文';
  sourceNormalization: 'caption-v1';
  protectedSourceRanges: Array<{id: string; sourceTextRange: [number, number]; text: string}>;
  textStyles: Record<string, TextStyle>;
  cues: CaptionCue[];
};
```

正文样式的 CSS/Remotion 实现必须把 `fill`、`strokeColor` 和 `strokeWidth` 从权威数据传入文字层，使用等义的 `paintOrder="stroke fill"`；不得把旧的米白填充、白色描边、阴影或发光作为隐藏默认值。`fontMetrics.strokeWidth` 必须与 `textStyles.body.strokeWidth` 一致，`measuredWidthPx` 和 `maxMeasuredWidthPx` 若包含描边，必须按完整可见边界重新计算。

**G4/G5 含字幕图片的描边等义规则：**最终 SVG `strokeWidth=4` 的笔画以字形轮廓为中心，`paintOrder="stroke fill"` 使内半圈被白色填充覆盖，外侧可见黑边约 2 px。Pillow 的 `ImageDraw.text(stroke_width=...)` 表示向字形外侧扩出的半径；用于同一预览时必须取 `stroke_width=2`，`ImageFont.getbbox(..., stroke_width=2)` 也用于生成和复核 `measuredWidthPx/measuredHeightPx`。`textStyles.body.strokeWidth` 和 G6 SVG 仍保留 4，不能因 Pillow 的参数改成 2。抗锯齿实现允许存在细小像素差异，外侧厚度、字形尺寸、中心 x 与可见底边 y=1420 必须一致。不得以 Pillow `stroke_width=4` 制作用户确认图或从该图反算字幕保护区。

G4 布局图和 G5 实际完成态统一调用[共用叠字脚本](../scripts/render_caption_overlay.py)，输入尚未叠字幕的 1080×1920 画布、`captions/语义字幕.json`、该页内容完成后仍实际显示的 cue ID；脚本使用上述换算，逐 cue 核对真实 Wawati SC 外缘与数据尺寸后才输出1080×1920高清叠字图，不生成手机缩略图；旧调用中的`--thumbnail`参数仅兼容接收，不输出文件。G6 继续由同一 `textStyles` 数据驱动 SVG 文字层；若字号、字形、描边或 cue 变化，先更新权威数据和受影响的高清完成态图片，再继续。

字幕渲染器按实际字形度量将上述边界坐标换算为文字基线，不能直接把 cue.y 当作文字元素的 y。复用不同数据包装时显式映射坐标与样式，读取代码须与当前故事的数据一致，不重写无关数据。

- `字词时间轴.json` 可以保留配音稿标点和原始字符以支持强制对齐；`语义字幕.json` 的全部 cue 必须依次无缺口覆盖朗读正文。`caption-v1` 只删除受保护范围之外的 Unicode 空白与字符集 `，。？！；：、…—“”‘’（）【】《》〈〉`，数字、单位、连字符、专业符号及保护范围内全部字符原样保留；每条及全部拼接结果都必须与原文规范化结果精确相等。

- 制作前用真实 Wawati SC 字库检查全部程序生成文字（正文、顶部标题、CTA、知识标注）的字形覆盖、字形度量和描边边界；渲染前完成实际字体加载并等待成功。例如本地 `FontFace` 可通过 `local("DFWaWaSC-W5")` 加载，工程内部别名不改变字体身份。禁止只声明名称后任由浏览器回退；缺字、加载失败或路径失效时停止，不自动下载或改用系统默认字体。
- 需要描边的正文字幕与CTA文字轮廓使用 `fill`、`stroke`、正值描边宽度、`paintOrder="stroke fill"` 和圆角连接实现；字号与描边按 G4 实现，不用偏移副本模拟轮廓，不用合成粗体。CSS 等义实现也须保持同样的字形和边界规则。
- 文字层不绘制底板，禁用 `text-shadow`、`drop-shadow`、阴影滤镜及文字发光；同时检查父容器是否把底板或阴影间接施加到文字。场景的正常背景和物体明暗不属于文字效果，不能混淆。
- 在渲染前计算 `text` 实际字形与描边的完整可见宽度；超出 `maxWidth` 时先在 G4 已确认的字号范围内调整；需要改变语义分句或已确认布局时回 G4，不自动换行或压缩字形。布局与动画范围要包含描边扩展；描边围绕字形轮廓展开，描边宽度不等于填充完成后可见外缘的厚度。
- 在进入 G5 前机械检查 schema 字段、保护范围、Unicode 码点分区、规范化精确相等、帧范围、`measuredWidthPx/measuredHeightPx` 与真实字体度量；G6 不得临时替换字幕文字。
- 颜色、字号、字距、描边粗细与布局通过源数据、真实字体度量和样式配置核对，实际观感由用户检查。

## 7. 全片帧驱动

在 Composition 顶层读取全片帧，显式传给页面、文字与音频组件。Sequence 内部的相对帧按起始帧换算；任意目标帧都能直接确定当前页面和字幕。同一页面跨字幕 cue 持续显示，直到已锁定的下一页开始帧。

## 8. 换页与片尾

完整页面按 `startFrame <= globalFrame < endFrame` 呈现，在下一页的 `startFrame` 直接 cut 到该页初始状态；draw-on 片段与笔尖轨迹按 `globalFrame-startFrame` 索引，理解窗口内可显示已设计指认；同一准备段的短间隔可显示绘制器给出的抬笔衔接，较长读图隐藏。页序与停留遵循主文件节奏规则及 G4 已确认设计，一页可以跨越多条字幕；不按固定秒数切图或预设页数。无旁白的固定 CTA 在实际旁白文件最后一个采样（含保留的尾部静音）之后进入，两行从首帧完整显示并保持到视频结束，至少保留 30 帧（1 秒）。最后一句的结束帧和最后一条字幕的结束帧用于确定淡出可用窗口，CTA 入场仍以完整旁白文件为准。

- **画面。** 在末句实际发声和末条字幕均结束后，利用 CTA 首帧前已有的留白，在 `assets/镜头图层清单.json` 顶层记录 `ctaLeadIn: {startFrame, endFrame, fill}`。以全片半开帧区间驱动，`endFrame` 等于 CTA 首帧，`fill` 取本期纸底色，与最后画板和 CTA 背景一致。覆层盖在最后画板、标题和已启用的底部品牌角色之上，不透明度单调从 0 增至 1，使用平滑缓动（可用 `t*t*(3-2*t)`，其中 `t` 按区间首帧到末帧归一化），在 CTA 前一帧完全覆成纸底。30 fps 下通常取约半秒，留白较短就缩短。可用窗口不足以形成渐变时，保持到既定切点，原有 BGM 仍按下述方式衔接。保留全部旁白、字幕和已确认时长，禁止为淡出挤占末句或另加静音。CTA 期间覆层退出。
- **声音。** 已采用的末段 BGM 使用同一 cue、同一音源和连续播放位置跨过 CTA 切点，延续至视频结束。沿用固定增益和旁白压低值，末句实际发声结束后平滑释放压低，避免音量突跳。尾奏平滑淡出，最后一帧的配乐增益包络到 0。末段配乐有合适尾段时，以约 1.7 秒为参考（含 CTA），按本期实际曲段、留白和 CTA 时长调整。使用 `audio/配乐音频映射.json` 的末段 cue 记录 `endFrame`、`fadeOutFrames`、`smoothFadeOut: true` 与 `outroDuckRelease: {startFrame, durationInFrames}`。取原配乐可用的连续尾段，避免切点静音、重启配乐或临时加转场音效。已经设计为安静且末段没有 BGM 的片尾沿用该声音设计。
- **校验。** G4 锁定末句、末条字幕、淡出起止、CTA 和配乐边界，G5 核对实际源文件覆盖，G6 按全片帧和源采样校验。核对纸底色一致、覆层区间不覆盖末句和字幕、不透明度单调及端点、CTA 开始时完整旁白已经结束、两行首帧即完整可见且时长足够。有末段 BGM 时，核对切点两侧为同一配乐 cue 的连续源采样，淡出包络在切点尚未归零且最终归零，并用切点两侧的短窗口确认最终混音未插入静音。画面与听感仍由用户在成片确认时判断。


## 9. 配音、配乐与场景音效轨道

```text
voice（配音/旁白音频）: 旁白-最终.wav
bgm（背景配乐音频）: G4 锁定的本地 BGM
sfx（场景音效音频）: G4 配乐音频映射中的环境声、动作声、转场声和现象/事件声
```

```ts
type SoundCue = {
  cueId: string;
  file: string;
  kind: 'bgm' | 'ambience' | 'action' | 'transition' | 'event';
  shotId: string;
  beatId?: string;
  event?: string; // 与画面同步的对象/动作；BGM 可省略
  startFrame: number;
  endFrame: number;
  gainDb: number;
  fadeInFrames: number;
  fadeOutFrames: number;
  narrationDuckingDb: number;
  smoothFadeOut?: boolean; // 末段 BGM 启用平滑淡出
  outroDuckRelease?: {startFrame: number; durationInFrames: number}; // 末句实际发声结束后
};
```

配音（旁白）音频、BGM 和场景音效分别设轨道。栏目候选固定值为旁白 `gainDb=0`、BGM `gainDb=-11/narrationDuckingDb=-3`、场景与动作音效 `gainDb=-6/narrationDuckingDb=-2`；用户人工确认听感后持续沿用，只有用户明确反馈音量问题时才统一调整。每个决定采用声音回应的画面事件使用对应 `SoundCue`，`beatId` 和 `event` 使制作映射能回到具体动作；无事件的持续循环声不能替代动作音效。没有采用音效时，在既有声音映射中保留明确的空列表/安静理由，不创建占位文件。最终混音统一采样率、声道和目标响度，程序只检查参数与削波风险，不代替用户试听。

## 10. 本地高清渲染入口

固定从 `$REMOTION_PROJECT` 运行，以环境附录中的 Node 执行本地 CLI，显式绑定已有浏览器。以下为命令形状，执行前替换当前故事入口、composition、输出与 public 目录，补上 G4 锁定且本地版本支持的编码/声音参数；不执行占位符：

```text
"$SKILL_NODE" \
  "$REMOTION_PROJECT/node_modules/@remotion/cli/remotion-cli.js" \
  render <当前入口> <composition-id> <高清输出.mp4> \
  --public-dir <当前故事绝对目录> \
  --browser-executable "$REMOTION_BROWSER" \
  --codec h264
```

用 Node API 时也显式传 `browserExecutable`，CLI 配置不能假定自动作用于 API。参数和调用方式以当前工程源码为准；G5 必须等待用户 `确认素材`，G6 只执行已确认设计与素材的实现、机械校验和高清渲染，并在交付后等待 `确认成片`。

## 11. 成片 metadata 净化

最终 MP4 在交付前必须经过一次 metadata 白名单复核。默认清除容器 `comment`。不得写入 Remotion、React、Three.js、Composition、项目名、文件路径、素材/镜头 ID、提示词、模型名、调试信息或其他制作说明。删除或中和 `title`、`author`、`description`、`software`、`encoder`、`creation_time`、XMP/EXIF、章节、附件和额外数据流等非播放必需信息；编码器自动写入的工具标识也必须在可行时清除或改为中性值。保留 H.264/AAC、分辨率、帧率、时长、采样率和声道等播放必需技术参数。

导出后用 `ffprobe` 检查 format/stream tags、programs、chapters、attachments 和 data streams，并检查文件可见字符串；只要出现 `Remotion` 或其他内部制作信息，不能交付。metadata 复核不等于视觉或听感验收。


## 12. 底部IP往返行走

### 用途、范围与固定参考

仅在用户明确选择且提供可用素材时启用；没有 `footerIp` 的故事继续原样，不自动补数据或迁移。此层在主讲解画板之外，用于趣味与头像辨识；不延伸画板、不改正文内容与字幕、不加落款或任何底部文案。固定手笔内已有字样不属于新增落款，不编辑它。

唯一参考为 `$FOOTER_IP_REFERENCE`，原文件只读保留。首次G5用该图作为图片编辑参考，已有全身时保留；确有缺失时才提取透明角色、补全拟人的下半身、两条短腿与脚；保留来源角色的明显识别特征。保留头像原有画风与质感，不套知识插画的线描前缀重画IP，也不把头像海边背景搬入成片。该例外仅作用于独立品牌IP，主画板按本期锁定的视觉档案绘制。

准备平静站立、向左行走、向右行走、停步、双向转身及下述v2公共动作；已启用v2时按公共动作库与故事回应编排。左右素材分别准备，带文字或非对称标记时保留正确方向，不能整体镜像代替另一方向。行走须有交替迈步、支撑和重心变化，步幅与世界坐标位移匹配；不能把静态头像左右平移冒充行走。转身、停步、表情与步态有连续接续的姿态。IP是原创品牌角色，其约定的拟人双足形态不作为真实动物解剖示范；肢体连接、支撑和接触仍须合理。

首个采用规则的故事在G5制作并随全部素材确认，之后将已确认的角色与动作保存在 `$FOOTER_IP_LIBRARY/` 供跨故事复用；首次生成、失败或未确认的版本只在本期素材中维护，不当作公共默认。不每期重新设计或重新生成已有动作。实际渲染所需资源复制到当前故事 `assets/footer-ip/`，G6只读取运行副本；原参考路径仅作来源说明。没有真实资产时保留G4的素材需求，到G5制作，不生成空目录、占位图或静态滑行回退。

### 坐标、行走与可见时间

以1080×1920、30fps为基准，其他宽度按比例换算坐标、尺寸与像素步速，时长保持秒数含义：

| 项目 | 默认与实现边界 |
| --- | --- |
| 尺度 | 以实际前景为准，统一等比显示高度约300px；所有动作的最大可见宽度不超过240px；坐姿自然变矮，腾空由动作轨迹表达。若300px高不能满足宽度约束，统一缩小整套动作，不单帧拉伸或忽大忽小。 |
| 脚底 | 支撑脚基准 `y=1850`，摆动腿及头部起伏由动作自身表达；所有状态均在字幕下方，不能进入真实字幕矩形外扩24px的保护区。 |
| 左右端点 | 按统一尺度下所有动作的前景alpha、各自脚底锚点及转身外展共同计算。若相对根锚点的最左偏移为 `minDx`、最右为 `maxDx`，根锚点区间为 `[80-minDx,1000-maxDx]`。每个中间帧的完整可见像素均位于x=80–1000，不只检查中心或站立框。 |
| 初始与往返 | 从画面中央朝右开始，根锚点默认速度45px/秒，至右端停步，再转身向左；左端同理循环。端点停留约1.2秒、自然转身约0.4秒；30fps分别为36帧和12帧。停步及转身保持根位置连续，不瞬移到另一端。 |
| 小反应 | 低频、轻微；点头或好奇侧头安排在停步时，不与迈步叠加夸张动作。严肃事实及案件争议段使用平静表情；其余段按下述语义和强度规则选择。IP反应不提前泄露答案或用表情代替事实判断。 |
| 入场 | 首个真实发声帧开始后约0.4秒淡入，30fps为12帧。之前主画板保持原有纯底要求、IP隐藏；已启用的顶部标题可独立显示。 |
| 连续性 | 使用全片时间，跨字幕与主画板cut不重置路线或从中央重新入场；普通换气不打断行走。明确无声转场时在当前位置保持静息，恢复后续走，不让暂停时间累计成跳步。 |
| 退出 | 末页随纸底覆盖淡出，固定CTA实际进入帧收起，CTA期间完全隐藏；不提前移动CTA或缩短旁白、尾部留白。 |
| 声音 | 始终无声、不对口型，不设角色配音、脚步声或装饰音效。在G4既有声音说明中注明“品牌辅助层保持无声以保留旁白焦点”，不建音效空轨。 |

字幕位置、保护区及主讲解画板的方法继续原样。若IP尺度或动作与保护区冲突，只调整该IP的统一尺度、动作外展或下方落位，不移动字幕、上方对象或手笔路径。观众可能在普通观看时看不到或只看到部分IP，不能把必需的身份、数字、结论或关系转移到下方。

### 独立配置与合成

仅在已启用故事的既有 `assets/镜头图层清单.json` 增加一个 `footerIp` 对象作为唯一配置，不另建运行状态或重复时间轴文件：

```ts
type FooterIpSpec = {
  version: 1;
  referenceFile: string; // 固定IP.png，仅来源说明；原图不直接参与渲染
  assetRoot: string; // 当前故事 assets/footer-ip/，非其他故事路径
  layout: {
    displayHeightPx: number; maxVisibleWidthPx: number; footY: number;
    safeX: [number, number]; // 缩放后的80–1000
  };
  movement: {
    startX: number; initialDirection: 'right'; speedPxPerSec: number;
    edgePauseFrames: number; turnFrames: number;
  };
  timing: {
    firstSpeechFrame: number; fadeInFrames: number; ctaStartFrame: number;
    silentTransitionRanges: Array<[number, number]>;
  };
  motions: Array<{
    id: string; kind: 'idle' | 'walk-left' | 'walk-right' | 'stop' | 'turn-left' | 'turn-right' | 'reaction';
    frames: Array<{file: string; durationFrames: number; footAnchorPx: [number, number]}>;
    cycleTravelPx?: number; // 行走循环在源坐标的位移，用统一尺度与步速匹配步频
  }>;
  reactions: Array<{startFrame: number; endFrame: number; motionId: string}>;
};
```

G4用已有最终旁白对齐结果填写可见起点、CTA边界、明确无声转场及本期动作需求；G5回填实际动作帧、持续时间、脚底锚点与循环位移。帧文件可由符合原有1/3/6/9格基线的素材板裁出，不能把素材板直接当成角色动画。任意全片帧应由同一配置确定IP位置、动作相位和透明度；渲染时不重抽随机动作。角色行走位移和步态相位用同一有效行走时间推进，端点停留、转身及无声转场不消耗行走位移。

`FooterIpLayer`独立于 `comicPanels`、`drawPlan.regions/annotations`、手笔轨迹和字幕。底部IP叠在原有画板输出之上、正文字幕之下，不能放到不透明的整幅画板视频后面而被纸底盖住；其像素严格限制在下方，不覆盖主讲解内容。手笔如已烘焙在画板视频内，用同源手笔alpha在IP叠加时保留原有手笔前景，不改变手笔图像、尺寸或轨迹。不为IP建立覆盖主讲解内容的新底板。IP不是知识draw-on对象，不需逐笔显露；其淡入和自然步态不受知识标注书写规则约束。主画布cut后的纯底指主画布的初始内容，持续IP独立保留。IP运动不得计作正文cue活动覆盖，也不计入知识总图的主体最小尺寸、内容包络、信息密度或下部使用率，不能用IP掩盖正文空档或推动画板。

### 制作核对、机械检查与人工确认

G5核对原参考、实际生成输入与所用IP的对应，指出偏差及不确定项；身份辨识与动作观感仍由用户确认。实际IP图像/动作与其他素材一起交付，本期既有高清完成态叠加同一真实帧的IP状态，不能将后来的IP姿态贴回先前画布冒充实际画面。按普通界面可能遮挡、清屏完整可见两种状态分配注意力，使用既有G4/G5/G6确认，不新建手机缩略图、独立预览或确认关卡。

程序检查真实RGBA透明背景、全部资源可读、帧尺寸及脚底锚点合法、durationFrames为正整数、行走循环位移可用、reaction引用及半开区间合法；计算所有动作及中间位移的真实alpha边界、左右端点和字幕保护区避让；核对全片时间连续、端点停步/转身、换气及换板不重置、无声转场保持、入场12帧与CTA退出时点。时间/像素检查不能证明没有滑步、造型一致或不分散注意力；这些由用户在素材和成片确认中判断。缺少必需动作或G6尚未接入实际检查/合成时明确报告缺项，不能以已有draw-on检查通过宣称底部IP已经完成。


### 公共动作库与故事回应（v2）

从用户明确启用的本期开始，底部IP采用行走、站着听、坐着听交替，并按故事语义回应。旧故事没有v2配置时沿用原行为，不自动修改。既有已确认49帧素材继续复用；公共库缺少当期确需动作才制作新动作，不每期用图片模型重画角色。

首批动作按语义类型维护，不把左右、站坐版本重复计数：

| 类别 | 动作 |
| --- | --- |
| 听讲思考 | 点头、摇头、好奇侧头、侧耳听、抬头看画板、托腮思考、挠头、摊手疑惑 |
| 情绪回应 | 轻微惊讶、恍然大悟、轻轻鼓掌、害羞 |
| 身体互动 | 小跳、坐下与起身（含坐着听）、坐着打滚、团身前滚翻、伸懒腰、打哈欠 |
| 招呼收尾 | 挥手、轻鞠躬 |

另备8组14种情绪版本：生气组含轻微不满、生气、气愤；难过组含轻微低落、难过；委屈失落组含委屈、失望；担忧紧张组含担忧、紧张；害怕组含轻微害怕、受惊；另有无奈、松一口气、坚定。通过表情、肩身和手势区分强度，不增加文字、灯泡、感叹号或装饰粒子，不攻击、摔物或夸张变形。适合坐姿的听讲动作和轻情绪准备对应版本；强情绪和大动作不为凑库强制复制坐姿。

站姿与坐姿保持统一身体尺度，坐下后自然变矮；禁止逐帧撑满框而忽大忽小。坐姿包含坐下、坐着听、起身的连续段。坐着打滚为坐姿→侧倒→滚动→坐回；前滚翻为手撑地→团身前滚→站稳，不把单张角色整体旋转冒充肢体动作。跳跃含屈膝、蹬地、腾空、落地、恢复，默认主体42帧、最高离地约60px。脚底基准仅约束接地状态；跳跃、翻滚使用各自真实轨迹。眨眼、点头等常用动作约1.6～2.6秒。统一正面偏侧基准姿态，并制作左右停步与基准姿态之间的进入、退出过渡。徽章随身体转动，禁止镜像成反向“7”。哈欠可自然张嘴，仍始终无声、不随旁白对口型。

约4分钟故事默认10～14次互动，至少5种不同语义动作；行走、普通眨眼、站坐状态切换不计入数量。先匹配旁白语义，再从适配动作中随机补充；随机只在G4执行一次，将种子和选定结果写入本期配置，渲染不重抽。相同动作不连续出现，通常不超过2次；强情绪与身体大动作合计每4分钟最多2次，避开关键文字书写、答案揭示及严肃事实段。短视频按时长减少次数，不为凑数密集表演。哈欠只用于疲倦、夜晚或休息语境；鼓掌、小跳只用于明确积极语境。怒气、疑惑或摇头不能暗示争议人物有罪，也不能替代对史料的事实判断；处死、灾难及案件争议段优先平静听讲。互动前自然停步或起身，结束接回兼容状态。

公共目录唯一动作清单为 `library.json`：保存库版本、固定身份与身体参考、实际帧文件、整数帧时长、语义标签、强度、适用姿态、进入/退出姿态、脚底锚点、动作自身位移轨迹、全程alpha边界及原始素材板裁切来源。不得写入某一期旁白锚点、CTA时点、反应时间或随机结果。旧 `footer-ip.json` 中的故事时序不继续作为公共默认；迁移仅提取真实可复用资产，不改旧故事运行副本。

v2继续以镜头图层清单 `footerIp` 为本期唯一生产配置，保存 `version:2`、库标识/版本、本期所用动作及实际帧副本、已有layout/movement/timing/assetGeometry、`interactions`（id、motionId、原文半开区间sourceTextRange、原文锚点、触发帧、主体时长及进入/退出规则）、`restBlocks`（平静站/坐区间）、固定随机种子及已选结果。原文锚点以最终字词时间轴定位，不能用去标点的字幕文本替换原稿坐标。公共库后续新增动作不改变旧故事；G6只读本期运行副本。第4版动作库的停步素材还包含按最后一步相位选择的 `phaseLandings`。将公共素材复制到本期、计算全部素材边界或将本期 PNG 放入动画工程时，按本期选定的动作调用 `footer_ip_v2.iter_sprites(motion)` 取得完整文件清单。动作时长仍取主序列 `motion["frames"]` 的时长之和。Python状态计算与Remotion独立IP层消费同源配置；`footer-ip-frames.json`只能由配置编译生成，不能独立修改成第二份时序。v1接口仍供已存在故事使用。

新增资产先留在本期 `assets/footer-ip/`，随更新的全部G5素材一次交付。附属素材内提供直接播放真实PNG帧序列的动作目录页，可循环切换动作与姿态，不另设预览视频或确认关卡。两张既有完成态仍显示各自真实全片帧的IP状态。用户确认新增素材后才把完整已确认动作库归入公共目录；当前故事只复制所需动作作运行副本。已有正文中间片可复用，仅重新最终合成，不重做未受影响旁白、字幕、标题和画板。

制作时复用 `scripts/normalize_footer_library.py --story <绝对故事目录> [动作ID…]` 归一化真实透明素材板，`scripts/check_footer_library.py --story <目录>` 检查完整动作库，`scripts/build_footer_catalog.py --story <目录>` 生成G5实际帧目录。固定使用已有SKILL_PYTHON，不隐式安装依赖。两模块 `scripts/footer_ip_motion.py` 与 `scripts/footer_ip_v2.py` 提供兼容v1/v2的确定性状态计算；复制到本期工程时保持同源，编译帧序列供Remotion消费。生成板若有实底或角色裁断，应交图片模型修正，不能程序删除相近颜色伤及毛发；归一化仅保留真实前景、统一尺度和注册锚点，不创造缺失姿态。

机械检查覆盖库内全部动作（含本期未选用的情绪、翻滚、哈欠）、每帧alpha实际边界、统一尺度、姿态接口、接地/腾空轨迹、全片事件不重叠、根坐标连续、左右端点、字幕保护、固定选择结果、首声淡入和CTA首帧隐藏。无声转场静息，普通换气与换板不重置。检查不能证明动作自然或形象一致；造型、表情、连续性观感与注意力仍由用户在原G5/G6确认中判断。


## 13. 统一标题与顶部标题层

### 唯一标题与独立合成

标题候选、用户确认、晚期启用及发布素材的流程只维护于[主文件](../SKILL.md#统一标题与顶部辅助标题)及[G6发布素材](../steps/G6.md#7-成片确认后的发布素材)。本节只定义生产数据和合成；不会把技术校验当作用户确认。

G4清单尚未建立时，用户已确认的选择先保存于现有 `story/故事设计.md`，G4构建时写入唯一生产清单。在 `assets/镜头图层清单.json` 顶层保存 `confirmedTitle={text: 用户已确认的完整标题}`；不创建 `coverTitle`、`publishTitle` 或每张画板独立文案副本。视频顶部、封面提示词与发布文案读取同一值。视频顶部固定单行。封面可按画幅或用户要求排版，发布标题沿用确认原文。新启动及明确启用本规则的故事在标题未确认前停在标题候选环节；缺少标题配置的既有故事沿用原行为，不自动生成标题。

`headerTitle` 独立于 `comicPanels`、`drawPlan`、底板、原画、知识mask、笔尖轨迹和字幕数据。它保存从唯一标题计算出的排版、真实字形度量、全局显示时段及独立RGBA文字运行层引用；不计入知识总图的主体尺寸、包络、信息密度或空间利用。视频标题使用真实字体确定性绘制；封面则按用户要求由图片模型将同一标题与画面一次完整生成，不能混用两种制作方式。

### 固定版式与时段

以1080×1920为基准：

|项|规则|
|---|---|
|用途|新排版的正文避让区为 y=0–196。图解、标注和真实笔尖从 y=196 起排。|
|安全区|实际字形位于 `x=80–1000、y=32–176`，`safeRect=[80,32,920,144]`。|
|对齐|以实际非零 alpha 字形为准，水平中心 x=540（像素取整允许 0.5 px 差），可见底边距安全区下沿 4 px，即 y=172。|
|字号与行数|固定单行。以真实 Wawati SC 从 72 px 起按整像素递减，选能满足安全区的最大字号，最小 44 px。44 px 仍放不下时缩短候选，已确认文字如需变更须由用户重新确认。|
|样式|朱砂红 `#B34A42`，无描边、底板、阴影及拉伸。|
|显示|`startFrame=0`，首帧直接显示，无淡入、无逐笔；跨画板和正文无声区间保持，不随cue或页面重置。|
|退出|`endFrame`等于固定CTA的`startFrame`，按半开区间显示，末页随纸底覆盖淡出，CTA首帧隐藏。|

首个实际发声前，主画板保持统一纯底且手笔隐藏；顶部辅助标题可从第0帧独立显示。标题从未写入主画板底板或知识原画，不取消纯底及后续逐笔知识要求，也不提前呈现故事答案。

### 生产接口与共用入口

`confirmedTitle.text`是唯一确认文字，`headerTitle.lines`只是派生排版。`headerTitle`使用以下字段；`lineLayouts`与`visibleRect`均为实际非零alpha包络，不能用预留文本框代替：

```ts
type HeaderTitle = {
  layerFile: string; // 默认 assets/title/header.png，1080×1920透明RGBA运行层
  layoutVersion: 2;
  lines: [string]; // 单行等于 confirmedTitle.text
  lineLayouts: Array<{visibleRect: [number, number, number, number]}>; // x,y,w,h
  visibleRect: [number, number, number, number]; // 全部字形整体包络
  fontFile: string; // 已核对身份的真实Wawati SC本地字体
  fontFamily: 'Wawati SC';
  fontSize: number; // 44–72 的整数
  fill: '#B34A42';
  strokeWidth: 0;
  background: null;
  shadow: 'none';
  center: [540, number]; // y 由实际字形底对齐后推导
  safeRect: [80, 32, 920, 144];
  bottomInsetPx: 4;
  contentTopBoundary: 196;
  startFrame: 0;
  endFrame: number; // 本期固定CTA开始帧
};
```

[`story_title.py`](../scripts/story_title.py)提供共用入口：

- `confirmed_title(manifest)`：读取并核对用户已确认的唯一标题。
- `prepare_header_title(manifest, root, lines=None, layer_file='assets/title/header.png')`：按真实字体准备排版，返回`(header, RGBA)`。只在用户确认后保存返回的文字层与配置。用 `fit_single_line_title(text, font_file)` 预检候选的真实单行字号。
- `validate_header_title(...)`：核对配置、字形像素、字体来源、排版与显示时段。
- `overlay_header(image, manifest, root, globalFrame)`：按指定全局帧合成同一运行层。
- `title_visible_at(header, frame)`：按`startFrame <= frame < endFrame`判断显隐。

命令入口为 `python scripts/story_title.py <manifest> --root <story>`；只做检查时用 `--check`。已完成的旧版配置无 `layoutVersion`，仍按原字形与 252 px 边界验证，明确更新时才重新排版。此命令只落实已确认标题，不生成候选、不创建封面或发布文案，也不改知识原画。用本机已有环境运行，不为标题工具安装或下载依赖。

G4/G5共用叠字命令仍为 `render_caption_overlay.py <captions> <base> <cue_id> <output>`，已启用标题时须成对追加 `--manifest <assets清单> --frame <completionGlobalFrame>`。底图不得已含标题，避免叠加两次；按该真实帧一次叠加标题与字幕。未传参数的既有故事保持原有字幕行为。

### G4–G6共用与机械边界

G4按已确认文字和真实字体确定单行字号、水平中心与实际底边，生成一次独立透明RGBA文字运行层；G4/G5含字幕完成态均在本页真实全局帧合成同一层，G6由全局 `HeaderTitleLayer` 读取同一层及其start/end，不在Remotion重新排字或栅格化字体，以避免确认图与成片字形偏差。任何标题或排版修改同步刷新受影响的G4布局图、G5完成态及渲染输入。

程序只检查：确认标题一致性、字体覆盖、真实字形包络、单行、字号、水平居中、底边内缩、正文和笔尖避让、第0帧显示、跨画板/无声保持和CTA首帧退出。缺字、加载失败或越界直接指出实际缺项，不能自动换字体、压缩字形或改标题。用户仍负责标题吸引力、布局与观看效果确认；不增加标题预览图、独立检查报告或新素材确认关卡。
