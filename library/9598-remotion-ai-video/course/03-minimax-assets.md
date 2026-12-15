# 03 Minimax 角色与道具

## 什么时候生图

人物需要明显动作、道具或比 SVG 更细腻的表情时使用 Minimax `image-01`。密集中文图表不要交给模型画，中文文字和箭头必须由 Remotion/HTML/SVG 绘制，保证清晰和准确。

## 角色提示词

```text
Full body hand-drawn editorial illustration of the same cute young presenter,
black bob haircut, orange vest, white shirt, loose white trousers, white sneakers,
thin imperfect black ink outlines, warm paper explainer style, pure white background,
no text, no watermark, no signature, isolated single character.
Pose: [pointing / holding a book / thinking / pushing manuscript / writing].
```

每个动作单独生成，文件名使用 `pose-book`, `pose-think`, `pose-write`, `pose-push`。将同一套身份描述复制到每次请求中，避免角色服装和发型漂移。

## 处理白底

1. 生成原图后先保留 JPG 作为回退。
2. 使用 `remove_chroma_key.py --auto-key border --soft-matte` 得到 PNG。
3. 在白纸背景上查看 alpha，发现线稿发灰时再提升对比度和 alpha；不要直接把白色衣服填黑。
4. 检查模型是否生成签名、水印或多余文字，发现就重新生成或局部遮除。
5. 在 Remotion 里使用 `objectFit: contain` 和固定盒子尺寸，防止动作改变布局尺寸。

## 失败回退

API 余额、网络或模型不可用时，使用项目内的 SVG 小C。画面仍然必须有动作：位置移动、手臂指向、道具变化、表情变化和路径标记都不能省略。
## 角色资源：固定不变

`presenter-minimax/pose-*-strong2.png` 是这门课的**主角**。一旦确定，所有后续作品都必须用同一组：

```
pose-book-strong2.png       — 拿书/读稿
pose-think-strong2.png      — 思考/小结
pose-write-strong2.png      — 写/做笔记
pose-push-strong2.png       — 推/批量处理
pose-magnifier-strong2.png  — 检查/审视
pose-point-strong2.png      — 指向/强调
```

学员换作品主题时，**只改 `src/compositions/SkillGuide.tsx` 里的 `PRESENTER_BY_CHAPTER` 映射表**（哪个 chapter 用哪个姿态），姿态图本身永远不动。`CodexNovel.tsx` 的 `Presenter` 组件就是这套用法的样板。

要新增姿态，先用 03 节开头的那段 prompt 在 Minimax 里生成新图，保存为 `pose-{name}-strong2.png`，再回 `PRESENTER_BY_CHAPTER` 登记；不要去改 `Pose` 改语言描述。

