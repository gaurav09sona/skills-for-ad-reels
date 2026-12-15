# Storyboard schema

Create new V2 storyboards with this JSON shape. The validator continues to accept V1 storyboards for archived projects.

```json
{
  "schemaVersion": 2,
  "project": {
    "title": "项目标题",
    "sourceType": "srt",
    "durationMs": 53266
  },
  "output": {
    "width": 2048,
    "height": 1536,
    "fps": 30,
    "aspectRatio": "4:3",
    "audio": false,
    "captions": false,
    "visualSystem": "nik-auto-animation-v2",
    "theme": "light"
  },
  "continuity": {
    "coreMessage": "整条文稿最核心的观点",
    "visualThread": "贯穿全片的视觉线索",
    "palette": ["#F8F7F2", "#168AAD", "#D97706", "#15803D"],
    "recurringObjects": ["主域名容器"]
  },
  "scenes": [
    {
      "id": "scene-01",
      "order": 1,
      "startMs": 0,
      "endMs": 4100,
      "sourceCueIds": [1, 2, 3],
      "meaning": "第一次购买域名时应围绕个人，而不是单一项目",
      "visualMetaphor": "一个稳定的个人中心，与一个容易消失的临时项目进行对比",
      "visualCategory": "data-viz",
      "templateRef": "lieflat:F2",
      "pattern": "comparison",
      "keywords": ["个人", "长期资产"],
      "objects": ["人物节点", "个人域名", "项目卡片"],
      "beats": [
        {"atMs": 0, "action": "人物节点出现"},
        {"atMs": 800, "action": "个人域名环展开"},
        {"atMs": 2200, "action": "项目卡片弱化"}
      ],
      "transitionOut": "中心节点扩展为下一幕容器"
    }
  ]
}
```

## Required rules

- Use `schemaVersion: 2` for new projects.
- Set `visualSystem` to `nik-auto-animation-v2`.
- Set `theme` to `dark` or `light`; follow `themes.md`.
- Fix output at 2048 × 1536, 30 fps, 4:3, no audio, and no captions.
- Make `project.durationMs` equal the final cue end time.
- Arrange scenes in ascending order without gaps or overlaps.
- Start the first scene at the first cue and end the final scene at the final cue.
- Map every cue ID exactly once; each scene uses a consecutive cue range.
- Match each scene's boundaries to its first and final referenced cue.
- Preserve the source claim, causal direction, names, numbers, and ordering.
- Choose `visualCategory` from `animation-categories.md`.
- When using Lieflat Charts, set `templateRef` to an installed code such as `lieflat:F2`; otherwise omit it.
- Choose `pattern` from `visual-language.md`.
- Use 0–4 keywords as labels. Limit Chinese labels to 10 characters and required names, domains, or paths to 20 total characters.
- Keep beats relative to scene start and inside scene duration.
- Introduce each name, result, comparison, and conclusion only after its source cue begins.
