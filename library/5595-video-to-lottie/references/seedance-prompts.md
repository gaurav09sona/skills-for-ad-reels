# Seedance 生成提示词参考

目标是让 Seedance 输出“好抠像”的动作视频，而不是最终透明资产。尽量生成纯绿幕或纯蓝幕背景，后续脚本负责抠像、压缩和封装。

## 绿幕通用提示词

```text
A cute pet character, full body, centered, performing [action].
Solid chroma green background, evenly lit, no shadows on background, no floor texture, no objects, no camera movement, no motion blur.
The pet must not contain green color. Clean silhouette, stable pose, game asset style.
Loopable animation, fixed camera, square composition.
```

## 蓝幕替代提示词

如果宠物身上有绿色或绿幕反光明显，把背景改成蓝幕：

```text
Solid chroma blue background, evenly lit, no shadows on background, no floor texture, no objects, no camera movement, no motion blur.
```

## 动作时长建议

```text
default / idle：约 2 秒，循环
hungry / sad：约 2 秒，循环或短循环
eating：约 3 秒，一次性播放
```

## 避免项

- 不要复杂真实背景。
- 不要地面纹理、投影和道具。
- 不要文字、水印、边框。
- 不要明显运动模糊。
- 不要让角色贴死画面边缘；建议留 8-16px 安全边距。
