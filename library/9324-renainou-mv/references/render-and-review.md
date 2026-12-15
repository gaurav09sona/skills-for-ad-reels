# 审片、Studio 与导出

## 核对镜头与字幕

1. 从用户给的帧号 / 时间定位 `RenaiNouFull` 的 Act、条件分支和图层，再对照本地音频与 `public/data/local/` 词轴。以实际镜头和道具为依据放置笑点，深情或间奏段保留原本的情绪节奏。
2. `remotion still RenaiNouFull <路径> --frame=<帧号>` 可用于定位。对瞬时动效，抽入口、可读平台、动画最大缩放、退场及下一镜；卡点或阅读时长用带声短片验证。手书缩略图用小尺寸检视脸部和标题。
3. 用小样和拼图做交接，记录帧号、可见问题与修后证据。整片通看用播放器或 Studio，机器审片优先抽低分静帧或按症状切短片。上下文只带必要画面和结论。

已复现案例：第 1977 帧附近的拟声词只停留 22 帧，延长该条并验证 1977、2030、2065 的出现与退场。第 3060 帧附近的螃蟹叠加场景放大后越界，位置需从裁切区移到安全区，并抽看 3060、3228、3312。坐标和帧号以现行源码为准。

## Studio Props 和可选音效

- `RenaiNouEditorPropsSchema` 仅暴露 `enableSfx`、`sfxVolume`、`showZhSubtitles`。完整分析数据由 `calculateMetadata` 加载。右栏缺表单时查目标 `Composition` 的 `schema`，有表单但保存失败时查当前版本的 Studio 源码改写条件。本仓库使用 `defaultProps={DEFAULT_EDITOR_PROPS}`，交互预览和保存到源码是两件事。
- 拟音是独立本地 WAV，默认关闭，开启后再应用音量倍率。轨道出现但波形不显眼时，检查 WAV 的实际瞬态、时间轴缩放和混音后电平，用约 00:12 或 03:04.8 的短段试听开关差异。原片的正式导出沿用关闭，调整音轨需有相应的用户需求。
- Remotion 4.0.440 会提示当前锁定的 Zod 3 与推荐的 Zod 4 版本不一致。现有正片及封面可渲染；排查 Props 或升级依赖时，分别验证 Studio 表单、JSON 校验和渲染。
- 命令行默认使用源码默认值，需要复现 Studio 的非默认选项时，明确传入并记录渲染 Props。

## 导出与核验

1. 检查工作树、本地媒体、目标合成和可用磁盘。Studio 正在审看时用单帧或指定短段。可先用 `--frames=8700-9299` 跑 10 秒高潮验证画质、音轨和性能，再依用户批准启动全片。
2. Windows 从仓库根目录运行，已装本机 Chrome 时可用以下命令。成片配置默认允许覆盖，执行前确认文件名可用。用户要求实时进度时，可显示日志中 `Rendered` / `Encoded` 的已处理帧数、总帧数和 ETA；持续监控至完成。

   ```powershell
   $chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
   npx remotion render RenaiNouFull out/renainou-1440p60.mp4 --scale=1.3333333333333333 --concurrency=2 "--browser-executable=$chrome"
   ```

3. 1440p60 是本片已验证的交付规格，4K60 可用 `--scale=2`。放大输出适合文字与矢量图，原画像素细节由原素材决定。现有镜头、节拍曲线与歌词固定按 60 fps 取样，升帧需要验证并重适配时间轴。
4. 确认渲染进程成功退出。用 `ffprobe` 查分辨率、帧率、帧数、时长及音轨，并对成片抽查标题、主歌、高潮与片尾。全片解码可用 `ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames <成片>`。交接记录注明输出路径、实际规格和验证范围。
