# 排障与已知限制

## muse2api（默认后端专有；换模型时跳过本节）

| 现象 | 处理 |
|---|---|
| `502 提示词未成功送达后端` | 多半账号周额度 100%。查 `GET /admin/accounts` 的 `quota.weekly_used_pct`；换号或等重置。 |
| 生成了另一个角色（发色/服装全变） | 首帧没生效。只用 JSON `reference_image`，并在提示词里写明外观（`--look`）。 |
| `模型未生成媒体，仅返回文本`（偶发） | 偶发波动，重试即可（`muse_client.video` 自动重试 3 次）。 |
| `模型未生成媒体，仅返回文本` 且提示**第一帧不是全身图 / 膝盖以下被裁掉** | **非偶发故障，盲目重试必败**。原因是上一段 10s 视频末尾（常在 `8.5s–9.0s` 附近）自动推镜跳切成半身特写，抽出的 `clip_XX_last.jpg` 与提示词 `Whole body including feet always fully in frame` 冲突。用 `scripts/trim_pushin.py` 逐帧检测推镜起点并提前 3 帧裁断（`chain_dance.py` 已默认内置自动调用）。 |
| `muse.ai 页面加载超时（未出现聊天输入框）` | 服务端浏览器卡死，重试无用，脚本会直接退出。重启服务器上的 muse2api 后重跑，已完成 clip 会复用。 |
| 沙箱中报 `MUSE2API_KEY not set` | 部分桌面客户端沙箱会将 `$HOME` 重定向到隔离目录，`muse_client.py` 已支持自动回退真实用户目录查找 `.env`，也可显式传入 `MUSE2API_ENV`。 |
| `/admin/accounts/{id}/test` 返回 ok=True | 会话有效；`quota.weekly_used_pct` 是当时抓取的值，迁移后的缓存可能是旧数。 |
| 导号 | 用户提供浏览器 Cookie 表格（制表符分隔，至少含 `hatch_sess` `hatch_gw` `hatch_vml` `hatch_native_auth_device`）时，解析成 `{name: value}` POST `/admin/accounts`，不要回显值；导完提醒用户删除含 Cookie 的文件。 |

## 舞蹈、链式推镜裁剪与接缝平滑

- **片尾推镜分级裁剪**（`scripts/trim_pushin.py`）：
  - **链式中间段**（`clip_01..clip_{N-1}`）：下一段强依赖末帧全身含脚，只要后半段连续帧出现脚底逼近底边（`ymax >= 98.1%`）或前景宽高突增（宽度 `> 1.24×` 或高度 `> 1.09×` 基线），立即回退 3 帧裁掉。
  - **收尾末段**（`clip_N`，传 `--final`）：后续不再续接，仅当「脚底贴死底边 `ymax >= 99.5%` **且** 前景宽度放大 `> 1.30×` 基线」同时满足才判定为真推镜，避免把角色正常向前迈步误裁。
- **接缝缓冲停顿消除**（`scripts/smooth_dance.py`）：模型生成的每段 10s 视频首尾自带轻微减速缓冲，硬拼会出现“慢→停→再动”的顿挫。`smooth_dance.py` 会自动对齐相邻段轻微尺度偏移，并仅对每个接缝前后的低运动帧做自适应提速，严禁对整段舞蹈做全局变速或倒放（ping-pong）。
- 视频模型的舞蹈没有稳定 BPM（实测与 120BPM 网格的偏差≈随机）。不要指望舞蹈本身踩点；用 `detect_tempo.py` 测出自然律动 BPM 与首拍相位后交给 `compose_song.py` 在固定节拍网格上编曲。
- 大幅动作（张翅、转圈）可能超出原视频画幅，被裁成直边；编舞提示里写 "keep wings and tail inside the frame" 可缓解。

## 抠像

- shader：`greenness = g - max(r,b)`，alpha = 1 - smoothstep(.10,.30)；暗绿保留部分 alpha 作为影子；去溢色把 g 拉回 max(r,b)。
- 半透明翅膀/白裙边缘偏绿时，适当提高 smoothstep 下限，或把 despill 系数从 .92 调到 1.0。

## 导出与沙箱离线回退

- `file://` 打开会因跨域无法把视频上传到 WebGL，必须经本地 HTTP。
- npm 的 playwright 版本与缓存浏览器 revision 不一致时会报 Executable doesn't exist；`render.mjs` 自动找 `~/Library/Caches/ms-playwright` 里任一 chromium，不要为此 `playwright install`。
- **受限沙箱离线回退（`scripts/render_offline.py`）**：在 macOS Seatbelt 等受限沙箱中，无头 Chromium 可能因 Mach 端口限制崩溃（`bootstrap_check_in ... Permission denied (1100)` / `SEGV`），且无网模式禁绑 `127.0.0.1` 回环端口并阻断 Google Fonts 外链。此时移除 `stage/index.html` 中的外链字体，直接运行 `python3 scripts/render_offline.py STAGE_DIR OUT.mp4 [--secs N] [--fps 30] [--size 1920x1080]`（依赖 `pillow`、`opencv-python`、`numpy`、`ffmpeg`），零浏览器、零网络逐帧导出 1080p 欧几里得表盘与灯光舞台成片。
- 音频峰值可能到 0 dB，`render.mjs` 与 `render_offline.py` 均已内置 `alimiter` 防削波。
