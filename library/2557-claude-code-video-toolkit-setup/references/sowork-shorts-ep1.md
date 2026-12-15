# sowork.ai AI行銷解碼 — EP.01 Production Notes (June 2026)

## Episode Details
- **Title:** 3步驟讓ChatGPT主動推薦你的品牌（免廣告費）
- **Duration:** 74.9s
- **Output:** 1080×1920 9:16 Shorts, ~1 MB
- **Voice:** zh-TW-HsiaoChenNeural, rate="+8%"
- **Script path:** /tmp/make_short_ep1.py (archived below)

## Content Strategy (Corrected in Session)

CJ corrected the topic approach twice before approving:

**❌ First attempt:** "選一個主題" — vague
**❌ Second attempt:** Data-backed news angles without actionable content
**✅ Final format:** Each episode teaches ONE skill the viewer can do themselves right now

### Approved Episode Format
```
Hook (5s) → 教你做 X (40s) → sowork.ai 幫你自動化 X (10s) → CTA
```

sowork.ai must appear as "makes this faster" not as an ad. The content must be genuinely useful standalone.

## Approved Topic Pipeline (EP.1–5)

| EP | Hook | Teachable Skill | sowork.ai Tie-in |
|----|------|----------------|-----------------|
| 1 | 你的品牌被ChatGPT記住了嗎？ | AI推薦優化3步驟 | 定位引擎追蹤品牌在AI眼中的樣貌 |
| 2 | 60秒檢測你的廣告文案有沒有AI味 | 5個AI文案特徵+手動修法 | 品牌聲音系統固化語氣 |
| 3 | 幫任何品牌找差異化定位的公式 | 3問句定位公式 | 定位引擎用44數據源驗證 |
| 4 | 每天10分鐘追蹤競爭對手行銷動作 | Google Alerts+RSS+社群關鍵字 | 時事軸自動整合202來源 |
| 5 | LINE OA開了卻沒人買？ | 漏斗3個修法 | 全鏈路行銷操作 |

## Slide Design System

```python
SLIDES = [
    {
        "title": "...",        # Large text, centered ~40% height
        "subtitle": "...",     # \n for line breaks
        "bg_color": (R,G,B),   # Dark background
        "accent": (R,G,B),     # Brand accent for bars + labels
        "duration": N,         # Seconds to show this slide
    },
]
```

**Design rules:**
- Each slide = different accent color (variety keeps attention)
- Top bar 12px accent + bottom bar 12px accent
- Brand label top-left: "AI 行銷解碼 · sowork.ai" on accent rectangle
- Title font: DejaVuSans-Bold 72pt white
- Subtitle font: DejaVuSans 48pt gray (200,200,200)
- Accent divider line between title and subtitle
- Last slide: sowork.ai orange bg (255,80,30), white text

## ffmpeg Assembly

```bash
# Per-slide clip (loop still image for N seconds)
ffmpeg -y -loop 1 -i slide_N.png -t {duration} \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
  -c:v libx264 -pix_fmt yuv420p -r 30 clip_N.mp4

# Concat all clips
ffmpeg -y -f concat -safe 0 -i concat.txt -c:v libx264 -pix_fmt yuv420p video_raw.mp4

# Merge audio (loop video if shorter than audio)
ffmpeg -y -stream_loop -1 -i video_raw.mp4 -i narration.mp3 \
  -map 0:v -map 1:a -t {audio_duration} \
  -c:v libx264 -c:a aac -shortest final.mp4
```

## PATH Fix
edge-tts installs to `/home/azureuser/.local/bin` — not on default PATH.
Always run: `PATH=/home/azureuser/.local/bin:$PATH python3 script.py`
Or import `edge_tts` directly in Python (no CLI needed).
