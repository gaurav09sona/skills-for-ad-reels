# 对白字幕、转写和时间轴

用于新增/重做字幕、查错字或调整剪辑后的字幕同步。沿用已确认的字体、位置和译法，只修改本次需求涉及的部分。

## 先复用已有转写

先查原片独立字幕、节目逐字稿和已有工程字幕，逐句对照实际音频。原字幕是校对依据，不能直接假定它对应当前剪辑版本。

HyperFrames 已有本地 `transcribe`、词时间戳和 SRT/VTT 导出。使用当前安装版本的 HyperFrames 技能所规定的 CLI 入口，先看该版本帮助，再在独立素材工作目录转写；将每次生成的 `assets/transcript.json` 保存成独立版本，避免后续转写覆盖。本机当前入口示例（`/当前HyperFrames技能目录/`替换为当前已安装技能的绝对目录）：

```bash
node /当前HyperFrames技能目录/scripts/plugin-cli.mjs transcribe source.mp4 --model small --language zh --json
node /当前HyperFrames技能目录/scripts/plugin-cli.mjs transcribe source.mp4 --model small --language zh --to srt
```

实际执行遵守当前 HyperFrames 技能的 CLI 入口；其他宿主使用其当前入口，不额外安装另一个版本。英文素材选相应英文模型；中文明确多语言模型与 `zh`，避免英文模型把原话转成英文。OpenMotion 项目优先沿用已有素材转写或字幕流程，外部产物经项目工具导入。

长采访、批量素材、需要固定模型与 VAD 参数时，才比较 Faster-Whisper 等已有转写后端。对同一段真实素材比较错字、漏词、断句、时间戳和耗时，再决定是否增加依赖；不照搬其他显卡的速度结论。官方参考：[Faster-Whisper 的词时间戳与 VAD](https://github.com/SYSTRAN/faster-whisper#usage)。

## 校对原话与翻译

保存原始转写；将校对原话、显示译文分开记录。显示层只包含对白及必要翻译。逐句检查人物名、数字、否定词、对象和限定条件，尤其是高潮钩子、问答打断与最后一句。静音尾部的“谢谢观看”等幻觉、重复行回听后删除。

中文可能整句才有一个时间段。按语义/停顿拆成短句，估算的分段标作 `estimated_phrase`；经听审校准后才标 `reviewed_phrase`。不能把按字数均分的结果当作真实词级对齐。保留段级时间、原话和翻译，有疑问回到原音，不靠缩写或改译硬塞。

## 从源时间映射到成片时间

每段剪辑保留 `source_id/source_in/source_out/timeline_start/duration`。对于正常速度片段，字幕时间映射为：

`timeline_time = timeline_start + source_time - source_in`

变速片段按实际速度换算，并检查引擎导出的时间轴。与切点相交的字幕先回到完整语句决定补镜头或断句，不机械截掉首尾词。

开场复制高潮时，把对应字幕复制成新的 cue，使用新的唯一 ID，重新映射片头时间；原结尾字幕继续保留。同一句多次出现按片段位置绑定，不能仅靠文字查找而误配到第一次。来源时间与成片时间分开保存；最终导入字幕、画面、对白和音效使用同一条成片时间轴。

## 规范化与机器校验

`scripts/prepare_captions.py` 使用标准库，接受已映射到**成片时间**的规范 JSON 或 SRT，检查有序、不重叠、有限正时长、成片边界和 SRT 毫秒量化。它不猜测转写厂商 JSON：先按实际字段转换为下面的明确格式。`text` 是实际显示文本，可含一行必要翻译；来源与校对内容可放可选字段。

```json
{
  "schema_version": 1,
  "timebase": "timeline",
  "duration": 8,
  "cues": [
    {"id": "hook-1", "start": 0.12, "end": 2.5, "text": "再也赢不回来了。",
     "source_id": "hearing", "source_start": 120.2, "source_end": 122.58,
     "original_text": "再也赢不回来了。", "alignment": "reviewed_phrase"},
    {"id": "ending-1", "start": 5.0, "end": 7.38, "text": "再也赢不回来了。",
     "source_id": "hearing", "source_start": 120.2, "source_end": 122.58}
  ]
}
```

示例源时间仅展示复制映射格式，不代表案例原片的真实时间码。每个 cue 必填 `start/end/text`，`id` 省略时顺序生成；可选来源字段 `source_id/source_start/source_end` 成组使用；另可留 `original_text/translation_text/alignment`。时刻单位都是秒。双语文本放同一 cue 的不同显示行，避免两个时间重叠的 cue。

```bash
python3 scripts/prepare_captions.py /工作目录/captions-final.json \
  --format json --duration 8 --out /工作目录/字幕_V1.1

python3 scripts/prepare_captions.py /工作目录/captions-final.srt \
  --format srt --duration 8 --out /工作目录/字幕校验_V1.1
```

输出目录须不存在，且位于素材/交付工作目录；不向宿主管理工程直接写入。输出 `captions.json/captions.srt/caption-review.json`。退出码 `0` 表示结构与时间检查通过，`2` 表示输入/范围/路径问题；失败先修正输入再换新目录运行。超过两行或显示少于0.5秒只提示阅读复查，不擅自删字、改时刻。JSON 来源元数据保留在规范 JSON 中，SRT 只含成片显示文字与毫秒时间；不要用 SRT 回导丢掉来源记录。

## 画面与交付验收

先抽看全片接触表，确认原片是否已有烧录字幕。能用干净源就换干净源；保留烧录字幕时决定是否另加必要翻译，避免两套同义字幕重叠。遮盖或裁切按实际画面检查人物和动作。

在最终手机画幅看实际字体宽度、换行、对比度和平台按钮遮挡，不用固定字数代替排版检查。文字遵守所用引擎的标题安全区，并检查嘴部与关键动作。HyperFrames 使用单独 captions 轨，保持 cue ID 稳定；退出后彻底隐藏，跳播/重播不会残留旧字。

重点播放片头钩子、跨素材切点、原高潮和末句：核对同句两处都同步、切换不抢字、结尾无悬空字幕。机器报告只证明结构和时间范围，原话准确、翻译、唇音同步、手机可读性仍分别记录真实复查状态。交付规范 JSON、SRT、来源映射和字幕复查记录。
