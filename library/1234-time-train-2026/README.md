# 2026 时光列车

[下载时光列车 .motion](https://github.com/adunext/3d-motion-video/releases/download/time-train-v1.0.0/time-train-2026.motion) · [观看 13.5 秒换片示例](https://github.com/adunext/3d-motion-video/releases/download/time-train-v1.0.0/time-train-preview.mp4)

准备十二个月的照片和视频。列车出站后，影像会跟着车厢移动，在相册、相机和胶片里出现。十二张照片最后围成一个时钟。通用版长 88.5 秒，横屏 1920 × 1080，60 fps，不含下载尾卡。

## 在阿杜导演里换片

导入下载的 .motion，按月份替换视频、照片和站名。可以先试七月。替换 video7 和 image7 后，拖到第 45 秒检查相机上的画面，再到第 79 秒检查时钟左下方的 07 号照片。

默认保留合成音乐和音效，视频素材静音。需要旁白时，可按 src/src/speaking.js 里的 43 个时间段准备整条录音。改字不会自动配音或重新生成口型。

## 请 AI 助手在本地操作

把模板、[prepare.py](prepare.py) 和本地素材目录交给能够读写文件并运行 Python 的助手。可以直接说下面这句话。

> 读取时光列车包中的 SKILL.md，在本机按拍摄月份挑选照片与视频。保留原片，把副本转为下面约定的格式，改写站名和字幕，使用 prepare.py 生成新的 .motion 工程。没有素材的月份保留图卡并告诉我。不要上传我的素材。

脚本使用 Python 3.9 或更新版本的标准库。素材文件夹可按需放入以下内容。

| 文件 | 用途 |
| --- | --- |
| 01.jpg 至 12.jpg | 对应月份和年末时钟。建议转为正向 sRGB JPEG。 |
| 01.mp4 至 12.mp4 | H.264、yuv420p。首月约 9 秒，其他月份约 6 到 8 秒。保留原比例，短片会停在最后一帧。 |
| voice.wav | 可选。88.5 秒的 PCM WAV。 |
| copy.json | 可选。只填写要改的文字字段，示例见下方。 |

```json
{"text4":"我们的一年","text11":"夏天的海","text22":"下一站，2027","text23":"一起出发"}
```

text5 至 text16 按顺序对应一至十二月。text24 是用半角竖线分隔的 43 个分句。其他字段见包中的 params.schema.json。

```sh
python3 prepare.py time-train-2026.motion ./素材 ./我的时光列车.motion
```

输出文件必须是新文件。脚本校验本版模板的 SHA-256，不联网，不转码，不改动素材。用阿杜导演打开生成的工程预览和导出。已在 macOS 与阿杜导演 Motion 引擎 2.5.13 上验证七月照片、视频和站名的替换。纯聊天助手可以帮你写文案和选片清单，不能直接操作本机文件。

## 源码与许可

.motion 是带源码的 ZIP。解压副本后查看 src/composition.html 和 src/src/ 下的 Three.js 场景。guide.json 包含换片说明。该实现使用阿杜导演原生合成接口。模板源码、换片脚本、月历图卡和合成音轨采用 Apache-2.0。Three.js 采用 MIT，见包内 src/vendor/three.LICENSE。预览中的家庭剪影只用于展示换片效果，保留全部权利。可编辑素材槽只含月历示例。

本版模板 SHA-256 为 `91a173e6e75157e13d7cf4b4bde27da93d64dc2c2cab8a30d1e31b19a0d85a4a`。
