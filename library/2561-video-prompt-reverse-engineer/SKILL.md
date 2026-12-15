---
name: video-prompt-reverse-engineer
description: 将上传或给定的参考视频逆向拆解为具体、可执行的 AI 视频生成提示词，支持 Sora、Kling/可灵、Runway、Vidu、Pika 及 Seedance 2.0/2.5（即梦）原生格式（@多模态引用、分时段描述、音频括号语法）；适用于短视频、广告、Vlog、MV、产品展示和多镜头复刻分析；不用于直接提交生成任务。
---

# Video Prompt Reverse Engineer

Use this skill when the user wants to analyze a reference video and produce prompts for Sora, Kling/可灵, Runway, Vidu, Pika, Seedance/即梦, or another AI video model. The goal is to extract reusable visual grammar and production instructions, not to copy the original video's identity, brand, dialogue, or story.

## Operating Principles

- Base the analysis on observable visual/audio evidence. When a detail is inferred, mark it as inferred rather than claiming it is visible.
- Convert every important observation into concrete visual language: subject, action, scene, lighting, camera movement, style, and quality constraints.
- Avoid vague abstractions such as "高级感", "氛围很好", or "电影质感" unless they are followed by visible, controllable details.
- Keep prompts generation-ready: specify first frame, motion process, camera motion, final frame, and continuity between shots when the user needs a multi-shot result.
- Add negative prompts that prevent identity drift, anatomy errors, scene flicker, physical inconsistency, watermarks, text artifacts, and camera/time discontinuity.
- State the boundary clearly: learn shot logic and visual methods only; do not reproduce real people, private identities, exact brands, exact dialogue, or proprietary story beats.

## Choose A Mode

- Use **快速通用版** when the user wants a fast result for a short clip, product demo, Vlog moment, single-scene video, or platform-neutral prompt. Cover the seven core elements and produce one clean final prompt.
- Use **完整专业版** when the user asks for professional reverse engineering, shot-by-shot replication of lens language, multi-shot videos, ads, short dramas, MV-style editing, or precise continuity. Read [references/video-reverse-prompt-template.md](references/video-reverse-prompt-template.md) and follow the full timeline, finished prompt, negative prompt, and global style format.
- **Seedance 2.0 / 2.5 目标格式**：when the target model is Seedance 2.0 or 2.5 (即梦/Doubao/Volcano Engine), after the standard analysis also read [references/seedance-prompt-guide.md](references/seedance-prompt-guide.md) and rewrite the finished prompts into Seedance-native form: @多模态引用（每个参考标注用途与排除项）、分时段描述（每段含结束状态）、音频括号语法（音乐 `( )`、音效 `< >`、对白 `{ }`、字幕 `【 】`）、以及“保持一致性”约束块。2.0 按 4–15 秒复杂度输出；2.5 支持最长 30 秒一镜到底与最多 50 个参考素材。
- When the video type is clear, apply the matching supplement from the reference: 人物/剧情, 产品/商业广告, 风景/旅行, 音乐/MV, or 美食/手工/教程.

## Inputs To Confirm Or Infer

Proceed with reasonable defaults when possible. Ask only if a missing input would materially change the output.

- Reference source: uploaded video, video URL, screenshots, or a written description.
- Target video model: if unspecified, write a platform-neutral version and note where model-specific tuning may be needed.
- Desired mode: if unspecified, use quick mode for simple clips and professional mode for multi-shot or commercial-style requests.
- Output language: default to Chinese unless the user asks otherwise.
- Aspect ratio and duration: infer from the source when visible; otherwise include configurable placeholders.

## Output Shape

For quick mode, provide:

1. 视频概览
2. 七要素拆解
3. 可直接使用的成品提示词
4. 负面提示词
5. 原创化边界声明

For professional mode, provide:

1. 视频概览
2. 镜头时间轴
3. 分镜成品生成提示词
4. 负面提示词
5. 全局风格锚定
6. 原创化边界声明

When the target is Seedance 2.0/2.5, additionally provide: 参考素材清单（@引用+用途+排除项）、生成设置（模式/时长/比例，不写进提示词正文）、Seedance 原生提示词正文（分时段+音频括号+一致性约束），并将真实人物/品牌/音乐替换为占位参考。

## Manju Boundary

This skill only creates analysis and prompt text. If the next step is formal Manju image/video generation, return to the Manju production route and its generation gates before submitting anything. For Manju short-drama work, generated footage should normally avoid baked-in subtitles, watermarks, logos, or UI text; route text to post-production overlays unless the user explicitly requests a non-Manju prompt study.
