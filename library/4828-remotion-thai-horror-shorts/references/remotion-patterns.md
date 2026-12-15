# Remotion Patterns for Thai Horror Shorts

## 1. Visual Layer Stack (`1080×1920`, `30 fps`)

Every scene uses a 3-layer stack:
1. **Background (`MotionArt`):** High-res 2D Flat Vector image (`<Img src={staticFile('epN_img/...')} />`) with smooth `interpolate` Ken Burns zoom (`1.00 -> 1.09`), optional `shake` on impact/lock beats, and optional `redFlicker` emergency overlay.
2. **Diegetic UI / HUD Layer:**
   - **CCTV HUD (`CctvHud`):** Blinking `REC ●` dot, live ticking timestamp (`00:MM:SS` computed from `Math.floor(frame / fps)`), corner brackets, scanlines, vignette.
   - **Smartphone Screen Overlay:** Place HTML UI directly inside the blank dark bezel of a recycled POV smartphone image (e.g. `left: 320, top: 532, width: 440, height: 878, borderRadius: 32`) with spring pop-in chat bubbles (`spring({ frame, fps, config: { damping: 14 } })`).
   - **Clue Cards:** Laminated yellow rules sheet, peeled red-ink back rules, or cracked phone draft notes rendered in crisp Thai HTML/CSS.
3. **Thai Subtitle Layer (`SubtitleBar` + `HL`):**
   - Font stack: `"Sukhumvit Set", "Thonburi", -apple-system, sans-serif` (native macOS CoreText shaping keeps Thai tone marks `วรรณยุกต์` 100% intact).
   - Styling: `52px`, `fontWeight: 900`, white `#FFFFFF` (or pale red italic `#FCA5A5` for whispers), `-webkit-text-stroke: 12px #000000`, `paintOrder: "stroke fill"`, `#FACC15` yellow keyword highlights, positioned at `bottom: 230px` to clear TikTok/Reels/Shorts bottom UI.

## 2. Reference Implementation in Workspace

See the working EP.2 reference implementation:
- Composition & MotionArt: `กะดึกร้านซักอบ24ชม/remotion/src/Episode2.tsx`
- Reusable HUD & Subtitles: `กะดึกร้านซักอบ24ชม/remotion/src/components/Overlays.tsx`
- Audio + SFX mixer (1.25x): `กะดึกร้านซักอบ24ชม/prepare_ep2_audio.py`

## 3. Fast Local macOS Render Command

Avoid downloading Chromium by pointing Remotion to the system Google Chrome binary:

```sh
npx remotion render EP2 "../output_EP2_1.25x.mp4" \
  --browser-executable="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --concurrency=4 --codec=h264 --audio-codec=aac
```
