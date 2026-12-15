# 02 文案、分镜与 Beat

## 三层拆分

- Chapter：一个完整观点，例如“HyperFrames 适合文字转视频”。
- Stage：画面中新增加的一层，例如先画文本纸张，再画 HTML 页面，再画视频输出。
- Beat：一句短旁白和一个底部字幕。每个 beat 应该有明确的进入、停留和离场时间。

## 画面提示词模板

```text
[章节目的]
画布：暖白纸张、黑色手绘线、橙/蓝/红批注。
主体：小C在[左/右]侧做[动作]，指向[准确目标]。
第一层：[元素]从无到有，使用路径绘制。
第二层：[元素]从[方向]弹入，保留第一层。
第三层：[箭头/圈选/下划线]准确贴合[目标框]。
字幕：[短句]，底部大字号描边，不能包含制作提示。
避让：[角色、箭头、字幕和主要文字之间的安全间距]。
```

## 字幕原则

旁白可以完整，字幕只保留一个可快速读懂的结论。不要把“画面提示词”“生成一张图”“此处加箭头”等制作说明放进字幕。英文工具名保持正确大小写，中文和英文之间留自然间距。

## 时长原则

语音先生成再定时。不要手工猜每句话 3 秒。脚本用 `ffprobe` 探测 MP3 时长，统一加 0.2-0.3 秒尾部，再按一个速度倍率计算 Remotion scene duration。

## 复用 CodexNovel 原子做第二条作品

模板已经把 CodexNovel.tsx 中的 Reveal / SketchBox / HandArrow / Underline / ChapterTitle / CaptionBar / INK / ORANGE / RED / BLUE / YELLOW / GREEN / PAPER / FONT / clamp / revealValue 全部 export。新写 SkillGuide.tsx 时：

1. import { ... } from \"./CodexNovel\";
2. 每个章节写一个独立函数（例如 GuideIntro / GuideChapter / GuideSummary），返回 <AbsoluteFill>。
3. Visual 组件按 eat.chapter 派发到对应章节函数。
4. BeatScene 包一层 Reveal 进场动画 + CaptionBar 字幕。
5. Root.tsx 同时挂载 CodexNovelHorizontal 和 CodexSkillGuideHorizontal 两个 Composition。

骨架参考 project-template/src/compositions/SkillGuide.tsx（约 130 行）。