---
name: cosyvoice3-emotion-tags
description: "CosyVoice3 emotion/speed/style control tags for TTS. Use when generating text for CosyVoice3 or needing emotion control in TTS."
triggers:
  - "cosyvoice3情感"
  - "CosyVoice3标签"
  - "语音情感控制"
---

# CosyVoice3 Emotion Control Tags

## Emotion Tags

| Tag | English | Chinese | Example |
|-----|---------|---------|---------|
| `<sad>` | sad | 悲伤 | `<sad>这真是令人痛心的消息</sad>` |
| `<surprised>` | surprised | 惊讶 | `<surprised>天啊，这里居然什么都没有！</surprised>` |
| `<angry>` | angry | 愤怒 | `<angry>不要试图破坏它！</angry>` |
| `<fearful>` | fearful | 恐惧 | `<fearful>我真的有点难理解...</fearful>` |
| `<happy>` | happy | 开心 | `<happy>太好了！我们终于成功了！</happy>` |
| `<disgusted>` | disgusted | 厌恶 | `<disgusted>这种行为真是令人作呕。</disgusted>` |
| `<neutral>` | neutral | 中性 | `<neutral>今天天气不错</neutral>` |

## Speed Tags

| Tag | English | Example |
|-----|---------|---------|
| `<fast>` | fast | `<fast>快！时间不多了！</fast>` |
| `<slow>` | slow | `<slow>但并不是每一位写手都可以与网站签约。</slow>` |

## Style Tags

| Tag | English | Example |
|-----|---------|---------|
| `<peppa>` | 小猪佩奇 | `<peppa>你好，我是佩奇。</peppa>` |
| `<robot>` | 机器人 | `<robot>您输入的手机号码未绑定宽带。</robot>` |

## Important Limitations

- **Max characters per input: 200**
- Long text must be split into segments
- Recommended: 180 chars per segment (leave margin)

## Example: History/Strategy Video

```
第一段：<angry>你以为我不知道你的计划吗？你以为我这些年在朝中是白混的？</angry>
第二段：<sad>但是，我不能眼睁睁看着这一切毁于一旦。我必须做出选择。</sad>
第三段：<fast>就在这千钧一发之际，宰相突然下令：全军出击！</fast>
第四段：<happy>太好了！我们终于成功了！</happy>
第五段：<neutral>权力的游戏，从来都不是一朝一夕的事情。</neutral>
```

## Plugin Notes

- **comfyui_fl-cosyvoice3**: Directly reads emotion tags, easier to use
- **ComfyUI-Fun-CosyVoice3**: Ali official, needs model at `/path/to/ComfyUI/models/TTS/Fun-CosyVoice3-0.5B-2512`
- Both plugins require reference audio for voice cloning (no built-in presets)
- Full emotion docs: `/data/cosyvoice3_emotions.md`