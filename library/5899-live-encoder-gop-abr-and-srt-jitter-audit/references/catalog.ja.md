---
summary: "OBS・FFmpeg・GStreamer・SRTライブ配信エンコーダ設定およびABR/HLSラダーのクローズドGOPキーフレーム整合、SRT遅延バッファ(>=4x RTT)とMTU、上り帯域超過、音声サンプルレートずれを監査します。"
use-when: "ライブエンコーダCLIフラグ、SRTインジェスト設定、マルチビットレートHLS/DASHプロファイルをレビューするときに使います。"
not-for: "マルチリージョンCDNフェイルオーバー設計、SCTE-35広告挿入オリジン構成、収録済みポッドキャストのラウドネスマスタリングには向きません。"
sample-prompts:
  - "1080p60+720p30 ABRで-g 150とhls_time 2、RTT 45ms回線にsrt://ingest.example:9000?latency=80、8Mbps上り超過と44.1k/48k混在がある設定を監査して"
  - "FFmpegのx264クローズドGOP整合とSRT遅延バッファ・aresample補正ポイントを整理して"
---

# Live Broadcast Encoder GOP, ABR, and SRT Jitter Audit (JA catalog metadata)
