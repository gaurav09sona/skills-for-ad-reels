# 用图像模型做一个角色

角色由图像模型（Codex）画出来，再由 `tools/import-character.mjs` 切开、还原成形状和颜色，变成库里一个普通的角色。之后它和别的角色完全一样：五种画风都能画，导演程序能让它走、游、挥手、换表情，展示页里能看到。

你要做的事很简单：把请求写准、看图对不对、跑一条命令、必要时手调几个数字。动作、表情切换、关节、出片都不用你管。

## 需要的

- Codex 命令行 `codex`（装在 PATH 里），它能生成图片。
- 两个本地服务开着（5183、5184）。没开就在仓库根目录运行 `npm start`。
- 角色的文字描述：`universe/briefs/<id>.md`。

## 一、三张图

三份请求的模板在 `.opencode/skills/paper-theatre/character-prompts/`。把里面的 `{{…}}` 换成这个角色的内容，另存到 `refs/<id>-1.md`、`-2.md`、`-3.md`，然后在 `refs/` 里发：

```sh
cd refs
codex exec -C . --skip-git-repo-check --approve-for-me -m gpt-6-astra -o last-message.md [-i 附图] - < <id>-1.md
```

1. **参考图** `refs/<id>-ref.png`。模板 `1-reference.md`。`{{角色描述}}` 换成描述原文。和库里已有的生成角色是一家人时，把 `{{同一套画法}}` 换成"附图是同一个故事里的另一个角色，请用完全相同的画法、比例和纸张质感。"，并用 `-i` 附上那个角色的参考图（例如 `refs/mermaid-g-ref.png`）；否则删掉这一行。
2. **零件图** `refs/<id>-parts.png`。人形用 `2-parts-humanoid.md`，鱼尾用 `2-parts-fishtail.md`。`{{头饰}}` 换成"4. 王冠"这样的一行（编号接在前一项后面）；没有头饰就删掉这一行，后面的编号顺延。用 `-i` 附上参考图。
3. **表情图** `refs/<id>-faces.png`。模板 `3-faces.md`，用 `-i` 附上零件图。

每张图生成后用读图工具打开看一次：

- 参考图：拿描述逐条对。
- 零件图：零件个数对不对，是不是整齐的两排，零件之间有没有互相接触，被挡住的部分有没有画完整，有没有刘海。
- 表情图：是不是两行三列六个头，除了表情是不是一模一样。

不对就改请求重发。同一张图最多重发两次。

## 二、切开、还原、装好

```sh
node tools/import-character.mjs <id> --parts refs/<id>-parts.png --faces refs/<id>-faces.png --name <名字> --skeleton humanoid|fishtail [--no-back-hair]
```

- 零件图里没有后发时加 `--no-back-hair`。
- 它写出 `tools/paper/cast/<id>.mjs`，并出一张 `shots/import-<id>.png`，是切下来的零件，可以看一眼有没有切错。

## 三、看设定图，手调

```sh
node tools/sheet.mjs <id>
```

打开 `shots/sheet-<id>-paper.png` 看一次，对照参考图。工具只会把头饰摆在头顶正中、把零件按通常的比例摆，有不对的地方改角色文件里的一行 `const NUDGE = {...}`：

```js
const NUDGE = { headpiece: { at: [88, 64], scale: 0.62, turn: -12 } };
```

`at` 是整体挪动多少（向右、向下为正），`scale` 是放大缩小（一个数，或 `[横, 竖]` 分开缩放），`turn` 是再转多少度，都以这个零件自己的中心为准；要绕别的点转或缩放，加 `about: [x, y]`。`head` 的手调也会用在六张表情上。零件名：`headpiece`（头饰）、`hairFront`、`hairBack`、`head`、`torso`、`upperBack`、`foreBack`（画面左边那条手臂）、`upperFront`、`foreFront`（右边那条）、腿是 `thighBack`、`shinBack`、`thighFront`、`shinFront`，鱼尾是 `tail1`、`tail2`、`fin`。

最常见的问题是头发盖住了眼睛：这时一定要用 `hairFront` 的 `at` 往上挪（必要时 `scale` 缩小一点），直到两只眼睛完整露出来。

改完重出设定图再看。最多改两轮。这一行在重新运行 `import-character` 时会保留。

## 四、让它演一小段

照 `universe/films/gen-test.mjs` 写一个 `universe/films/<id>-test.mjs`：一个地点，十秒左右，让它出场、挥手、换两三个表情。

角色的大小：不写 `scale` 就是标准大小 0.64（一个角色在场景里约 570 单位高），所有角色都按这个画，所以站在一起自然是一家人的比例。只有确实要更大更小（孩子、巨人、远处的人）才写，例如 `scale: 0.56`。然后：

```sh
node tools/stills.mjs <id>-test paper <id>-test 2 5 8
```

打开这几张图看：它在场景里大小合适吗，动作和表情对吗。

## 五、要和原画一模一样时：整图做角色

上面的做法会把图描成纯色形状，五种画风都能画它，但细节会丢。原画光泽、渐变很多（比如日系 Q 版立绘），描完不像了，就改用整图：**参考图本身当身体，只把手臂单独剪出来，表情在同一张图上改**。样子和参考图一模一样；手臂、表情、跳、晃、走位都能演，头和腿不单独动；只有彩纸一种画风。

1. 参考图照第一节做好（`refs/<id>-ref.png`），长相、衣服、配件都要对。
2. 再发三种请求，模板在 `character-prompts/`，都在 `refs/` 里发：
   - `4-picture-noarms.md`：同一张图去掉两只手臂 → `refs/<id>-noarms.png`。附上参考图。
   - `5-picture-arms.md`：四段手臂摆成一排 → `refs/<id>-arms.png`。附上参考图和去掉手臂的图。
   - `6-picture-face.md`：同一张图只改表情，五个表情各发一次（开心 happy、惊讶 surprised、难过 sad、害羞 shy、闭眼 closed）→ `refs/<id>-face-<表情>.png`。附上去掉手臂的图。
3. 在去掉手臂的图上量三个数（单位是这张图的像素）：两个肩膀的位置、肩到指尖的长度、脸的椭圆（中心和半宽半高，要把两只眼睛整个包进去）。写一个 `refs/<id>-picture.json`：

```json
{ "id": "<id>", "name": "<名字>", "body": "refs/<id>-noarms.png", "arms": "refs/<id>-arms.png",
  "faces": { "happy": "refs/<id>-face-happy.png", "surprised": "...", "sad": "...", "shy": "...", "closed": "..." },
  "shoulders": [[360, 790], [664, 790]], "arm_length": 280, "face": [512, 560, 220, 140] }
```

4. 生成角色文件，再出设定图看：

```sh
python3 tools/picture-character.py refs/<id>-picture.json
node tools/sheet.mjs <id>
```

   它会把每张表情先和身体对齐再剪脸，并打印每张挪了多少。手臂太靠里、太短，就改 json 里的 `shoulders`、`arm_length` 重跑；平时手臂要稍微张开，用 `NUDGE` 给上臂和前臂同样的 `turn`，`about` 写肩膀的转轴。例子见 `refs/whale-girl-g-picture.json` 和 `tools/paper/cast/whale-girl-g.mjs`。

## 不要做的

- 不要用代码去画这个角色，不要改 `tools/import-character.mjs`、播放器、导演程序和别的角色。工具有问题就在回复里说是哪一步、什么现象。
- 不要写检查脚本，不要做多轮自查。
- 除了第五节的整图做法，不要把图片嵌进角色文件，角色文件里只有形状和颜色。
