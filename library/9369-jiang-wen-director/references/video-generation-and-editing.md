# 即梦 CLI 生成视频与自动剪辑实现

Use this file for pipeline Phase 6 and Phase 7. These phases are optional and must ask the user before continuing.

## Hard Gate

After `docs/05_Seedance_Prompt_逐单元.md`, stop and ask:

```text
第 6 步需要接入即梦 CLI 批量生成视频吗？如果需要，请提供 CLI 命令格式、账号/环境是否已登录、输出目录和并发限制。
第 7 步需要我继续自动剪辑成片吗？如果需要，我会基于生成视频创建剪辑时间线、字幕、音频和 ffmpeg/剪辑命令。
```

Do not run video generation or editing unless the user explicitly confirms.

## Phase 6: 即梦 CLI 生成视频

Expected inputs:

- Jimeng/Dreamina CLI executable or command template;
- login/auth state if required;
- model name or provider preset;
- output directory;
- concurrency limit;
- whether to use start/end images, character refs, scene refs, and video grids;
- retry policy.

Create:

```text
videos/
├── jimeng_cli_config.md
├── manifest.json
├── seedance_commands.sh
├── logs/
└── raw_clips/
```

`videos/manifest.json` fields:

```json
{
  "project": "",
  "units": [
    {
      "unit_id": "U01",
      "duration": 15,
      "prompt_file": "docs/05_Seedance_Prompt_逐单元.md",
      "prompt": "",
      "start_image": "",
      "end_image": "",
      "character_refs": [],
      "scene_refs": [],
      "grid_ref": "",
      "output": "videos/raw_clips/U01.mp4",
      "status": "pending"
    }
  ]
}
```

Command-generation behavior:

- If the CLI syntax is known from the user, generate executable commands in `videos/seedance_commands.sh`.
- If CLI syntax is unknown, create placeholders and ask for the exact command format.
- Never invent secret flags, model ids, account tokens, or provider-specific syntax.
- Prefer one command per unit so failed units can be retried.

Quality checks after generation:

- file exists and duration is close to expected;
- vertical 9:16;
- no visible watermark/text unless accepted by user;
- character/scene continuity acceptable;
- major action matches the unit prompt.

## Phase 7: 自动剪辑

Implementation goal: convert generated unit clips into a finished vertical short-drama episode or trailer.

Preferred deterministic stack:

- `ffmpeg` for concat, trim, scale, pad, subtitles, audio mix, loudness normalization;
- optional Python/MoviePy only when timeline logic is complex;
- optional external editor CLI/XML only when the user provides the target tool format.

Create:

```text
edit/
├── edit_manifest.json
├── timeline.csv
├── subtitles.srt
├── music_cues.md
├── autocut_commands.sh
├── final_vertical.mp4
└── QC_report.md
```

`edit/edit_manifest.json` fields:

```json
{
  "project": "",
  "resolution": "1080x1920",
  "fps": 30,
  "clips": [
    {
      "unit_id": "U01",
      "src": "videos/raw_clips/U01.mp4",
      "in": 0,
      "out": 15,
      "order": 1,
      "transition": "cut",
      "subtitle": "",
      "sound": ""
    }
  ],
  "music": "",
  "voiceover": "",
  "output": "edit/final_vertical.mp4"
}
```

Default ffmpeg strategy:

1. Normalize each clip to 1080x1920, 30fps, yuv420p.
2. Trim to manifest in/out.
3. Concatenate in unit order.
4. Burn or mux subtitles depending on user preference.
5. Mix music/SFX/voiceover if provided.
6. Normalize loudness.
7. Export `edit/final_vertical.mp4`.

Do not overwrite raw clips. Put intermediate files in `edit/tmp/` if needed.

## User Questions Before Editing

Ask only what is necessary:

1. 是否需要自动剪辑？
2. 是否要字幕烧录到画面，还是单独导出 SRT？
3. 是否提供音乐/旁白/音效素材，还是先做无配乐粗剪？

If the user says "直接剪", use:

- 1080x1920;
- hard cuts;
- no music unless provided;
- subtitle-safe lower third;
- export MP4 plus SRT.
