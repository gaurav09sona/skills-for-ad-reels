# LibTV CLI 命令参考 + 能力边界

> 跨项目通用的 LibTV CLI 操作手册。本文件只讲 **CLI 怎么用 / 能干什么 / 不能干什么**；具体某部短片的设定、踩坑案例见各项目自己的工程记忆。
> 文中标注 **「案例」** 的内容来自一部"30岁生日 2D 绘本动画短片"的实战，仅作说明，不是通用约束。

LibTV（liblib.tv）是 LiblibAI 的 AI 视频/图像创作平台。官方 CLI（`libtv`）把整个画布操作搬到命令行：项目 / 分组 / 节点 / 模型 / 素材都靠 `libtv <子命令>` 完成。

> **当前审计边界（CLI 1.0.2，2026-08-05）**：认证、`star-video2` schema、创建模型名和受控多参考顺序以[能力快照](capability-snapshot-2026-08-05.md)与 [AGENTS.md 槽位契约](../AGENTS.md#32-参考图槽位契约唯一准则)为准。未标为本次实测/schema 的平台行为是【历史经验，未重测】，不可当作当前保证。

**铁律：不要绕过 CLI 自己拼 HTTP。** 旧的 `sk-libtv-*` access key + agent-im OpenAPI 已**废弃**，且旧 API 创建的项目**不会**出现在用户 web dashboard 里。只用 CLI。

---

## 0. 核心心智模型（先读这一节）

### 三层结构：项目 → [分组] → 节点

```
浏览器登录(凭据)
  └─ project create / use   绑定 cwd（写 .libtv/project.json）
       └─ [可选] group create / use   分组（节点的容器，便于批量按序跑）
            └─ upload 资源节点  ∪  node create -t <type>  生成节点
                 └─ 用 --left / NDJSON 管道 连边（连线顺序 = 上游引用顺序）
                      └─ --run 触发生成  /  group --run 整组按序跑
```

- **项目（project）**：一个画布，对应一个 CLI 返回的项目 ID，并对应一个 web canvas 页面；不假定 ID 符合 UUID 格式。
- **分组（group）**：节点的容器，纯组织用途，可整组按序触发。
- **节点（node）**：画布上的一个块。资源节点（upload 的图/视频/音频）和生成节点（image/video/audio/...）都是节点。

### 每个节点的 data 分两块（决定参数走 `-s` 还是 `-u`）

| 写入位置 | 用哪个参数 | 语义 | 校验 |
|---|---|---|---|
| `data.params.*` | `-s, --set k=v` | **生成器参数**（喂给模型的） | 走模型 schema 校验，schema 外的键被拒 |
| `data` 顶层 | `-u, --update k=v` | **节点自身属性**（不影响生成） | 仅白名单拒写 |

这是最容易混淆的点。记忆口诀：**「喂给模型的走 `-s`，节点自己的走 `-u`」**。
- `-s model="StarVideo 2.0"`、`-s ratio=16:9`、`-s prompt=...` → 生成参数 → `-s`
- `-u content='[...]'`、`-u rows='[...]'`、`-u clipTimelineData='[...]'` → 节点属性 → `-u`

`--prompt "..."` 是 `-s prompt=...` 的语法糖，后写覆盖前者。

---

## 1. 安装与登录

### 一次性安装

**Windows PowerShell**：
```powershell
Invoke-WebRequest -Uri "https://liblibai-web-static.liblib.cloud/cli/latest/install-libtv-cli.ps1" -UseBasicParsing | Invoke-Expression
```

**macOS / Linux**：
```bash
curl -fL "https://liblibai-web-static.liblib.cloud/cli/latest/install-libtv-cli.sh" | sh
```

安装后可执行文件在 `~/.libtv/`（Win：`%USERPROFILE%\.libtv\libtv.exe`，已加 PATH）。验证 `libtv --version`。
**调用约定**：脚本里建议固定绝对路径，避免 PATH 不一致：
```powershell
$libtv = "$env:USERPROFILE\.libtv\libtv.exe"
& $libtv --version
```

### 登录（必须，浏览器同源）

```bash
libtv login web              # 系统默认浏览器打开 → 登录完自动回调（也可 --open）
libtv login phone -p <11位>  # 备用：手机短信
libtv account info           # 成功退出是登录检查；不输出或记录账户详情
```

凭据落 `~/.libtv/credentials.json`，与 web 账号 100% 同源——**只有这样 CLI 创建的项目才会出现在 web dashboard**。不能离线拿 token，必须浏览器或手机登录。

【2026-08-05 实测】`project list` 仅用于列举/可见性；空列表不是认证证明。

---

## 2. 项目（project）

```bash
libtv project create "项目名"      # 记录 CLI 返回的项目 ID；不假定其符合 UUID 格式
libtv project use <PROJECT_ID>     # 写 .libtv/project.json，把项目绑定到当前 cwd
libtv project list                 # 列项目（注意 -p 是页码，不是项目 ID）
libtv project unuse                # 解绑当前 cwd
libtv project [<PROJECT_ID>]       # 默认子命令：拉该项目画布 nodes+edges 摘要
```

**绑定 cwd 的意义**：`project use` 之后，在该目录下跑 `libtv node` / `libtv upload` 等**不用再传项目 ID**。一个目录绑一个项目。根据项目名选择时，只绑定唯一且完全匹配的一项；零项或多项匹配必须停止并人工确认。

> 一个项目对应一个 CLI 返回的项目 ID，绑定到一个本地工作目录；示例一律用 `<PROJECT_ID>` 占位。

---

## 3. 分组（group）

```bash
libtv group create "<名>"                       # 建空组（建组必须用 create！）
libtv group create "<名>" --node A --node B     # 建组并挂入节点
libtv group use "<名>"                           # 绑定为 cwd 默认分组（后续新节点自动入组）
libtv group "<名>" --node A --node B [--run]     # 给已有组挂节点 / --run 整组按序跑
libtv group list
libtv group unuse
```

**坑**：`libtv group "<名>" --node ...` **不会自动建组**——组不存在时这条会失败。**新组一律先 `group create`**。

> 「案例」画布按制作阶段分 5 组：故事板 / 角色场景参考 / 道具 / 房子参考 / 视频成片。分组只是组织，不改变生成行为。

---

## 4. 上传资源（upload）

把本地文件变成画布上的资源节点（之后可作 `--left` 参考）。

```bash
libtv upload "<节点名>" -f <本地路径> [-t image|video|audio] [-g <分组>]
```

| 参数 | 作用 |
|---|---|
| `-f, --file` | 本地文件路径（**必须是 CLI 能读到的磁盘路径**） |
| `-t, --type` | 资源类型；可省略时按扩展名推断，混淆时显式指定 |
| `-g, --group` | 直接上传进指定分组 |

stdout 出**单行 JSON（NDJSON）**，含新节点 key，可直接管道接给下游（见第 8 节）。

**坑**：聊天对话框里贴的附件，CLI **读不到磁盘字节**——必须让用户先把文件存到项目目录、给出路径，才能 upload。

---

## 5. 节点（node）—— 核心

### 5.1 创建 / 更新 / 删除

```bash
# 创建（同名会报错）
libtv node create "<名>" -t <type> --prompt "..." -s k=v --left X [--run]

# 默认子命令：存在则更新，不存在可建（用于"覆盖式"改参数 / 单独触发）
libtv node "<名>" [--prompt ...] [-s ...] [--run]

# 改展示名（注意：-u name= 会被拒，必须用 --name）
libtv node "<名>" --name "<新名>"

# 列 / 删
libtv node list [-g <分组>]
libtv node delete "<名>"
```

| 关键参数 | 说明 |
|---|---|
| `-t, --type` | 节点类型，见第 6 节。**创建后不能改 type**，要改只能删了重建 |
| `--prompt "..."` | = `-s prompt=...`，提示词 |
| `-s, --set k=v` | 生成器参数（`data.params`，走 schema） |
| `-u, --update k=v` | 节点属性（`data` 顶层，不走 schema） |
| `--left X` / `--right X` | 设置入边/出边（**整体替换**，与 add/rm 互斥） |
| `--left-add X` / `--left-rm X` | 增量加/删一条入边（与 `--left` 整体替换互斥，一次只能用一套） |
| `--name` | 改展示名 |
| `--run` | 触发生成（`node create` 不能单独 `--run` 已生成的节点，单触发用默认子命令） |

### 5.1.1 `--run` 超时后的安全动作

【2026-08-05 实测】两次 `node create --run` 的前台调用超时，但后端作业继续。超时或失败提示后，先查询**同名既有节点**；只有在确认节点不存在时才考虑重新创建。若存在，等待/检查它的状态并且只消费验证过的 MP4 结果。不要把“create-then-verify”写成自动删除、自动重建的同义词。

### 5.2 连边语义（重要）

- `--left` 的**连线顺序 = 上游引用顺序**。prompt 里用 `{{Image 1}}` `{{Image 2}}` ... `{{Video 1}}` 引用第 N 个上游。
- 对当前受控多参考 `image2video`，使用唯一契约：故事板→角色→场景→按需道具，并让 `{{Image N}}` 与相邻 `--left` 机械对应。schema 定义允许输入数，A/B 证据才定义该推荐语义顺序；见 [AGENTS.md](../AGENTS.md#32-参考图槽位契约唯一准则)。单图、其他模式和 image-to-image 的顺序是【历史经验，未重测】，不要把此结论外推为“角色总在第一张”。

### 5.3 `-s` vs `-u` 对照（再强调）

| | `-s, --set` | `-u, --update` |
|---|---|---|
| 写入 | `data.params.*` | `data` 顶层 |
| 语义 | 生成器参数 | 节点属性 |
| 校验 | 走模型 schema（外键被拒） | 仅白名单拒写 |
| 例 | `-s model=...` `-s ratio=16:9` `-s prompt=...` | `-u content='[...]'` `-u rows='[...]'` `-u clipTimelineData='[...]'` |

**`-u` 拒写键（白名单外）**：`params` / `name` / `label` / `type` / `action` / `taskInfo` / `prevTaskInfo` / `generatorType` / `isStale`。
→ 改名用 `--name`，改参数用 `-s`，改 type 只能删重建。

---

## 6. 节点类型（`-t`）

| type | 用途 | 模型 schema 来源 |
|---|---|---|
| `text` | 文字生成（旁白、剧情、图→文、视频→文） | `model search -t text` |
| `image` | 图像生成 / 图生图 / 多图参考 | `model search -t image` |
| `video` | **视频生成**（主战场） | `model search -t video` |
| `audio` | 配音 / BGM / 纯乐器 | `model search -t audio` |
| `script` | 脚本节点（含 rows 分镜表） | `model search -t script` |
| `storyboard` | 分镜表视图（与 script 共用 data） | 同 script |
| `video-clip` | 视频时间线合成 / 终剪 | **无** model schema，靠 `data` 顶层字段 |

**不能创建的类型**：`group`（用 `libtv group`）、`custom`（CLI 不支持）。

---

## 7. 模型（model）—— 用之前先查 schema

```bash
libtv model search -t <type> [关键词]   # 列该类型可用的 modelKey
libtv model <modelKey>                   # 拉该模型完整参数 schema（取值范围 / 默认 / 必填）
```

**铁律：用任何模型前，先 `libtv model <modelKey>` 拉 schema**，照着 schema 写 `-s`，否则 schema 外的键直接被拒。

### 7.1 视频模型：StarVideo 2.0（schema 查询键 `star-video2`）

【实时 schema】`libtv model star-video2` 使用的是 **modelKey**；当前 `node create --help` 接受的创建参数是 **modelName**，所以 `-s model=` 必须写 `StarVideo 2.0`，不能写 `star-video2`。

通用调用骨架：
```powershell
& $libtv node create "镜头XX" -t video `
  --prompt "{{Image 1}} 是 clean 九宫格拍摄脚本；{{Image 2}} 是角色定版、唯一外观依据；{{Image 3}} 是场景定版、只确定布局。" `
  --left "sb_XX_clean" --left "ref_char" --left "ref_scene" `
  -s model="StarVideo 2.0" -s modeType=image2video `
  -s ratio=16:9 -s resolution=720p -s duration=8 -s enableSound=off `
  --run
```

**StarVideo 2.0 当前 schema**（以 `libtv model star-video2` 实际输出为准）：

| 参数 | 本次 schema 允许值 | 说明 |
|---|---|---|
| `model` | `StarVideo 2.0`（modelName） | 创建必填；schema 查询仍用 `star-video2` |
| `modeType` | `image2video` | 本次核对的多图模式 |
| 图像输入 | 1–9 张 | 数量边界由 schema 决定 |
| `ratio` | `adaptive` / `16:9` / `4:3` / `1:1` / `3:4` / `9:16` / `21:9` | 画幅 |
| `resolution` | `480p` / `720p` / `1080p` / `4k` | `720p` 是生产试错选择，不是本条声称的 schema 默认 |
| `duration` | 4–15 秒 | 8 秒是生产示例选择，不是唯一值 |
| `enableSound` | `on` / `off` | 以实际 schema 为准 |

> 【历史经验，未重测】720p 试错、1080p 定稿是常用生产策略；固定积分价格或退款不可假定，须以提交前估算和平台可见记录为准。

### 7.2 `modeType` 选择表（关键决策）

| modeType | 入边要求 | 用途 / 何时选 |
|---|---|---|
| `text2video` | 仅 prompt | 纯文生，无参考图 |
| `singleImage2video` | 1 张图 | 单图驱动**微动作**（推近、转头）；也用于**尾段续拍**（拿上一段尾帧续生成） |
| `frames2video` | 1–2 张图 | **首尾帧过渡**：锁定起止画面，中间补帧 |
| `image2video` | 1–9 张图 | 【2026-08-05 实测】多图参考主用：clean 故事板→角色定版→场景定版→按需道具（见 [槽位契约](../AGENTS.md#32-参考图槽位契约唯一准则)） |
| `mixed2video` | 1–15 项 | 图+视频+音频混合 |
| `video2video` / `videoEdit2video` / `audio2video` | 视/音频入边 | 视频/音频驱动，少用 |

**当前受控主流程 = `image2video`**：按槽位契约挂 clean 故事板、角色定版、场景定版和按需道具；其它模式的参考顺序为【历史经验，未重测】。

### 7.3 图像模型

| modelKey | 强项 | 主用场景 |
|---|---|---|
| `nebula-ultra` | **编辑 / 一致性强 / 局部改图** | image2image 改图（"只改 X、其他不变"）、九宫格重绘、去格号 clean、高清重绘（支持 4K，小格脸用 2K 会糊） |
| `seedream-4` | **中文文字渲染强** | 需要画面内出现准确中文文字时 |
| `lib-image-2` | 图生图衍生 | 在已有图基础上做变体 |

> 局部改图惯用法：`nebula-ultra` + image2image + 强约束 prompt「只改 X，其他一切保持不变」，一致性最好（「案例」改木牌文字、去九宫格格号均用此法）。

### 7.4 音频模型

| 类别 | modelKey 示例 | 关键参数 |
|---|---|---|
| 音乐 / 纯乐器 | `vocal-music`、`mureka-8` | **必须加 `-s scene=Music`** |
| 配音 TTS | speech 系列 | 默认即 TTS 场景 |

**坑（必记）**：音频节点**默认是 TTS 场景**。生成音乐时若不加 `-s scene=Music`，`node create` 会报「场景不一致」。

---

## 8. NDJSON 管道（批量利器）

上游 stdout 出单行 JSON（NDJSON），含 nodeKey / newNodeKey；下游 stdin 按行读，**等价于 `--left`**。

```bash
# 上传后直接连给下游
libtv upload "ref" -f ./a.png | libtv node "下游"

# 多上游汇入（&& 熔断，不用 ;）
(libtv node "图A" && libtv node "图B") | libtv node create "汇总" -t image --prompt "..."

# 建组 + 绑定 + 整组按序跑
libtv group create "本镜资源组" | libtv group use -r     # -r = 从 stdin 读 key
libtv group "本镜资源组" --node 镜头A --node 镜头B --run
```

铁律：
- 用 `&&` 不用 `;`（失败要熔断）；bash 脚本头加 `set -euo pipefail`。
- **不要并行 `&` 写同一管道**——NDJSON 行会撞。串行，或各写文件再合并。
- 终点节点用 `>/dev/null` 抑制 stdout，避免误流到外层管道（位置用错会让下游收不到 key）。

> **Windows 注意**：PowerShell 的 `|` 传的是对象不是字节流，跨 native exe 管道行为可能与 bash 不同。复杂管道在 Windows 上更稳的做法是**分步执行 + 显式 `--left`**，而非长管道（见第 11 节 Windows 实战）。

---

## 9. 特殊工作流

### 9.1 脚本 → 分镜图组（script storyboard）

```bash
libtv node create "分镜脚本" -t script --prompt "..." -s model=<script模型>
libtv node "分镜脚本" --run                               # 先生成 rows（必须先有 rows！）
libtv script storyboard "分镜脚本" -s model=seedream-4 -s aspectRatio=16:9
```

- `script storyboard` 把脚本的 rows 一键派生成 **image 子节点**并逐张 run。
- **出的是 image 节点，不是 video**——后续仍需为每张图建 StarVideo 2.0 video 节点。
- 不能为每张图单独传 prompt，要改就改脚本 rows 里的 `imageGenerationPrompt`。

### 9.2 终剪（video-clip）

```bash
{ for n in 镜头01 镜头02 ... 镜头30; do libtv node "$n"; done } | \
  libtv node create "终剪" -t video-clip --prompt "按时长顺序对齐" >/dev/null
# 时间线靠 -u 顶层字段设置（如 -u clipTimelineData='[...]' / -u clips='[...]'）
```

`video-clip` **无 model schema**，时间线数据走 `data` 顶层（`-u`）。
> 实操中，平台终剪不如本地 ffmpeg 可控；「案例」的成片转场/配乐/字幕全部用本地 ffmpeg 完成（见 production-pipeline 文档），libtv 只负责单镜素材生成。按需选择。

### 9.3 图像快捷（image shortcut，九宫格 Slash）

```bash
libtv image shortcut list
libtv image shortcut <场景> -n <源图>
```

---

## 10. 能力边界（不能干什么）

| 限制 | 应对 |
|---|---|
| 不能创建 `custom` / `group` 类型节点 | 分组用 `libtv group`；custom 不支持 |
| **不能改节点 `type`** | 删除重建 |
| 不能离线获取 token | 必须浏览器 / 手机登录 |
| **`-s` 写 schema 外的键被拒** | 写前 `libtv model <modelKey>` 查 schema |
| `-u` 拒写 `params/name/type/...` 等白名单键 | 改名 `--name`、改参数 `-s`、改 type 删重建 |
| `--left` 与 `--left-add/--left-rm` 互斥 | 一次只用一套 |
| `script storyboard` 必须先有 rows | 先 `node "<脚本>" --run` 出 rows |
| `script storyboard` 不能逐图自定义 prompt | 改脚本 rows 里 `imageGenerationPrompt` |
| `video-clip` 无 model schema | 时间线走 `-u` 顶层字段 |
| `audio` 多数模型无 `modeType.items` | 入边数靠 schema `rules` 约束；音乐记得 `-s scene=Music` |
| `node create` 同名报错、不能单独 `--run`、不接 `--name` | 覆盖/单触发用默认子命令 `libtv node "<名>"`；改名 `--name` |
| **真人合规墙**：视频模型对"含真人形象的参考图"会拒 | 报「参考图可能包含真人形象，请先合规校验」——CG 化/裁剪都拦不住，必须走平台官方真人形象授权校验（网页端）；或纯文字描述长相、不挂真人图绕过（相似度打折） |
| 内容安全审核可能拒整条生成 | 【历史经验，未重测】可用短时探针 + 参考图二分法定位真凶；任何退款/积分变化都以平台可见确认结果为准 |

---

## 11. Windows / PowerShell 实战要点

CLI 是跨平台的，但本手册作者环境是 Windows，以下是反复踩到的环境坑（与 CLI 本身无关，但影响调用）：

| 坑 | 解法 |
|---|---|
| `.ps1` 文件存中文 prompt 被 GBK 读乱码 | 中文 prompt 用**内联** PowerShell 命令，不写进 `.ps1` 文件 |
| PowerShell 输出中文乱码 | 调用其他 Python 工具时 `$env:PYTHONIOENCODING = "utf-8"`（CLI 内部多数已处理） |
| 长 NDJSON 管道在 PowerShell 行为怪 | 改**分步执行 + 显式 `--left`** 引用上游节点名，比长管道稳 |
| `cv2.imread` 读不了中文路径 | 用 `cv2.imdecode(np.fromfile(p,dtype=np.uint8),1)` 读、`imencode(...).tofile(p)` 写 |
| 长时间生成阻塞终端 | 用后台任务提交 + 轮询查节点（见 production-pipeline 的"后台任务模式"），不死等 `--run` |

---

## 12. 一眼速查（cheat sheet）

```bash
# 登录 & 绑项目
libtv login web
libtv account info                             # 成功退出才证明已登录
libtv project use <PROJECT_ID>                 # 在项目目录里执行一次

# 查能力
libtv model search -t video                    # 列视频模型
libtv model star-video2                        # 拉 StarVideo 2.0 schema

# 上传参考 + 出一条视频（最常用）
libtv upload "ref_char" -f ./char.png
libtv node create "shotXX" -t video --prompt "{{Image 1}} 是 clean 故事板；{{Image 2}} 是角色定版；{{Image 3}} 是场景定版。" \
  --left "sb_XX_clean" --left "ref_char" --left "ref_scene" \
  -s model="StarVideo 2.0" -s modeType=image2video \
  -s ratio=16:9 -s resolution=720p -s duration=8 -s enableSound=off --run

# 改参数重跑（覆盖式，用默认子命令）
libtv node "shotXX" -s resolution=1080p --run

# 改名 / 改边 / 删
libtv node "shotXX" --name "镜头XX定稿"
libtv node "shotXX" --left-add "ref_prop"
libtv node delete "shotXX_废稿"

# 分组批量
libtv group create "本段镜头"
libtv group "本段镜头" --node shot05 --node shot06 --run
```

---

> 配套文档：[production-workflow.md](production-workflow.md)（九宫格→clean→视频→剪辑全管线、后台查询、自查、合规墙实战）。本文件聚焦“CLI 命令本身怎么用”。
