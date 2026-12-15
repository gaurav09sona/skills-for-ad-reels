# Nguồn, phạm vi và giới hạn

Khảo sát ngày **04/12/2026**, múi giờ Asia/Saigon. Đây là tài liệu tái dựng từ nguồn công khai, không phải design system nội bộ MoMo.

## Độ bao phủ đã kiểm tra

- Sitemap và liên kết trang chủ: 6,322 URL; thêm 16 route cụ thể được tìm thấy trong build manifest và đem thử truy cập.
- Tổng danh mục: **6,338 URL**. Đã thử **3,276**, đọc HTML thành công **2,886**, còn **3,062** chưa thử.
- Trạng thái mới nhất: `{"200": 2886, "404": 88, "error": 302, "not-attempted": 3062}`.
- Lượt mở rộng đọc thành công thêm **1,307 trang**. Toàn bộ 1.296 URL chưa đọc ngoài nhóm nhà xe đã được thử; nhóm nhà xe dừng vì timeout liên tiếp.
- Khảo sát sâu 44 trang; đợt mở rộng chọn 36 URL chiến dịch, 33 trang trả 200, 3 trả 404. Một số HTML đã có được tái sử dụng có nhãn cached_html trong dữ liệu nghiên cứu.

`coverage.json` và `page-index.json` là số liệu máy đọc. Tìm thấy URL không đồng nghĩa đã đọc nội dung; HTTP200 không đồng nghĩa đã xem mọi trạng thái JavaScript. Phần chưa thử chủ yếu là template nhà xe, không được tính thành đã đọc.

## Nguồn chính

[MoMo](https://www.momo.vn/) · [robots](https://www.momo.vn/robots.txt) · [REA](https://github.com/morluto/rea).
Các trang chuẩn: [Trợ Thủ Tài Chính](https://www.momo.vn/tro-thu-tai-chinh), [10 tư duy](https://www.momo.vn/10-tu-duy-tai-chinh), [Hồ Cá](https://www.momo.vn/ho-ca-bac-ty), [Đấu Trường](https://www.momo.vn/dau-truong-momo), [Bảo Vệ Đảo](https://www.momo.vn/bao-ve-dao), [Cùng học bảo mật](https://www.momo.vn/cung-hoc-an-toan-bao-mat), [Bảo mật](https://www.momo.vn/an-toan-bao-mat), [Lắc Xì](https://www.momo.vn/lac-xi), [Nhà Mình](https://www.momo.vn/momo-nha-minh).

## Source và runtime

- Thu 9 URL stylesheet và phân tích tĩnh 114 URL JavaScript khác nhau qua hai đợt. Đợt đầu 70 script, đợt sau 89 script; có phần trùng nhau nên không cộng thẳng thành 159.
- REA 7.0.0 với Node 24 tạm, không đổi Node mặc định. Hai bộ static dùng structure-only, exit 0; summary ở `rea-static-summary.json` và `rea-campaign-static-summary.json`.
- Đợt đầu một kịch bản brand desktop. Đợt mở rộng **18 kịch bản**, viewport 390/1280 px, gồm hero/trạng thái sau một khoảng thời gian/cuộn/quay lại và 2 kịch bản mở-cuộn-Escape của hộp truyện.
- Tất cả 18 kịch bản mới exit 0, phần capture được yêu cầu có completeness=complete, không ghi page-errors, browser provider báo terminated-owned-process.
- Đây là các checkpoint hữu hạn, không phải bằng chứng mọi interaction/mobile/reduced-motion nguyên bản. Hai trang cũ mở popup kết chiến dịch che lớp dưới.

Đã kiểm tra trực tiếp computed style cho cá/bubbles, intro arena, reveal đảo, heading/video/textShine và hộp truyện. `campaign-observations.json`, `campaign-motion-facts.json`, `campaign-layout-facts.json`, `campaign-captures.json` giữ sự phân biệt observed/source-confirmed/recommended.

## Asset và ví dụ

- Bộ font giữ 3 họ với 9 subset và 157 token từ CSS ban đầu.
- Thêm 46 file ảnh nguồn, trong đó có 5 lớp hero lấy từ background-image CSS; thêm 36 ảnh checkpoint REA chọn lọc.
- Hộp truyện được lập danh mục đủ 10 chương, **86 khung ảnh** và link kết chương; source trong __NEXT_DATA__. Không tải toàn bộ 86 khung vào gói: manifest giữ URL, gói giữ một số khung mẫu.
- `asset-manifest.json` có hash, xuất xứ, kích thước và alpha khi đo được. Anchor/layer chưa đo để null.
- Tài sản MoMo giữ xuất xứ; giấy phép MIT của REA không áp dụng cho chúng. Không có giấy phép riêng của font/tranh trong phần CSS/HTML đã thu.
- Mã CSS/JS/Scene Lab là reconstruction có phạm vi và cleanup; không tuyên bố đã khôi phục source Figma, backend hay model3D.

Mã mẫu matchMedia/lifecycle tham khảo [GSAP](https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/). Tài liệu REA: [CLI](https://github.com/morluto/rea/blob/main/docs/getting-started/cli.md), [browser scenario](https://github.com/morluto/rea/blob/main/docs/guides/web/browser-scenario-contract.md).

## Kiểm tra mã mẫu bổ sung

Scene Lab được chạy bằng REA ở 390/1280 px, chế độ giảm chuyển động và sau cleanup.
Remount hai lần vẫn chỉ tạo 15 particles; giảm chuyển động và cleanup giữ 0 particles;
Escape đóng hộp truyện, không ghi page-errors. Nút điều khiển đợi media/font sẵn sàng.
Xem `evals/validation.json` ở thư mục gốc skill cho evidence ID và phạm vi kiểm tra.
