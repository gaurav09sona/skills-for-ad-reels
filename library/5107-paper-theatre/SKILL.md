---
name: paper-theatre
description: 纸上剧场：用代码画的可复用童话角色、地点和元素，按剧本自动演出并输出带旁白字幕的视频。用于：把一个童话或原创故事做成短片（用户说一句话就开始）；给素材库新增角色、地点、元素或画风；查看和整理安徒生宇宙的素材目录。触发词：纸上剧场、安徒生宇宙、用纸上剧场做、做一个童话短片、加一个角色、加一个地点、paper theatre。
---

# 纸上剧场

一个故事 = 一份剧本数据。角色、地点、元素、画风都是库里现成的零件，由导演程序按剧本演出来，再逐帧渲染成视频。角色由 Codex 生图、再还原成形状和颜色；地点和元素用代码画；不用视频模型。

纸上剧场用 Step 5 制作。在线看全部故事、角色、地点和成片：https://labs.minlibuilds.com/paperX/

## 开始前

- 在仓库根目录工作。两个本地服务要开着：
  - `npx vite`（5183）：素材展示页 http://localhost:5183/workbench.html 和播放器。
  - `npx vite --config vite.film.config.mjs`（5184）：截图和出片专用，不会因为保存文件而刷新页面。
  - 用 `curl -s -o /dev/null -w "%{http_code}" http://localhost:5184/api/files` 检查；没开就启动它。
- 制作规范在 `universe/GUIDE.md`。新增任何素材之前先读它。
- 省着用电脑：一次只跑一个渲染命令；检查用彩纸画风，定稿后再换别的画风出片。

## 一、把一句话做成片子

用户会说一句话，例如"用纸上剧场做一支一分钟的《丑小鸭》"，也可能带上时长、画风、横竖屏，以及从展示页复制来的名字，如"小美人鱼 (mermaid)"、"toy-room"。括号里或单独出现的英文 id 就是库里的角色、地点或元素，必须用上。没说的按默认：一分钟、彩纸画风、16:9 横屏。

1. **读需求和目录。** `node tools/catalog.mjs` 会刷新 `public/catalog/catalog.json`，里面有全部故事、角色、地点、元素。库里已有这个故事的规划（`universe/stories/<id>.json`）时，角色和地点从它的 `cast`、`places` 里取；已有成片时先问用户是重做还是改。
2. **缺素材先补。** 新片子只用生成角色（文件名以 `-g` 结尾的，以及 `sea-king`；用 `ls tools/paper/cast` 看）。故事需要、但还没有生成版的角色，按 `character-gen.md` 用 Codex 做出来；地点按第三节。
3. **先把故事磨好，再写剧本。** 写一版分场大纲，然后自己当一次挑剔的观众改一遍：
   - 开头 5 秒内主角出场，并且有一个悬念或一个好看的动作。
   - 每一场只讲一件事，至少有一次看得见的变化（有人来了、东西变了、天气变了）。
   - 结尾回收开头出现过的东西。
   - 旁白短：一句不超过 22 个字，一场 2 到 4 句。画面能说清的不用字说。
   - 用户写的内容优先。用户只给了一句想法时，把大纲发给用户确认后再做；用户给了完整情节时直接做。
4. **写剧本** `universe/films/<id>.mjs`。格式见 `src/play/director.js` 开头的注释，样板是 `universe/films/little-mermaid.mjs`。要点：
   - 每场 `place` 用地点 id；角色的位置用地点的 `marks` 名字（在地点文件里），或直接写 `[x, y]`。位置是脚底的位置。
   - 镜头 `camera: [[时间, 目标, 缩放], ...]`，一场 4 到 6 个关键点：先交代环境（缩放 0.6–0.8），说话或有表情时推近（1.0–1.3）。`'@名字'` 是跟拍。
   - 动作 `act`：wave、waveBack、cheer、point、pointBack、reach、hold、nod、shake、jump、surprise、sad、laugh、shiver、cast。
   - 表情 `mood`：`mouth` 用 smile / grin / o / frown（个别角色有额外的，见角色文件），`eyes` 用 open / shut，`brows` 从 -12（担心）到 12（惊讶）。
   - 看向谁用 `look`；出场和退场用 `go` 到画面外的站位；效果有 `flash`、`shake`、`sparkle`、`bubbles`。
   - 画幅 9:16 时镜头只看到 1080 单位宽，角色要站得更近。
   - 进阶写法（都有最小例子可以照抄）：
     - 水面倒影，水里可以映出另一个角色：cast 里 `reflect: { y, as, alpha, from }`，例子 `universe/films/reflect-test.mjs`。
     - 一个角色骑在另一个身上：cast 里 `rides: '名字'`，例子 `universe/films/ride-test.mjs`。
     - 换装和配色：cast 里 `rig: { outfit: 'robe' }`，中途用 `do: 'swap'` 换。
     - 移动、隐藏地点里有 id 的物件（雪橇、纸船）：`{ t, item: 'sleigh', do: 'move' | 'hide' | 'show' }`，开场状态写在 `items` 里。
     - 让角色站进火里、船里：地点文件里有带名字的角色层时，cast 里写 `layer: '层名'`。
     - 坐下用动作 `sit`；拥抱、拍手、双手捧东西用 `hug`、`clap`、`hold`。
   - 生成角色：
     - 表情只有嘴 smile / grin / o / frown / shy 和眼睛 shut，没有眉毛。
     - 没有手持道具。手里的火光、月光、魔法用 `sparkle` 表现：`steady: true` 让光一直在，`halo` 加一圈柔光，`size` 放大，`at` 写角色名时光在身体中部、双手捧着的位置（见 `director.js` 开头）。
     - `look` 只让头轻轻转一下，看不太出来。要表现"抬头看""望向远处"，靠镜头和画面里有被看的东西。
     - 默认大小 0.64；孩子写小一点（约 0.56），远处的人更小。
5. **镜头要让人看懂。** 写镜头时照这几条：
   - 谁说话，谁就在画面里；两人对话时两人同框。
   - 一场里最重要的那个画面（关键动作、关键效果）在镜头中间，够大、够亮，停够久。
   - 伸手够的、指着的、看着的东西也在同一个画面里。
   - 最后一个画面里的人是完整的，不被画面边缘切掉，也不被别人挡住。
   - 从一处游到或走到另一处至少给 1.5 秒，不要像瞬移。
   - 手里拿着的东西和光放在手的高度（胸口前、下巴以下），不要盖到脸上；前景的雪、雨、花瓣不要落在眼睛上。
   - 人站的地方要合理：在水里的人前面有一层浪挡住下半身；道具不要摆在人身后把人挡住，也不要被人挡住。
   - 地点里的高墙、栏杆只占画面下半部分；有天空的效果（烟花、月亮、流星）时镜头要拉到看得见天空。
   然后看静帧：`node tools/stills.mjs story:<id> paper <名字> <秒> <秒> ...`，每场看两帧（`shots/<名字>-<秒>.jpg`），不对就改。
6. **配旁白。** 有 `ZENMUX_API_KEY` 时用 GenAI 配音：在剧本的 `voices` 里给旁白和每个说话的角色配一个 ZenMux 声音（例如 `narrator: { zen: 'Achernar' }`、`mer: { zen: 'Aoede' }`，可加一句英文 `style` 说明嗓音），然后 `node tools/zenvoice.mjs <id> --check`。它生成 `out/<id>-voice.wav`、记下每句的真实时长，并让听音模型核对有没有念错字（他/她、同音字的差别不算错）。同一个角色在不同片子里用同一个声音。没有 Key 时才用 `node tools/voice.mjs <id>`（系统自带语音，偏电子音）。两种都会报 overlap：把后面那句的时间往后挪，或把这句提前。
7. **出片。** `node tools/film.mjs story:<id> <画风>` 生成 `out/<id>-<画风>.mp4`，有旁白文件时会自动合进去。竖屏加 `--ratio 9:16`，输出 `out/<id>-<画风>-tall.mp4`。
8. **交付时说清楚：** 片子路径和时长；哪些素材是这次新做的；自己看过哪些帧；还有什么地方不满意。没有亲耳听过旁白要直说。

## 二、展示页

- http://localhost:5183/workbench.html ：故事、角色、地点、元素、画风、成片六个页签。它只用来看，不在上面挑选或填写。
- 点开任何一张卡片有"复制名字"；故事卡片里有一句可以直接贴给编程助手的话。右上角"安装 Skill"讲怎么装这个 Skill。
- 页面顶上一排画风按钮会把全部素材换成那种画风。这些图由 `node tools/catalog.mjs --all-styles` 生成（约一刻钟，放在 `public/catalog/<画风>/`）；不带参数时只画彩纸。
- 新做的素材要重新生成目录才会出现：`node tools/catalog.mjs`，或点页面底部的"刷新目录"。做了新素材后，其他画风的图要再跑一次 `--all-styles` 才会更新。
- 故事卡片的封面写在故事文件的 `cover` 里：`{ "film": "<成片 id>", "t": 秒 }` 取成片里的一帧，或 `{ "scene": { place, camera, cast, beats }, "t": 秒 }` 摆一场戏（写法和剧本里的一场相同）。用 `node tools/covershot.mjs <故事 id>` 看效果（`shots/cover-<id>.jpg`）。做完一支新片后，把它的封面换成片子里最好看的一帧。

## 三、给素材库添东西

**新角色和新元素都用图像模型做**，再还原成形状和颜色：
- 角色：`character-gen.md`。Codex 画三张图，`node tools/import-character.mjs` 切开、装好；要和原画一模一样时用它第五节的整图做法。
- 地点：`place-gen.md`。Codex 画一张道具表，`node tools/import-elements.mjs` 切成元素，再写地点数据。

下面这张表是用代码手画的老办法，只在改旧素材时用。


完整规范在 `universe/GUIDE.md`，这里只列入口。

| 要加什么 | 放在哪 | 照着谁做 | 怎么检查 |
|---|---|---|---|
| 角色 | `tools/paper/cast/<id>.mjs` | `cast/prince.mjs` | `node tools/sheet.mjs <id>` |
| 地点 | `tools/paper/sets/<id>.mjs` | `sets/seabed-garden.mjs` | `node tools/setshot.mjs <id>` |
| 元素 | `tools/paper/elements/<主题>.mjs` | `elements/sea.mjs` | `node tools/elements.mjs <主题>` |
| 画风 | `tools/paper/styles/<id>.mjs` | `styles/paper.mjs`（契约在文件头） | `node tools/sheet.mjs mermaid --style <id>` |
| 故事规划 | `universe/stories/<id>.json` | `stories/little-mermaid.json` | 展示页的故事页 |

完整的成片例子：`universe/films/little-mermaid.mjs`（六场）、`universe/films/ugly-duckling.mjs`（五场，情节稿和修改记录在同名的 `.plot.md`、`.notes.md` 里）。

硬性要求：
- 角色是"一家人"的长相：头占身高一半，脸宽，眼睛大而低，用 `cast.mjs` 的 `face()` 画脸；零件用统一的名字，动作库才通用。
- 造型原创，不撞已有作品的招牌造型和配色。
- 每做完一样，必须打开生成的图片自己看，至少改两轮。

## 四、别做的事

- 不用视频模型，不下载图片。图像模型只用来做角色和元素（`character-gen.md`、`place-gen.md`）。
- 不同时跑多个渲染。
- 不在没看过画面的情况下说"做好了"。
- 不改 `universe/GUIDE.md` 里列为公共的文件，除非任务就是改它们。
