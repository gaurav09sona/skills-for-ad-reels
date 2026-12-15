# Image to SVG

一个用于将参考图片转换为干净、独立 SVG 文件的 Codex Skill。

它支持两类转换方式：

- 对图标、图表、草图、UI 截图和简单插画，使用语义化的手工 SVG 重建。
- 对照片、人像、产品、场景等真实摄影图像，使用基于源图的海报化向量化流程。

这个 Skill 最重要的改进是：处理照片时先保住原图构图、主体位置和主要轮廓，再做风格化简化，避免把真实人像错误地重画成完全不同的卡通插画。

## 安装

将这个仓库克隆到 Codex 的 skills 目录：

```powershell
git clone https://github.com/DoYitNow/image-to-svg.git "$env:USERPROFILE\.codex\skills\image-to-svg"
```

安装后重启 Codex，或重新加载 skills。

## 目录结构

```text
SKILL.md
agents/openai.yaml
scripts/posterize_photo_svg.py
docs/image-to-svg-skill.md
```

## 照片转换脚本

如果你想把照片转换成尽量贴近源图构图的 SVG，可以直接使用内置脚本：

```powershell
python .\scripts\posterize_photo_svg.py `
  "D:\path\to\source.png" `
  "D:\path\to\output.svg" `
  --long-side 1200 `
  --clusters 34 `
  --min-area 26
```

如果图片里有人脸、产品标签或其他重要细节区域，可以添加局部细节增强：

```powershell
python .\scripts\posterize_photo_svg.py `
  "D:\path\to\portrait.png" `
  "D:\path\to\portrait.svg" `
  --long-side 1200 `
  --clusters 36 `
  --detail-roi 205,635,250,410
```

`--detail-roi` 的格式是 `x,y,w,h`，坐标基于缩放后的输出画布。

## 验证

使用生成的 SVG 前，建议先确认它可以被正常解析：

```powershell
$xml = New-Object System.Xml.XmlDocument
$xml.Load((Resolve-Path .\output.svg))
```

对于照片类输入，还需要把渲染预览和源图放在一起检查。首要标准不是“线条是否漂亮”，而是构图、比例、主体位置和主要色块是否仍然像原图。

## 适用场景

- 将照片转换为可编辑的 SVG 海报化图像。
- 将手绘草图、图标或界面截图重建为结构清晰的 SVG。
- 为 Codex 工作流提供一个可复用的图片转 SVG Skill。
- 避免复杂照片被 AI 凭空重画成不相干的插画。
