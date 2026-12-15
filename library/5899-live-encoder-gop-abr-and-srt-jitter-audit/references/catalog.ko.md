---
summary: "OBS·FFmpeg·GStreamer·SRT 라이브 송출 인코더 설정과 ABR/HLS 래더의 폐쇄형 GOP 키프레임 정렬, SRT 지연 버퍼(>=4x RTT) 및 MTU, 업링크 비트레이트 초과, 오디오 샘플레이트 드리프트를 감사합니다."
use-when: "라이브 인코더 CLI 옵션, SRT 인제스트 설정 또는 멀티 비트레이트 HLS/DASH 프로파일을 검수할 때 사용하세요."
not-for: "멀티 리전 CDN 장애 조치 아키텍처, SCTE-35 광고 삽입 오리진 구성, 녹음본 팟캐스트 라우드니스 마스터링에는 맞지 않습니다."
sample-prompts:
  - "1080p60+720p30 ABR에 -g 150, hls_time 2, 45ms RTT 링크에 srt://ingest.example:9000?latency=80, 8Mbps 업링크 초과 및 44.1k/48k 혼용 구성을 감사해 줘"
  - "FFmpeg x264 폐쇄형 GOP 키프레임 정렬과 SRT pkt_size/버퍼 설정 점검 항목을 정리해 줘"
---

# Live Broadcast Encoder GOP, ABR, and SRT Jitter Audit (KO catalog metadata)
