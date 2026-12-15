# Generate Pixel Animation Asset

语言：[English](./README.md) | [简体中文](./README.zh-CN.md)

`generate-pixel-animation-asset` 是一个 Codex 桥接 skill，用来把生成式像素 sprite sheet 打磨成游戏可以直接加载的动画素材。它连接两个互补流程：

- [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge)：负责生成和规则化 2D sprite sheet，输出透明帧、GIF 预览和 metadata。
- [Xsfeng0213/pixel-spritesheet-slicer](https://github.com/Xsfeng0213/pixel-spritesheet-slicer)：负责修复、分类、精确裁切不规则 sprite sheet，导出动作文件夹和运行时 manifest。

这个桥接 skill 的核心判断是：什么时候 Forge 的规则网格输出已经足够，什么时候需要升级到 Slicer，用显式 cut plan 和视觉 QA 来出货。

## 输出内容

典型最终输出：

```text
assets/
  frames/
    manifest.json
    idle/
      00.png
      01.png
    attack/
      00.png
      01.png
  previews/
    idle.gif
    attack.gif
    contact-sheet.png
```

游戏运行时应该加载 `assets/frames/manifest.json` 和它引用的透明 PNG 帧。GIF 和 contact sheet 主要用于预览与 QA。

## 仓库准备

本仓库会把两个上游项目 clone 到 `.upstreams/` 下作为本地执行和参考来源。该目录已被 git 忽略，所以首次拉取本仓库后需要单独 clone：

```powershell
New-Item -ItemType Directory -Force -Path ".\.upstreams" | Out-Null
git clone https://github.com/0x0funky/agent-sprite-forge.git ".\.upstreams\agent-sprite-forge"
git clone https://github.com/Xsfeng0213/pixel-spritesheet-slicer.git ".\.upstreams\pixel-spritesheet-slicer"
```

安装 Forge 和桥接脚本会用到的 Python 图像依赖：

```powershell
python -m pip install Pillow numpy
```

## 工作流

1. 先用 Forge 生成原始图片，并对规则网格执行去背、切帧、对齐和 GIF 预览。
2. 当动作标签、缩放、脚底锚点、边缘检查和 GIF 预览都通过时，直接接受 Forge 输出。
3. 当 sheet 出现间距不均、动作分组错误、边缘碎片、重复角色，或特效需要 `keepDistance`/`keepAll` 时，升级到 Slicer。
4. 创建或编辑 Slicer cut plan，导出帧，运行 margin check，并检查 contact sheet。
5. 生成预览 GIF，验证最终 manifest 和帧文件包。

## 辅助脚本

从 Forge metadata 生成 Slicer 初始 cut plan：

```powershell
python .\scripts\forge_meta_to_cut_plan.py `
  --meta ".\runs\hero-idle\pipeline-meta.json" `
  --action idle `
  --speed 180 `
  --output ".\tmp\idle-cut-plan.json"
```

从 Slicer 风格 manifest 生成动作 GIF 预览：

```powershell
python .\scripts\manifest_to_gifs.py `
  --frames-root ".\assets\frames" `
  --output-dir ".\assets\previews"
```

验证最终动画素材包：

```powershell
python .\scripts\validate_animation_asset.py `
  --frames-root ".\assets\frames" `
  --gifs-dir ".\assets\previews"
```

更完整的命令契约见 [references/upstream-contracts.md](./references/upstream-contracts.md) 和 [references/output-contract.md](./references/output-contract.md)。

## 安装为 Codex Skill

把本仓库复制或 junction 到 Codex skills 目录：

```powershell
$skillPath = (Resolve-Path ".").Path
New-Item -ItemType Junction `
  -Path "$env:USERPROFILE\.codex\skills\generate-pixel-animation-asset" `
  -Target $skillPath
```

安装或更新后，重启 Codex session 让 skill 重新加载。
