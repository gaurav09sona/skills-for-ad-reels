---
name: live-encoder-gop-abr-and-srt-jitter-audit
description: Audit OBS, FFmpeg, GStreamer, and SRT live broadcast encoding pipelines and ABR/HLS ladders for closed-GOP keyframe alignment, SRT latency buffer sizing, uplink bitrate spikes, and audio sample-rate timestamp drift. Use when reviewing live encoder CLI flags, streaming ingest configs, or multi-bitrate HLS/DASH profiles. Not for multi-region CDN failover architecture, SCTE-35 ad-splice origin orchestration, or post-recorded podcast loudness mastering.
metadata:
  tier: open
  level: L3
  domain: broadcast-livestream
  install: optional
  keywords: [ffmpeg, obs, gstreamer, srt, hls, abr, gop, keyframe, latency, audio-drift]
  output-license: "the user's own encoder configs and streaming pipelines; the skill adds no third-party content"
  verified-runtimes: [codex-cli]
---

# Live Broadcast Encoder GOP, ABR, and SRT Jitter Audit

Live broadcast pipelines drop frames, stall ABR variant switching, or suffer audio-video drift when GOP intervals misalign with HLS/DASH segment boundaries, SRT jitter buffers undershoot WAN round-trip time, VBR/CBR peaks saturate uplink bandwidth, or mixed sample rates are muxed without resampling. Inspect every encoder flag, transport URL, bitrate ceiling, and audio graph strictly from supplied artifacts.

## Steps

1. **Audit closed-GOP and ABR keyframe alignment.**
   - Check segment duration (`-hls_time`, `-seg_duration`, `keyint_min`) against every variant framerate (`-r` / `fps`): require `-g` equal to exact `fps * segment_seconds` (for example `2s` at `60 fps` = `120` frames; `2s` at `30 fps` = `60` frames), or aligned `-force_key_frames "expr:gte(t,n_forced*2)"`.
   - Flag mismatched `-g` (such as `-g 150` on `60`/`30 fps` `2s` segments), unset `-sc_threshold 0` (scene-cut insertion breaking IDR cadence), and open-GOP B-frame cross-references (`open-gop=1` or missing `-flags +cgop` / `scenecut=0:open-gop=0`), which break seamless ABR switching.
2. **Audit SRT latency, MTU/packet sizing, and caller/listener handshake.**
   - Verify SRT `latency` (in ms) against measured WAN RTT: require `latency >= 4 * RTT` (for example, `>= 180 ms` on a `45 ms` RTT link) to absorb ARQ retransmissions; flag `latency` values under `4x RTT` (especially `< 2x RTT`) as severe packet-drop risk.
   - Check SRT `pkt_size=1316` (7 x 188-byte MPEG-TS packets) explicitly aligned to the `<= 1456`-byte path MTU ceiling (`1500` minus IP/UDP headers; always state both `pkt_size=1316` and the `1456`-byte MTU bound), `transtype=live`, `tlpktdrop=1`, and matched caller/listener `mode`, `passphrase`, and `pbkeylen`.
3. **Audit uplink bitrate headroom and VBV/CBR ceiling spikes.**
   - Sum video `maxrate` (or `b:v` + VBV overshoot) plus audio bitrates across all pushed variants and compare against actual sustained uplink throughput.
   - Flag aggregate `maxrate` + audio + transport overhead exceeding safe uplink headroom (recommended `<= 75-80%` of link capacity) AND explicitly flag aggregate `bufsize` across all variants (`sum(bufsize)`) whenever it exceeds uplink bandwidth (`> uplink kbps`), even if individual `bufsize / maxrate` ratios sit inside `1-2x`; require constrained per-variant VBV (`-maxrate`, `-bufsize`, or `-nal-hrd cbr`) sized inside safe combined uplink headroom.
4. **Audit audio sample-rate normalization and A/V timestamp sync.**
   - Inspect all audio inputs (mic, capture card, NDI/SDI deck) for sample-rate mismatches (`44100 Hz` vs `48000 Hz`).
   - Flag mixed sample rates muxed without `-ar 48000` and async drift correction (`-af aresample=async=1:first_pts=0` or GStreamer `audiorate` / `audioresample`), and check PTS/DTS continuity (`-use_wallclock_as_timestamps 1` or consistent genlock/monotonic timestamps).

## Quarantine rules

- Never claim a live stream is broadcast-ready, zero-drop, or lip-sync accurate from config inspection alone.
- Whenever live ingest tests, SRT packet loss/retransmit stats, or ffprobe/player ABR switch checks were not executed in the observed artifacts, mark them explicitly with `NOT OBSERVED / NOT VERIFIED`.
- State only observed flags, bitrates, sample rates, RTT numbers, and URIs from the supplied artifacts.

## Output

Deliver strictly 4 numbered top-level sections starting literally with `1.`, `2.`, `3.`, and `4.` (do NOT use `#` or `##` Markdown headings like `## 1.`), in plain ASCII only, with NO 5th numbered section, NO unindented inner numbered lists inside sections 1-4 (use `-` bullets instead), NO trailing disposition heading, and NO concluding summary, verdict, or status line after section 4 (stop output immediately after the final quarantine/command item inside section 4):

1. Findings Summary Table (ASCII table covering Check, Observed Setting, Broadcast Impact, Severity, and Required Fix across GOP/ABR alignment, SRT latency/MTU, uplink bitrate headroom, and audio sync).
2. Corrected Encoder and ABR Ladder Flags (concrete FFmpeg/x264/HLS closed-GOP, exact `-g` / `-sc_threshold 0` / `-flags +cgop`, and constrained `maxrate`/`bufsize` commands).
3. SRT Transport and Audio Sync Fixes (corrected SRT URI parameters with `>= 4x RTT` latency and `pkt_size=1316`, plus `48000 Hz` `aresample=async=1` audio chain).
4. Verification Boundary and Unrun Checks (explicit `NOT OBSERVED / NOT VERIFIED` list of every unexecuted live ingest run, SRT stats check, and ABR/A-V sync measurement plus exact commands needed to verify).
