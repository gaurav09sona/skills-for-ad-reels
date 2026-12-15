# Ngữ pháp storyboard – học từ skill `video-storyboard` (Drive người dùng, 2026-11-15)

Nguồn: `video-storyboard/SKILL.md` + `references/timing-and-structure.md` (skill đạo diễn quảng cáo: ad 6/15/30s, Reels, bản cắt ngắn).
Ở đây chỉ giữ phần áp được cho video tài liệu dài trên VideoFlow. Luật có **[máy]** đã thành cờ trong `scripts/storyboard.mjs`.

## Thời gian
- **[máy] Chữ trên hình giữ ≥ 1.0 + số từ / 3 giây**, làm tròn lên 0.5s, tối thiểu 1.5s (1 từ 1.5s · 2–3 từ 2.0s · 4 từ 2.5s · 5–6 từ 3.0s · 7 từ 3.5s). Áp cho: thẻ FxBrief (`main`, tính từ `at` tới thẻ sau), FxStamp, FxChapter / PpSolari (title), PpTag (`typed`), KineticQuote, FxBars / FxMap / RxSand (title / caption), `chips`, `box.label`. Không áp cho lời kể / phụ đề (chuẩn phụ đề riêng ≤ 21 ký tự/giây).
- **[máy] Shot có giấy / chữ cần đọc ≥ 2.5s** (FxScan, FxDoc, DocHighlight, NewsClipping, PpTag, FxPhone, Ledger, KineticQuote).
- **[máy] Shot < 12 khung là một cú chớp** – chỉ dùng trong chuỗi ≥ 3 shot có chủ đích. Không quá 3 chớp trong một giây.
- Tít chữ ≤ 9 từ trên 16:9 (≤ 7 trên 9:16); quá 12 từ là đoạn văn → cắt hoặc chuyển xuống phụ đề. Một khối chữ một lúc; chữ có thể vắt qua cú cắt, đừng đổi chữ giữa một chuỗi cắt nhanh.

## Hai giây đầu
- **[máy] Khung 0:00 đứng được như một ảnh tĩnh:** cụ thể, hơi chưa có lời giải (vật chứng giữa hành động, mặt người giữa phản ứng). Không màn đen, không fade-up, không logo chậm ở 0:00.
- Có gì đó chuyển động hoặc đổi trong 0.5s đầu; chủ thể chiếm ≥ 1/3 chiều cao khung; chữ trong 2s đầu ≤ 5 từ.
- Hình phải giữ người xem cả khi tắt tiếng (đa số xem Shorts / feed không tiếng) – đối chiếu với lời hứa thumbnail ở `6-publish`.

## Cỡ cảnh, góc, chuyển động (dùng khi chọn tư liệu, `in`, `box`, comp Rx*)
- Mã cỡ cảnh: EWS · WS · FS · MLS · MS · MCU · CU · ECU · INS · OTS · POV · TOP.
- **Luật hai bậc:** hai shot liền nhau cùng chủ thể phải nhảy ít nhất hai cỡ (MS → CU, WS → MS) hoặc đổi góc ≥ 30°, nếu không sẽ thành jump cut. Cắt hai đoạn liền của cùng một video tòa: đổi cỡ bằng `box` / zoom của FxMonitor, hoặc chèn shot khác giữa hai đoạn.
- **Một chuyển động mỗi shot, có lý do** (theo chủ thể, lộ ra thứ gì, hoặc đổi độ gần). Ghi kèm biên độ: "đẩy từ MS tới MCU trong 2.5s", không ghi "đẩy chậm". Đầu và cuối chuyển động giữ yên khoảng 0.5s để cắt vào / ra được (xem `rule-motion`).
- Liên tục: luật 180°, hướng di chuyển giữ nguyên qua cú cắt, hướng nhìn → shot sau là thứ người đó thấy; cắt giữa chuyển động.

## Chuyển cảnh và âm thanh
- Cắt thẳng là mặc định. Dissolve = thời gian trôi. Cut to black tối đa một lần (không ở 0:00). J cut / L cut cho tiếng gốc dẫn vào / kéo qua (khoảng RAW).
- Âm thanh ghi theo lớp: VO · SYNC (tiếng gốc người nói trên hình) · MUS · SFX · AMB · SILENCE. Khoảng lặng có chủ đích trước cú lộ (0.3–0.75s, `rule-motion`). Cắt theo nhạc: một phách = 60 / BPM giây.

## Đánh số shot
- Shot đã duyệt giữ số: shot thêm sau thành `s012A`, shot bỏ giữ số và đánh `OMIT` – không đánh số lại khi người dùng đã xem route table / storyboard (bình luận theo số shot không bị lệch).

## Không áp (dành cho quảng cáo)
Thương hiệu trước 0:05, end card, ngân sách số từ VO theo độ dài spot, bản cắt 6/15/30s và các tỉ lệ khung (để cho việc cắt Shorts ở `6-publish` nếu làm), luật quảng cáo về claim (studio đã có mã F + dossier).
