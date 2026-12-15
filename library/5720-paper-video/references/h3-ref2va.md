# H3 Ref2VA 提示词规范

每幕使用一张背景参考图和该幕所需的独立元素图。提示词正文使用中文，并严格保留以下六个字段和顺序：

```text
subject_definitions:
summary:
retention_analysis:
detailed_description:
overall_soundscape:
non_diegetic_music:
```

## 字段要求

- `subject_definitions`：逐一绑定上传参考图，说明背景、角色和物件；重复素材写明复用来源。
- `summary`：一句话说明本幕完整动作和结果。
- `retention_analysis`：明确保持的材质、造型、文字、颜色、位置关系，以及允许运动或变化的部分。
- `detailed_description`：按相对时间或动作阶段描述构图、入场、物理特效、互动、镜头、收束。每幕从只有背景开始。
- `overall_soundscape`：场景内声音，如撕纸、摩擦、机关、环境声；不得写旁白内容。
- `non_diegetic_music`：非画内音乐的情绪、节奏和变化。

## 禁止事项

- 不写“对应配音”“旁白讲到”“旁白说到”等制作备注。
- 不让模型改写、翻译或新增元素图中的文字。
- 不用简单的逐个淡入、弹出替代叙事动作。
- 不让镜头猛烈晃动，不改变角色身份或纸雕风格。
- 不依赖上一幕尾帧，除非用户明确指定。

动作描述应包含起点、路径、作用对象、物理反馈和结束状态。
