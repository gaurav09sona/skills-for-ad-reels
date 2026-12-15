---
name: viral-gta6-shorts-autopilot
description: Resolve Lumvrix™ (v4.5.0, HRL International Pvt. Ltd.) — Live YouTube Multi-Agent Clipper + 1:1 Flow-Matched Voice Clone ("This is HRL") + Long-Form Deep Dive Studio (uses user's installed Claude Code, Codex, Antigravity `agy`, or Gemini CLI tokens + 137-channel Tri-Stage ML algorithm to mine N videos, stream live edits on the 60fps canvas, pause/change mid-run, and save MP4s directly to local disk) + HRL Executive Light Theme Studio + DaVinci Resolve V1/A1 Timeline + 14-Tool AI Bridge MCP (`resolve-lumvrix`).
---

# Resolve Lumvrix™ — v4.5.0 (HRL International Pvt. Ltd. · 1:1 Voice Clone "This is HRL" + Long-Form Deep Dive + Multi-Agent Clipper + AI Bridge MCP)

Run this autonomous pipeline daily at **6:00 PM (`Asia/Kolkata`)** without human intervention, launch the **Resolve Lumvrix™** Clideo-easy 60fps browser editor via `.venv/bin/python scripts/harness.py`, or control the live timeline directly from any MCP client via `scripts/mcp_bridge.py` (`resolve-lumvrix`). Proprietary software of **HRL International Pvt. Ltd.** (`© 2026 HRL International Pvt. Ltd. All Rights Reserved`). Every Short is mined, edited, scored, and scheduled using the **Resolve Lumvrix™ v4.1.0 Engine** trained on **2,193 Shorts across 137 channels** + **139 paired within-channel multimodal MP4s across 37 channels** + **18 Gold-Standard viral MP4s** + **475 long-form benchmarks**.

## Working Environment
- **Runtime directory:** `$HOME/.gemini/antigravity/scratch/shorts-clipper`
- **Python venv:** `$HOME/.gemini/antigravity/scratch/shorts-clipper/.venv/bin/python`
- **FFmpeg (`libass` + `h264_videotoolbox`):** `$HOME/.gemini/antigravity/bin/ffmpeg`
- **FFprobe:** `/opt/homebrew/bin/ffprobe`
- **Video & Mining Engine (v4.1.0):** `$HOME/.gemini/antigravity/scratch/shorts-clipper/clip.py`
- **Resolve Lumvrix™ Studio + AI Bridge MCP (v4.1.0):** `$HOME/.gemini/antigravity/scratch/shorts-clipper/harness.py` + `mcp_bridge.py` + `harness/index.html` + `harness/assets/rl.png` (two-way live sync via `harness_state.json`)
- **Dual-Stage ML Scorer (v4.0):** `$HOME/.gemini/antigravity/scratch/shorts-clipper/viral_algorithm.py` + `models/viral_model_v4.json`
- **Uploader / Radar / Audit / Drive Archiver:** `$HOME/.gemini/antigravity/scratch/shorts-clipper/youtube_upload.py`
- **Local Output Dir:** `$HOME/.gemini/antigravity/scratch/shorts-clipper/output`
- **Target YouTube Channel:** `HRL SPEED! GTA6` (`@hrlspeedgta6`)
- **Target Google Drive Folder:** `HRL_GTA6_Shorts` (via authenticated `gdrive` CLI)

## Hard Limits & v4.0.6 Multimodal Viral Rules (MANDATORY)
1. **Daily Upload Cap (Hard Max 10/day · Mandatory 5-Video Mix Spaced Across US Prime):**
   - Run `youtube_upload.py status` before clipping/uploading. Never exceed **10 YouTube uploads per calendar day (`Asia/Kolkata`)**.
   - **Daily 5-Video Program Distribution (MANDATORY):**
     1. **Video 1 (Did You Know #1):** Built via `clip.py og-dyk` narrated by 1:1 Fireship clone (`27.0–33.5s` Goldilocks sweet spot).
     2. **Video 2 (Viral Music #1):** Pure high-energy gameplay/streamer spectacle with rotating zero-strike YT BGM (`--bgm auto`).
     3. **Video 3 (Streamer Roast):** Streamer rage, fail, or comedy breakdown (IShowSpeed / Kai Cenat / CaseOh roast/spectacle, `--hook "... ROASTS ..."` or `--hook "... FAILS ..."`).
     4. **Video 4 (Did You Know #2):** Second distinct fact pack via `clip.py og-dyk` (e.g. `first_person_glitch` or `red_car_trackers`).
     5. **Video 5 (Viral Music #2):** High-speed stunt/chase/escape Short with distinct rotated YT BGM.
   - **NEVER burst-upload public Shorts (<90m apart).** Always pass `--schedule-prime --strict-v4 --auto-comment` so YouTube `publishAt` drops each Short **120+ minutes apart across the 5 US Prime slots (`17:00`, `19:00`, `21:00`, `23:00`, `01:00 UTC`)**.
   - Stop immediately at `10/day` or on `uploadLimitExceeded` / `quotaExceeded`, then run Drive archive + Mac cleanup.
2. **Sequential Numbering (Never Reset):**
   - Always call `next_short_number(Path("output"))` from `clip.py`.
3. **Rule A — Zero AV Drift + Rotating Strike-Free YouTube Viral BGM (`--bgm auto`) + Creator/NPC Voice Clarity + `-18 LUFS`:**
   - Zero PTS (`setpts=PTS-STARTPTS`, `asetpts=PTS-STARTPTS,aresample=48000:async=1:first_pts=0`), enhance creator & in-game character dialogue (`equalizer=f=2400:g=2.8` + `acompressor=threshold=-24dB:ratio=3.2:makeup=3.0dB`), automatically harvest & rotate verified zero-copyright-strike viral YouTube tracks (`@NoCopyrightSounds`, `@WhiteBatAudio`, `@AudioLibraryPlus`, `@BreakingCopyright`, `@StreamBeats` via `clip.py bgm-sync` / `--bgm auto`, sliced at peak beat drop, never repeating across consecutive videos via `bgm/bgm_state.json`) with vocal-pocket EQ (`-7dB @ 1.55kHz`) and `10:1` speech-band `sidechaincompress` ducking (`voice_to_bgm_snr_db >= 5.5dB`), master to `-18 LUFS`, and assert `ffprobe` `start_time == 0.000000`.
4. **Rule B — Zero-Gap Flush Split-Screen (`1440x2560` @ 60fps default) + Anti-Blur 2K + Climax Cold-Open:**
   - **PERMANENT ZERO-GAP INVARIANT:** **NEVER** add a blank black divider bar between facecam and gameplay! Facecam and gameplay MUST meet flush edge-to-edge (`816px + 1744px = 2560px` @ 2K; `612px + 1308px = 1920px` @ 1080p) with `detect_top_black_bar` trimming any source OBS/letterbox bars automatically.
   - Default `--layout aaron --quality 2k`: downloads up to **4K (`2160p`)** VODs, applies `deblock + hqdn3d + single-pass lanczos+accurate_rnd+full_chroma_int + AMD CAS + luma unsharp`, encodes with **`libx264` High Profile CRF 13 BT.709 (`aq-mode=3:deblock=-1,-1:psy-rd=1.0,0.15`, maxrate 45M)** to force YouTube's VP9/AV1 tier, and splices cold-opens losslessly (`CRF 8`).
   - Always pass **`--cold-open 2.6 --cold-open-sfx --trim-dead-air --zoom-peaks`** so `opening_1_5s_rms_ratio >= 1.10x`, `brightness_t0 >= 0.34`, and leading/trailing dead air `<= 0.25s`.
   - Target **24–34s** loop pacing (viral median `32.0s` vs flop `45.4s`). Avoid choppy over-editing (`cuts_per_10s <= 3.5`).
5. **Rule C — 5 Built-In Pro Motion Caption Styles (`clip.py captions`) Over Flush Seam + Animated Viral Shine Hook:**
   - Run `clip.py captions` to inspect the JSON catalog and pick the ideal `--caption-style` automatically (zero DaVinci Resolve / Premiere / CapCut needed; centered to `±1px` directly across the flush `y=816` seam with zero black bar):
     - `hormozi` (default): Bold Italic Impact karaoke (`#FFE500` active pop, crisp `5px` outline + drop shadow) — fast gaming reactions / streamer hype.
     - `shine`: Tight `Helvetica Neue Bold` (`#5EFF24` default, `--caption-color green|blue|cream|gold|pink|white`) with 3 parallel `-28°` diagonal light sweeps + 3-layer pulsing bloom + invisible-edge glyph shadow — creator hooks & breakdowns.
     - `stopmotion`: `Baskerville Bold Italic` warm cream (`#F4EDD2`) with 15fps circular morphological erode-dilate dissolve + soft glyph shadow — storytelling, commentary, cinematic lore.
     - `flicker`: Tight `Helvetica Neue Bold` crisp white (`#FFFFFF`) with exact neon-tube spline opacity flicker (`0→50→25→75→50→100%`) + soft glyph shadow — leaks, suspense, dramatic reveals.
     - `inverted`: 4:4:4 RGB `negate + color-corrected eq + maskedmerge` over live full-bleed gameplay (zero white edge artifacts) — aesthetic trailers & gameplay showcases.
   - Pass `--hook "<CLEAN 18-42 CHAR TITLE>"` (`--hook-theme blue|vice|gold`) for the 60fps Animated Viral Shine Text overlay (zero boxy borders).
   - **Clean Packaging:** Title **18–42 chars**, **0 `#shorts`**, **0 emojis**, **empty description (`""`)**, **0 tags (`""`)**.
6. **Rule D — Safe Archive Order (Drive FIRST, Delete Mac SECOND):**
   - Purge all intermediates immediately; run `youtube_upload.py archive --all` after uploading to verify exact remote byte size in `HRL_GTA6_Shorts` before deleting local `.mp4` files.

## Daily 6:00 PM Autonomous Execution Steps
1. **Analytics + v4.0 Dual-Stage Audit:**
   - Run `youtube_upload.py analytics` and `youtube_upload.py audit` (and `viral_algorithm.py import-studio` if a fresh Studio CSV exists).
2. **Check Daily Cap:**
   - Run `youtube_upload.py status`. If `remaining_today == 0`, archive leftover local `.mp4` files and exit cleanly.
3. **Multi-Tier Discovery Radar + VOD Moment Mining:**
   - Run `youtube_upload.py radar --preset streamers` (plus `--preset gta_transformative` for hot GTA 6 detail topics).
   - Use `clip.py mine <source> --dur 30 --top 5` to rank top 24–34s candidate windows on v4.0's inside-the-video signals, and visually verify the creator's facecam box on a 1080p frame.
4. **Render & Dual-Stage Gate (`clip.py` + `viral_algorithm.py`):**
   - Execute the daily 5-video content mix:
     - **2x "Did You Know?" (`clip.py og-dyk`):** Narrated by the 1:1 Fireship F5-TTS clone voice, locked to the `27.0–33.5s` Goldilocks sweet spot with rotating strike-free YT BGM.
     - **2x Viral Music Edits (`clip.py render`):** Aaron layout, 2K 60fps, rotating viral Phonk/Trap/Synthwave BGM (`--bgm auto`), cold open (`--cold-open 2.6 --cold-open-sfx`).
     - **1x Streamer Roast Edit (`clip.py render`):** Top clip roasting a GTA streamer (e.g. Speed / Kai Cenat / CaseOh / Jynxzi crash or rage), zoom peaks (`--zoom-peaks`), punchy roast hook.
   - Confirm every `.mp4` passes Dual-Stage v4.8 (`viral_score_v4 >= 70`, `VIRAL_READY`, active sidechained rotating YT BGM + audible voice).
5. **Schedule in US Prime (`youtube_upload.py upload`):**
   - Upload each Short with `--title "<CLEAN 18-42 CHAR TITLE>" --schedule-prime --strict-v4 --auto-comment --category 20 --max-daily 10`.
6. **Weekly Sunday High-RPM 8:05+ Long-Form Compilation (`14–30 min` ideal):**
   - On Sundays (`remaining_today >= 1`), consult `viral_algorithm.py longform-blueprint`, build an **8:05+ (`>=485s`, ideally 14–20m)** ranked `1920x1080@60fps` compilation via `clip.py compile`, and schedule in US Prime with a `1280x720` thumbnail + clickable chapters.
7. **Archive to Google Drive & Clean Mac Disk Space:**
   - Run `youtube_upload.py archive --all` to byte-verify in `HRL_GTA6_Shorts` and delete local copies (`0 MB` left locally).
8. **Report:** Output a compact summary table with YouTube URLs, scheduled US Prime `publishAt` slots, v4.0 Dual-Stage scores (Model A + Model B RankNet), opening energy ratios, Drive links, daily cap usage (`X/10`), and Mac space freed.
