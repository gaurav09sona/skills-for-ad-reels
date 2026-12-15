# paper-video

把一个观点、主题、情绪故事或动画描述，整理成可直接制作的成年治愈纸雕动画方案。

默认输出完整中文 Markdown 制作包，包括连续故事、配音稿、分镜、背景板与纯绿底元素提示词、H3 Ref2VA 六字段提示词、声音设计和素材覆盖核验；默认不直接生成图片、视频或音频。故事依靠因果、目标、情绪或主题推进保持连贯，不要求设置从第一幕贯穿到最后一幕的人物、物件或视觉符号。

## 安装

```bash
git clone https://github.com/medaljz/paper-video.git ~/.codex/skills/paper-video
```

## 使用

在 Codex 中直接描述主题，或显式调用：

```text
$paper-video 把“成年人不是突然崩溃的，而是一点点耗尽的”做成一条纸雕故事动画。
```

详细工作流与规则见 [SKILL.md](SKILL.md)。
