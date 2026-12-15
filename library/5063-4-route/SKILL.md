---
name: 4-route
description: "[BƯỚC 4 · /4-route] Đạo diễn hình – chia cảnh: đọc timeline VideoFlow (giọng clone đã đặt) làm nguồn thời gian (sync_timeline.mjs), chia từng shot theo luật 70/20/10 (tư liệu thật · motion graphics · bàn hồ sơ ở chuyển chương) và theo look của vụ, điền asset / comp / props, chạy route.mjs đến 0 lỗi, dựng storyboard (khung tĩnh từng shot từ đúng comp + props, lưới có lời đọc, animatic trên VideoFlow, Gemini chấm – storyboard.mjs) rồi DỪNG ở Route Table + storyboard chờ duyệt. Gọi look-forensic / look-casefile / look-papery, kit-archival / kit-mg / kit-board / kit-recon, rule-story-clock / rule-motion / rule-look-mixing (trộn look theo chương). Dùng ở /4-route, hoặc khi người dùng trong repo true-crime-documentary muốn chia cảnh, route table, beat table, storyboard, animatic."
argument-hint: "<slug> [--project <id>]"
---

## Gọi bằng `/4-route`

Vụ: $ARGUMENTS.

1. `node scripts/doctor.mjs`; MCP `videoflow_status`.
2. `node scripts/sync_timeline.mjs cases/<slug>` (REST; dự phòng file trong `input/timeline/`). Đọc cảnh báo.
3. `node scripts/route.mjs cases/<slug> --draft` (nếu chưa có `workspace/routes.json`), rồi điền route / asset / comp / props cho từng shot – xem tư liệu trước khi chọn (`look_at_media`, Read ảnh). Shot board → viết beat trong `workspace/caseBoardData.json` (sub-skill `kit-board`) và chạy `node scripts/beat_table.mjs cases/<slug>`.
4. `node scripts/route.mjs cases/<slug>` đến 0 lỗi, rồi `node scripts/visual_lint.mjs cases/<slug>` đến 0 lỗi (luật sinh từ bài học Gemini – `shared/lessons.json`: một ảnh = một chú thích, không lặp ảnh, không chữ giữ chỗ, không ảnh trống), rồi `node scripts/verify_archival.mjs cases/<slug>` đến 0 lỗi (shot nào dùng tư liệu unverified/rejected → đổi tư liệu hoặc kiểm chứng xong).
5. `node scripts/storyboard.mjs cases/<slug>` → Read từng `output/storyboard/sheet_NN.jpg`, sửa tới khi khung khớp lời đọc (xem mục Quy trình bước 5; `--animatic --closed` để xem nhịp trên VideoFlow, `--gemini` để Gemini chấm).
6. Gửi sheet storyboard, dán Route Table (tỉ lệ 70/20/10, các dòng, cảnh báo) và hỏi đúng câu: *"Please review the Route Table. Is anything unclear or would you like any adjustments before I render the clips?"* – KHÔNG render khi chưa được duyệt.

# 4 · Route – chia cảnh theo timeline VideoFlow

Repo `C:\Users\thehi\Documents\true-crime-documentary`. Trả lời **tiếng Việt**. Mọi lệnh nhận `cases/<slug>` (gốc vụ).
Định dạng: `schemas/videoflow_timeline.schema.json` (timeline + `$defs.synced` = `workspace/timeline.json`),
`schemas/routes.schema.json` (`workspace/routes.json`).

## Nguyên tắc

- **VideoFlow là nguồn thời gian.** Giọng clone nằm trên timeline VideoFlow; mọi shot cắt theo khung (30fps) của timeline đó.
  Sửa giọng trên VideoFlow → chạy lại sync → route → produce chỉ shot đổi.
- **Luật phân bổ theo `case.json → format`** (CLAUDE.md mục "Luật phân bổ theo format"):
  - `scene` (mặc định từ 16/11/2026):
    - tư liệu thật 8–25%, chỉ làm cú thả bằng chứng, mỗi shot archival có `proof`;
    - cảnh kit-scene (Sc*) ≥ 40%;
    - 3D ≤ 5%.
    Chia cảnh theo `kit-scene` mục 1–2.
  - `documentary`: `archival` 70% · `mg` 20% · `board` 10% (±5). Phần dưới đây là chi tiết của luồng `documentary`; shot archival trong `scene` theo cùng luật cắt.
  - `archival` – tư liệu thật cắt thẳng trên VideoFlow (cắt cứng được phép), 3–5s mỗi shot, ảnh có motion (zoom/pan),
    clip chọn đúng khoảnh khắc (`look_at_media`/`youtube_look` trước – không đoán `in`). Tài liệu cần đọc/ảnh cần tách lớp/
    tư liệu < 720p → `treatment` (render bằng code, xem **kit-archival**).
  - `mg` – chỉ cho thứ footage không cho thấy được: con số, so sánh, dòng tiền/cơ chế, trình tự giờ, trích dẫn nguyên văn
    (**kit-mg**). Mỗi 60–90s footage nên có một nhịp đổi.
  - `board` – bàn hồ sơ một cú máy ở **chuyển chương** và cú lật lớn (crane gom chỉ đỏ, stamp CONTRADICTION, dive vào CRT)
    (**kit-board**). Chỉ beat nằm trong cửa sổ board mới lên hình.
- **Mỗi câu lời kể có một nhịp hình riêng chứng minh đúng điều câu đó nói** (VANTAGE, `strategy/benchmarks/VANTAGE.md`: nhắc "foam
  earplugs" → cận tai; "laminated with a clothes iron" → bàn là trên tấm bằng lái). Câu nhắc tới vật / chỗ / số mà hình không có → đổi
  tư liệu, thêm `PpTag` / `FxScan` / thẻ, hoặc cắt câu – không để hình chung chung chạy dưới (giải L001 · L002).
- Tư liệu thật mở cảnh trước, cảnh dựng lại (`Rx*`, nhãn) theo sau cho phần không ai quay được.
- Một shot = một ý người xem cần hiểu (`why`). Không trùng tư liệu liền nhau, không footage chung chung (bắt tay văn phòng,
  hacker áo hoodie), không bịa tư liệu: thiếu → mg hoặc RECONSTRUCTION có nhãn.
- Tất định: clip render là hàm của frame; cùng props → cùng clip (produce bỏ qua clip không đổi).

## Phong cách nhà: look `forensic` (mặc định)

`routes.json` → `"look": { "style": "forensic" }` (draft ghi sẵn; `--draft --plain` = kiểu cắt thẳng cũ). Đọc
**look-forensic** trước khi route. Khác với kiểu cũ:
- archival không cắt thẳng: mọi shot render qua `FxMonitor` (khung SOURCE // FILE nn) hoặc treatment `FxCall`/`FxScan`/`FxMap`/`FxStamp`;
  shot 6–12s là bình thường; dữ kiện nhắc trong lúc chiếu tư liệu → `chips` trên shot thay vì cắt sang mg.
- mg chủ yếu là `FxBrief` (thẻ dữ kiện); board ở chuyển chương là `FxChapter` (bỏ `comp` = bàn hồ sơ 3D như cũ).
- khoảng tiếng gốc: `"raw": true` + `"subs"` nguyên văn; tiếng gốc mọi shot lên track `tcd-archival` (12% dưới giọng, 100% raw).
- lời kể nướng vào clip (từ khoá đỏ từ `keywords`) → **không `add_captions`** ở bước 4.
- biến thể giấy / bảng lật (**look-papery**): `PpSolari` thay `FxChapter`, `PpTag` thay một thẻ `FxBrief` khi vật là giấy thật,
  treatment `PpPortrait` cho người đã bị buộc tội/kết án (route.mjs chặn status không nêu CHARGED/CONVICTED…). Tổng Pp* ≤ 15%.

Look khác: **look-casefile** (bàn hồ sơ noir làm xương sống) · `--draft --plain` (cắt thẳng kiểu cũ). Chọn look: vụ có bodycam/911/toà → `forensic`; vụ cũ chủ yếu ảnh/giấy/bản đồ → `casefile`.

## Quy trình

1. `node scripts/doctor.mjs`; MCP `videoflow_status`. Giọng đã có trên timeline của project vụ (2-script).
2. `node scripts/sync_timeline.mjs cases/<slug>` – đọc qua REST (project id trong `workspace/videoflow.json`, hoặc
   `--project <id>`); dự phòng: file `.json`/`.srt` trong `input/timeline/`. Chưa có captions → whisper (CPU) trên đúng file giọng.
   Đọc cảnh báo: dòng ước lượng (chữ voice_export khác chữ đã đọc), clip người dựng tự đặt.
3. (Có `workspace/look_plan.json` thì bản nháp tự lấy look chính + các chương đổi look – **rule-look-mixing**; đổi look chỉ ở mở chương.)
   `node scripts/route.mjs cases/<slug> --draft` → `workspace/routes.json` (mỗi dòng ≤ ~5.5s/shot, cắt ở dấu câu, chương lấy
   từ `# …` trong script.txt). Điền từng shot: `route`, `why`, và
   - archival: `asset` (file trong `input/archival/`), `in` (clip), `motion`, `fit`, `volume` (chỉ khi tiếng là bằng chứng),
     `filter`/`transition` (mặc định ở `look`; chương mới tự `fade_black`, đổi route tự `dissolve`), `credit`, `treatment`;
   - mg: `comp` + `props` (đúng dữ kiện dossier, có `source`);
   - board: beat tương ứng trong `workspace/caseBoardData.json` (kit-board).
   Gộp/chia shot bằng cách sửa `start`/`end` (phải phủ kín, không hở/chồng).

   **Điền sẵn:** `node scripts/route_prefill.mjs cases/<slug>` (bản cũ lưu ở `routes.prefill-bak.json`).
   - Lấy từ thẻ trong `script.txt`, theo look của từng chương:
     - `[VISUAL: ID]` → tư liệu trong ledger (chương departure: `PpPlate` + `hud`);
     - `[MG: …]` → `FxBrief` / `PpTag`;
     - `[RAW: …]` → shot tiếng gốc có `subs`;
     - khoảng lặng 4s đầu chương → `FxChapter` / `PpSolari`.
   - **Khớp độ dài:** shot dài hơn clip → `rate` (chạy chậm ≤ 35%) hoặc `hold: true` (dừng hình khung cuối). `out` = giây cuối dùng được trong file.
   - Đây là NHÁP. Director phải tự làm 4 việc:
     - **viết lại chữ của mọi thẻ MG** từ đúng câu đang đọc (thẻ `[MG:]` chỉ là ghi chú thiết kế);
     - đặt `blur` cho tư liệu có mặt trẻ em / địa chỉ / số thẻ (`[{x,y,w,h,from?,to?}]`, % khung media – xem khung clip rồi đặt; bản tin đã làm mờ sẵn thì ghi lại trong `why`);
     - kiểm `in` của từng clip, kiểm `out` khi clip cắt sang cảnh khác;
     - với chương departure: cấu hình `look.departure` và `countdown` từng shot.
   - **Phụ đề tiếng gốc:** `node scripts/raw_subs_align.mjs cases/<slug>` đặt giờ từng câu `subs` theo whisper (chữ giữ nguyên văn).
4. `node scripts/route.mjs cases/<slug>` → `workspace/route_table.md`. Sửa đến **0 lỗi**; cảnh báo còn lại phải có lý do.
   Rồi `node scripts/visual_lint.mjs cases/<slug>` đến 0 lỗi – mỗi luật mang mã bài học (L001…) từ Gemini chấm preview các video trước
   (`shared/lessons.json`). Đọc phần `pattern` / `fix` của bài học trước khi chọn tư liệu cho vụ mới, đừng đợi lint bắt.
5. **Storyboard + animatic (2026-11-15)** – duyệt bằng HÌNH khi sửa còn rẻ (trước produce):
   - `node scripts/storyboard.mjs cases/<slug>` → `output/storyboard/`:
     - `tiles/<shot>.png`: khung tĩnh render từ ĐÚNG comp + props của clip (`scripts/clip_props.mjs`, dùng chung với produce), có lớp khung ngắm nếu `look.frame`;
     - `sheet_NN.jpg`: lưới 4×3, mỗi ô ghi shot · timecode · route · comp · chuyển cảnh vào + lời đọc + why;
     - `storyboard.md`: bảng từng shot + cờ tự động (khung đen / gần trống, chuỗi cùng comp, lặp tư liệu, ảnh tĩnh > 6s, > 45s không có tư liệu thật, shot không lời đọc; luật board: chữ trên hình giữ đủ 1.0 + từ/3 giây, giấy cần đọc ≥ 2.5s, shot < 12 khung, khung 0:00 đen / trống). Luật cỡ cảnh / chuyển động / liên tục: `references/board-grammar.md` – đọc trước khi chọn tư liệu và `in`.
   - Chạy lại chỉ render shot có props / code đổi (cache `stills.json`). Thời điểm lấy khung: `--at mid|key|start`, hoặc `"sb_at"` trên từng shot.
   - Claude **Read từng sheet**, tick checklist trong `storyboard.md`, sửa `routes.json` / props → chạy lại.
     Câu đọc không khớp hình (ví dụ thẻ giờ trong lúc lời kể nói tên giả) sửa ở đây, đừng để tới bước Gemini preview.
   - `--gemini`: Gem preview chấm storyboard → `gemini_storyboard.md`. Claude đối chiếu cột "Claude kiểm" rồi mới sửa; bài học gốc → `shared/lessons.json` (stage 4-route).
   - `--animatic --closed` (project KHÔNG đang mở trong trình dựng): đặt khung tĩnh lên track `tcd-animatic` trên timeline VideoFlow, giọng giữ nguyên, để xem nhịp.
     `assemble.mjs` tự bỏ track này khi lắp bản thật; bỏ tay bằng `--animatic --clear --closed`.
6. **DỪNG**: gửi `sheet_NN.jpg` (SendUserFile), dán bảng (tỉ lệ, các dòng, cảnh báo, cờ storyboard còn lại) và hỏi đúng câu:
   *"Please review the Route Table. Is anything unclear or would you like any adjustments before I render the clips?"*
   Không render khi chưa được duyệt.

## Storyboard Workspace (xem + review từng shot)

`npm run storyboard` (= `node scripts/storyboard_ws.mjs [cases/<slug>]`) → http://127.0.0.1:4780/#/case/<slug> – tổng quan, bảng shot theo chương,
chi tiết shot (lời / L### / dòng script / F## / tư liệu + kiểm chứng / clip), danh sách vấn đề. Mở thẳng một shot: `#/case/<slug>/scene/s012`.
Đọc dữ liệu thật (routes, timeline, script, dossier, ledger, clips, storyboard) qua `scripts/storyboard_data.mjs`; không ghi file nào.
Xem nhanh không cần trình duyệt: `node scripts/storyboard_data.mjs cases/<slug> --issues` · `--scene s012`. Hướng dẫn: `docs/storyboard-workspace.md`.
Đây là chỗ xem, KHÔNG phải lời duyệt: Route Table / preview vẫn chỉ được duyệt bằng lời người dùng trong chat.
Review (Phase 3): người dùng ghi chú / duyệt / "yêu cầu sửa" từng shot trên UI → `workspace/storyboard_review.json` (+ lịch sử `storyboard_revisions.jsonl`).
- **Trước khi sửa một vụ**: `node scripts/storyboard_review.mjs cases/<slug> --list --open` – đọc ghi chú mở, sửa đúng shot đó (`--only`).
- Sửa xong: `--resolve sNNN <note_id> --note-text "đã làm gì"` rồi `--status sNNN needs_review` để người dùng xem lại.
- **Không bao giờ tự duyệt shot** (script chặn `approved` khi actor là Claude). Duyệt shot cũng không phải lời duyệt Route Table / preview.
Yêu cầu Claude (Phase 4): người dùng dán một gói bắt đầu bằng `# Yêu cầu từ Storyboard · <slug> · q…` → đó là yêu cầu của họ, phạm vi = các shot trong gói.
- `node scripts/storyboard_requests.mjs cases/<slug> --claim <id>` → làm theo mục "Cách làm" của gói (chỉ đọc file gói nêu; Class C → hỏi trước).
- Xong: `--done <id> --note "đã làm gì"` (tự ghi bằng chứng shot nào đổi). Chưa làm / không đổi gì thì nói thật trong note. `--list --open` xem việc còn mở.

## Khi sửa bản đã duyệt

Chỉ sửa đúng phạm vi được giao (một shot → `--only` shot đó). Sửa âm thanh → khoá toàn bộ hình. Sửa giọng / lời → sync lại → `subs_vi.mjs --init` → dịch lại dòng đổi → xuất phụ đề lại. Không "tiện tay cải tiến" chỗ khác.
