# CapCut recipes đo từ project thật

Tên hiệu ứng/animation dưới đây **có trong các draft CapCut của user** (CapCut
desktop macOS; draft 6747 ghi new_version 167.0.0, đọc 2026-11-28). Nghĩa là nó tồn tại
trong một phiên bản đã dùng, không bảo đảm vẫn đúng tên trong phiên bản hiện tại;
kiểm tra lại khi bàn giao. Số liệu là **điểm bắt đầu để nghe thử**, không phải preset.
Âm lượng CapCut lưu dạng hệ số tuyến tính (1,0 = gốc; 2,0 ≈ +6 dB; 10 ≈ +20 dB).

## 0. Bậc độ khó (dùng để gắn nhãn từng shot)

| Bậc | Thao tác | Ví dụ trong intro cũ |
|---|---|---|
| 1 (mặc định) | Đặt clip/ảnh/gif có sẵn, cắt cứng theo âm, transition/effect/text animation có sẵn, filter, đổi tốc độ, reverse, âm lượng từng clip, fade in/out sẵn có, tách clip | DoD gần như toàn bộ; 6659 (clip stock làm chậm + transition); 6488 phần lớn |
| 2 (vài chỗ) | Keyframe 2 điểm (scale, opacity, volume), adjustment layer, crop, nhân đôi track + voice effect | 6659 voice takeover (2 keyframe/lớp); 6488 thang scale hoa sen (mỗi clip một mức scale) |
| 3 (tránh) | Mask bám chuyển động, keyframe vị trí/xoay nhiều điểm, ghép ảnh vào footage chuyển động, dựng vật thể bằng khối hình, tự thu âm, phụ thuộc video AI | 6747 ghép hình vào mảnh kính (mask tròn + keyframe vị trí/xoay/scale) |

Leo thang ở bậc 1: mỗi lần lặp là một clip âm thanh riêng với mức âm lượng riêng
(không cần keyframe); mỗi đoạn hình dùng một clip khác hoặc một filter mạnh hơn.

Kho tài sản thường dùng (kiểm giấy phép từng file): Pexels, Pixabay (video, ảnh, sound
effects, nhạc), Mixkit, thư viện âm thanh trong CapCut (xem nhãn dùng thương mại),
ảnh trong chính bài SCP (CC BY-SA, ghi credit).

## 1. Giọng bị chiếm dần (voice takeover), SCP-6659

- Một file giọng (`1.mp3`, tăng tốc 1,1x) nhân thành 3 track, gói trong một compound clip.
- Track 1, giọng người: không hiệu ứng.
- Track 2: Voice effect **E·T** (strength 0,56) + **Deep** (pitch 0,9, timbre 1,0).
- Track 3: **E·T** (0,56) + **Divina** (strength 0,81).
- Mỗi track chỉ có 2 keyframe âm lượng, đầu và cuối, kéo dài 36 s (12,47 → 48,85 s):

| Track | Đầu | Cuối |
|---|---|---|
| Người | 2,81 | 0,19 |
| Deep | 0,18 | 2,81 (cường độ hiệu ứng 0,2 → 0,9) |
| Divina | 0,07 | 2,0 |

- Đi kèm hình: hiệu ứng **Glitch Censor** trên track effect, keyframe size
  0,2 → 0,4 (giữa) → 1,0 (cuối).
- Đường chéo tuyến tính đủ dùng; nếu muốn bước theo câu, đặt keyframe ở đầu mỗi câu.
- Thu dry take trước. Kiểm tra câu cuối vẫn nghe rõ chữ.

## 2. Nhịp tích leo thang, SCP-6747

- 8 nhịp, cách nhau khoảng 0,9 s (12,27 / 13,20 / 14,10 / 15,03 / 15,87 / 16,80 / 17,63 / 18,57).
- Lớp A: SFX "Tick (gõ kim loại vào chai thuỷ tinh)", vol 2,23 → 2,51 → 2,82 → 3,16 → 3,55 → 3,98 → 5,01 → 6,31
  (khoảng +1 dB mỗi nhịp, hai nhịp cuối nhảy mạnh hơn).
- Lớp B: "Cinematic hit" tăng tốc **5,52x** cho ngắn và gắt, vol 1,0 → 5,01 cùng nhịp.
- Hình: số đếm đổi theo từng nhịp; Spiral Collage + bản sao xoay 180°, Color Flicker, Scan Jitter.
- Bên dưới: drone ambient có keyframe âm lượng, kết bằng Fade To Black 2 s.

## 3. Vỡ và ghép vào mảnh, SCP-6747

- Ba lớp SFX vỡ chồng nhau: crack (khoảng 4 s) → glass breaking → window glass breaks, lệch nhau khoảng 0,4 s.
- Clip stock kính vỡ chạy **0,6x**, Fade In 3,6 s.
- Ghép hình vào mảnh kính: **Mask Circle** + keyframe Position X/Y, Rotation, Scale
  để bám theo mảnh; Fade In/Out 0,5 s mỗi hình.

## 4. Tua ngược và sụp, SCP-6747

- Gói phần mở đầu thành compound clip → **Reverse** → tốc độ **x7,02**.
- Out animation **Black Hole** 1,0 s (khung co thành vòng tròn rồi thành chấm).
- Khoảng 1 s gần im, rồi tiêu đề với In animation **Infinity Vortex** 2 s +
  **Magnetic Glitch**, SFX boom "âm trầm" vol 10.

## 5. Điểm danh theo beat, Department of Deletions

- Nhạc khoảng 140 BPM (1 beat ≈ 0,43 s). Đặt điểm cắt trên beat; đặt chuyển cảnh vào chỗ
  nhạc tự ngắt bass và cắt ngay khi bass trở lại.
- Mỗi mục: gif/ảnh + một Video effect riêng (Line-art Twist, Wobbly Glitch,
  3 Step Zoom, Tempo Zoom, Pixelate, White Diffusion, Infinite Zoom, Color Glitch,
  Chromo-zoom, Wave Glitch, Triple Zoomout) + text compound (mã SCP) với effect
  (Fast Zoom, Zoom-in Spasm, Rotate & Refocus).
- Transition đã dùng: Glitch, Outline Vibration, Shake II, Lightflow Scan, Turn In,
  Elastic & Glowing, TV Shift, Icicle Glitch, Displacer, Twisted Pixels.
- Mở: effect **70's**, **Static Morph**, effect **TV Off** ở cuối khung mở.
- Tên giữ lâu: text loop **Scrolling**, out **Two-Step Zoom**, effect Multicolor Glitch → Static Morph.
- Kết: out animation **TV Off** 0,27–0,33 s → 1,3 s im → text **Retro Typer** + SFX gõ phím.
- Cắt nhạc: giữ liền đoạn đầu, rồi nhảy tới đoạn kết của bài để nốt kết rơi đúng cú TV Off.

## 6. Luân phiên motif phình to, SCP-6488

- Nền: clip mã hex (scale 1,12, HSL/curves xanh).
- Xen kẽ trên track trên: PNG hoa sen (khoảng 0,7–1,0 s, keyframe Rotation) ↔ ảnh lore (khoảng 0,5–0,7 s,
  effect **Green Pulse**), transition **Glitch** 0,13–0,2 s.
- Scale hoa sen qua các lần xuất hiện: 0,25 → 0,5 → 0,75 → 1,0 → 1,25 → 1,5 → 2,0 → 5,0 (lấp màn hình).
- Trước đó: SFX "Drop doon synth" 3 lần, vol 3,16 → 5,8 → 10 (lần cuối 0,88x cho trầm),
  effect **Chromatic** ngắn mỗi lần.
- Mở: video effect **Cyber Glitch**, transition **Pull in**; chuyển sang **BW Glitch** 1 s.
- Tiêu đề: out animation **CRT Bands** 2 s; SFX "Heavy trailer sound logo" + nhịp đập "nguy hiểm đang tới".

## 7. Mở bằng tên series, SCP-6659

- Ảnh nền + text: In animation **Layers** 6 s (ảnh) và **Zoom In** 6 s (chữ), Out **Crystalizing Off** 1,47 s.
- SFX gây sốc ở 8,2 s, nhạc nền keyframe 0,67 → 1,99 (5,5 s) → 0,19 (11,3 s) để nhường chỗ cho giọng.
- Clip thân: tốc độ 0,51–0,85x, transition Black Fade, Dissolve III, Delay Zoom, Film Burn, Glitch 2 s; cuối Neon + Fade Out.

## Hiệu ứng chung đã thấy

Black Fade, Fade To Black, Color Glitch, Color Flicker, Flicker, Slight Jitter, Orange Glitch,
Smoke (out), Signal Scrub (text in), Type 1 (text in), Vintage Poster 1, Noise, Vision Glitch,
Old TV 2, Deep Scan. Voice: Evil Spirit, Fuller Voice.

## Đo lại sau khi dựng

`tools/intro_analysis/README.md`: `analyze_intro.py` (điểm cắt so với hit, bass,
độ sáng), `phrases.py` (câu và khoảng ngắt), `tempo.py`, `capcut_dump.py` (đọc lại
draft để đối chiếu kế hoạch).
