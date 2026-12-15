# horizon-montage-generic

[English](README.md) | **简体中文**

一个 [Agent Skill](https://agentskills.io)，用 30–40 张静帧做一条 20–25 秒的品牌短片。每张图里都有一条弧形边缘：可能是星球的轮廓，也可能是一块面包、一幅粉笔画或一片花瓣。这些边缘全部对齐到画面里同一条弧线上，所以毫不相干的画面硬切在一起，看起来像一个连续的镜头。地平线上叠一句分三拍出现的衬线字标题，剪辑节奏从约 1 秒一刀逐步加快到 5 帧一刀，最后收在星球边缘的片尾卡上，首尾可以无缝循环。

它不绑定任何生图模型，也不绑定任何智能体，只要能读 `SKILL.md` 就能用。技能会为每个镜头写好提示词，静帧由你自己（或一个小适配器）用任意模型生成。地平线对齐、时间线、跟着剪辑点走的程序化配乐、Remotion 渲染和 QA 检查表都已包含。

![八个不同世界的生成镜头，共用同一条弧线](docs/shots_grid.jpg)

*蜂蜜、太阳、粉笔画、热成像、剪纸拼贴、云层、玛瑙和蜡笔画：材质各不相同，地平线只有一条。*

## 效果展示

### 地平线对齐表

![对齐表：每个镜头上都叠加了检测到的弧线](docs/registration_sheet.jpg)

`scripts/register_horizons.py` 会在每张图里找出弧形边缘，拟合抛物线，必要时补出天空，再对每个镜头做缩放和平移，让所有边缘重合。对齐表在每一格上同时画出目标弧线（绿色）和检测到的弧线（洋红色），哪张检测错了一眼就能看出来，再用 `data/registration_overrides.json` 修正即可。

### QA 检查表

![渲染成片的 QA 检查表，每个剪辑点一格](docs/qa_sheet.jpg)

`scripts/qa_sheet.py` 从渲染好的 MP4 里抽帧：每个镜头一帧，再加上三拍标题（"Every word / becomes / a world"，其中 `l` 会长出来，把 word 变成 world）、片尾几拍和循环接缝处。智能体交付前会看这张表来检查成片。

### 片尾卡

![片尾卡：星球边缘上方的品牌标识](docs/poster.jpg)

片子最后落在一条用代码画出的星球边缘上，配品牌图标和名称，这一帧同时也是海报。示例里用的是占位文字 "Your Brand" 和 "Your tagline here."。

以上图片都来自示例项目 [`examples/every-word-becomes-a-world/`](examples/every-word-becomes-a-world/)（23.5 秒，34 个镜头）。

## 安装

### 用 `skills` 命令行（适用于各种智能体）

```bash
npx skills add y-wi/horizon-montage-generic
```

[`skills`](https://github.com/vercel-labs/skills) 会自动识别你装了哪些智能体，把技能复制或软链接到它们各自的技能目录。常用参数：`-g` 装到用户目录（所有项目可用），不加则只装到当前项目；`-a <agent>` 指定智能体（`claude-code`、`codex`、`cursor`、`gemini-cli`、`github-copilot` 等）；`-y` 跳过确认。例如：

```bash
npx skills add y-wi/horizon-montage-generic -g -a codex -a cursor -y
```

### 手动复制

仓库根目录本身就是技能（`SKILL.md` 就在最上层），直接克隆到技能目录即可。文件夹名必须保持 `horizon-montage-generic`。

```bash
git clone --depth 1 https://github.com/y-wi/horizon-montage-generic <技能目录>/horizon-montage-generic
```

| 智能体 | 个人（所有项目） | 单个项目 |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` 或 `~/.agents/skills/` | `.cursor/skills/` 或 `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` 或 `~/.agents/skills/` | `.gemini/skills/` 或 `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` 或 `~/.agents/skills/` | `.github/skills/`、`.claude/skills/` 或 `.agents/skills/` |

其他支持 [Agent Skills](https://agentskills.io) 格式的智能体用法相同。如果你用的智能体不支持技能，把仓库克隆到任意位置，让它读 `SKILL.md` 并照着做就行。

### Claude Code 插件（可选）

这个仓库同时也是一个 Claude Code 插件市场：

```text
/plugin marketplace add y-wi/horizon-montage-generic
/plugin install horizon-montage-generic@y-wi
```

## 快速上手

直接跟智能体说，比如"给我的 App 做一条 23 秒的 horizon-montage 风格发布短片"。它会按 `SKILL.md` 执行，大致步骤如下：

```bash
# 0. 把模板复制进你的项目（<skill-dir> 指 SKILL.md 所在的文件夹）
cp -r <skill-dir>/template promo/my-film && cd promo/my-film && npm install

# 1.（可选）分析参考视频：剪辑节奏、弧线高度、配色
python3 scripts/analyze_reference.py ref.mp4 out/reference

# 2. 写好 data/shotlist.json 和 data/film.config.json，导出提示词
python3 scripts/gen_shots.py            # 生成 out/prompts.json、out/prompts.md

# 3. 用任意生图模型逐张生成，保存为 public/shots_raw/<id>.png

# 4. 对齐地平线，然后检查 out/registration_sheet.jpg
python3 scripts/register_horizons.py

# 5. 时间线和配乐
python3 scripts/build_timeline.py
python3 scripts/score.py && python3 scripts/score_check.py   # 查看 out/score_check.png

# 6. 渲染并做 QA
npm run render                           # 输出 out/horizon-film.mp4
python3 scripts/qa_sheet.py out/horizon-film.mp4             # 输出 out/qa_sheet.jpg
```

完整渲染前可以先导出单帧预览：`npx remotion still src/index.ts HorizonFilm out/f.jpg --frame=120`。

## 可选：自动生成静帧

`gen_shots.py` 可以为每个还没有图的镜头调用生成器。已有的图会跳过，失败会重试，日志写在 `data/gen_log.jsonl`：

```bash
# 一个定义了 generate(prompt, size, out_path, *, aspect, ref, refnote, shot) 的 Python 文件
python3 scripts/gen_shots.py --adapter scripts/adapters/my_adapter.py --jobs 2

# 或者包一层任意命令行工具
python3 scripts/gen_shots.py --cmd 'mytool --prompt-file {prompt_file} --size {size} -o {out}'
```

可以从 [`template/scripts/adapters/example_adapter.py`](template/scripts/adapters/example_adapter.py) 改起。API 密钥放在你自己的环境变量里，不要写进项目。加 `--force` 可以强制重新生成。

## 环境要求

- Node.js 18 以上和 npm（Remotion 4；第一次渲染会自动下载无头 Chrome）
- Python 3，装好 `numpy` 和 `Pillow`（`pip install numpy pillow`）
- `PATH` 里有 `ffmpeg` 和 `ffprobe`（用于参考视频分析、QA 检查表和网页版导出）
- 一个你自己选的生图模型或工具，仓库不内置也不强制任何模型

## 目录结构

```text
SKILL.md        技能本体：给智能体的流程和规则
references/     风格手册、镜头提示词写法、制作经验、QA 清单
template/       Remotion 工程和 Python 脚本，每条片子复制一份
examples/       完整示例：配置、镜头表、对齐修正、检查表、海报
docs/           README 用图
.claude-plugin/ 可选的 Claude Code 插件市场清单
```

## 许可证

[MIT](LICENSE) © 2026 y-wi
