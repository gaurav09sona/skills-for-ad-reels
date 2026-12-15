# 用图像模型做一个地点

地点是一份数据：天空的颜色，加上从远到近的几层，每层放哪些元素、怎么动，再标出角色站的位置。元素（树、灯、房子、地面）由 Codex 画在一张"道具表"上，再由 `tools/import-elements.mjs` 切开、还原成形状和颜色，变成库里普通的元素。之后五种画风都能画，镜头移动时远近分层自己会动。

你要做的：写准道具表的请求、看图、跑一条命令、写地点数据。

## 需要的

- Codex 命令行 `codex`（装在 PATH 里）。
- 两个本地服务开着（5183、5184）。没开就在仓库根目录运行 `npm start`。

## 一、先想清楚这个地点

写 `universe/briefs/place-<地点id>.md`，几行就够：

- 这是哪里，什么时候（白天、夜晚、下雪）。
- 远景、中景、近景各有什么。
- 角色站在哪几处（这些就是 `marks`）。
- 什么在动：飘雪、摇晃的灯笼、游过的鱼。

然后看库里已经有的元素，能用的直接用；全部够用时跳过第二、三节，直接写地点数据：`node tools/catalog.mjs` 之后，`public/catalog/catalog.json` 的 `elements` 里有全部元素的名字；展示页 http://localhost:5183/workbench.html 的"元素"页签能看图。天空、太阳、月亮、星星、云、雨、雪在 `tools/paper/elements/sky.mjs` 里都有。

## 二、道具表

没有的元素，用 Codex 画。模板在 `.opencode/skills/paper-theatre/place-prompts/1-elements.md`：

- `{{文件名}}` 换成 `el-<主题>-1`（第二张就是 `-2`）。主题是这批元素的名字，例如 `palace-garden`。
- `{{道具清单}}` 一行一个，写清楚是什么、什么颜色、什么特点。一张表最多 8 个，排 2 行；`{{行数}}` 写 1 或 2。
- 长条的东西（一段地面、一排远山、一道围墙）也可以画在表上，写明"横向的长条"。
- `{{色调}}` 写这个地点的整体色调。

另存为 `refs/el-<主题>-1.md`，在 `refs/` 里发，附上一个角色的参考图，让画法一致：

```sh
cd refs
codex exec -C . --skip-git-repo-check --approve-for-me -m gpt-6-astra -i prince-g-ref.png -o last-message.md - < el-<主题>-1.md
```

打开图看一次：背景是不是纯品红色，个数对不对，每样东西是不是完整、互相分开、没有碎屑。不对就改请求重发，最多重发两次。

## 三、切开、还原

```sh
node tools/import-elements.mjs <主题> --sheet refs/el-<主题>-1.png --names lamp,bench,pine
```

- `--names` 按图上的顺序（一行一行、从左到右）给每样东西起名字，用小写英文和连字符。元素在库里叫 `el-<名字>`，全库不能重名，重名时工具会告诉你。
- 有第二张表就再加一组 `--sheet ... --names ...`。
- 它写出 `tools/paper/elements/<主题>.mjs`，并出一张 `shots/import-el-<主题>.png`，是切下来的每一块。
- 看效果：`node tools/elements.mjs <主题>`，打开 `shots/elements-<主题>-paper.png`。

## 四、写地点数据

写 `tools/paper/sets/<地点id>.mjs`，照 `tools/paper/sets/seabed-garden.mjs` 的结构。字段的意思写在 `src/play/stage2d.js` 里 `StageSet` 上方的注释。

- `size`：宽 3200–4000、高 1500–2200。镜头在缩放 1 时看到 1920×1080，角色约 570 高。
- `sky`：天空从上到下的颜色，`[[y, 颜色], ...]`。
- `layers`：从远到近。远景 `depth` 0.4–0.6，中景 0.7–0.9，近景 1 以上；`{ actors: true, depth: 1 }` 是角色站的那一层，放在中景和近景之间。
- 每个元素：`{ el: 'el-名字', x, y, w }`，`x, y` 是它底边中点的位置，`w` 是宽。会动的加 `sway`、`bob`、`drift`、`pulse`。
- 元素的大小要和 570 高的角色相称：一扇门约 600 高，一棵树 900–1400 高，一盏灯 700 高；室内的桌面在大人腰的高度（约 300 高），椅子、炉子、柜子照真实比例。片子里会动、会被注意的小道具（一只鹅、一顶王冠、一颗珍珠）宁可比真实大一点，宽 200–350，要让人一眼看清。
- 用 `setshot --zoom 1` 看时，把角色放进去比一比大小。
- `marks`：4 到 8 个有名字的站位，如 `centre`、`door`、`enterLeft`、`enterRight`（画面外两侧）。站位周围留出空地。

## 五、看

```sh
node tools/setshot.mjs <地点id>            # shots/set-<地点id>-paper-0.jpg、-1、-2
node tools/setshot.mjs <地点id> --zoom 1   # 正常镜头大小下的局部
```

打开看：远中近有没有层次，元素和角色的大小相不相称，站位前面有没有东西挡着。不对就改数据，最多改两轮。

## 不要做的

- 不要用代码去画元素，元素只从道具表来；也不要改 `tools/import-elements.mjs`、播放器、导演程序和别的地点。工具有问题就在回复里说是哪一步、什么现象。
- 不要写检查脚本，不要做多轮自查。
