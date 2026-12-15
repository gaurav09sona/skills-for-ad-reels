# Minh họa, nét vẽ, mascot và key visual

## Các họ hình ảnh

MoMo có nhiều hệ: tranh nét mực/hatch ở “10 tư duy”; heo/điện thoại/vật phẩm3D
và người thật ghép cảnh ở brand; campaign/game có đồ họa chủ đề như Bon Bon;
icon dịch vụ và mockup app ở template dịch vụ. Xem ảnh nguồn thật trước khi
sáng tạo, không coi một hệ là đúng cho mọi route.

## Nét vẽ “10 tư duy” — quan sát

Hero có người ôm mèo, máy với dải cuộn rối như suy nghĩ, tiền xanh thò ra và
bóng xanh nhạt. PNG trong suốt để nền xanh bột xuyên qua. Mực hồng tím làm
viền, hồng sáng tạo khối, xanh lá nhấn tiền. Ẩn dụ liên hệ tiền tạo cá tính.
Viền mềm, thay đổi nhẹ, không phải outline vector hình học đều tuyệt đối.
Bề mặt có hatch chéo uốn theo khối, crosshatch và chấm mực/halftone; độ đậm
tạo bằng mật độ nét thay vì chỉ gradient. Mặt ít nét có biểu cảm, tay chân/
quần áo giản lược. Góc nhìn hơi isometric, shadow có cạnh và texture.

Poster tư duy có nền hồng phấn, nhân vật trên, câu hỏi Display lớn dưới, vài
từ hồng sáng. Một tranh có người như thám tử cầm kính lúp và ký hiệu tiền hatch.
Không phóng poster rồi crop giữa mất câu hỏi; không thay bằng icon tài chính
stock vì mất quan hệ câu chuyện–hình ảnh.

Ảnh REA cuối scene brand còn cho thấy một quần thể nhân vật nét hatch nhiều màu
(hồng, xanh, vàng, tím) trên nền nhạt. Một trang brand có thể phối hệ 3D với
tranh biên tập; không giới hạn mọi hình MoMo vào độc một màu hồng.

## Dùng asset gốc

Khi tái hiện đúng trang, dùng SVG/PNG/WebP gốc có sẵn. Giữ ratio/alpha; đọc
viewBox/shape nếu animate SVG. Raster không có layer: chỉ dịch/scale cả ảnh;
muốn tay chân chuyển động riêng cần nguồn phân lớp hoặc dựng mới các lớp,
không tuyên bố đã khôi phục layer gốc. Chữ baked-in có thể outlines/raster,
không suy ra là font riêng chỉ từ hình thức. Giữ URL/hash/attribution.

## Tạo tranh mới cùng ngôn ngữ

Các thông số sau là hướng dẫn tạo mới, không phải spec nội bộ MoMo:
- Chọn một ẩn dụ dễ hiểu: tiết kiệm=hạt giống/hũ; chi tiêu=bản đồ; học tài chính
  =gỡ rối; thu nhập=khám phá; chuyến đi=hành lý/mục tiêu.
- 2–3 sắc mực hồng,một nền pastel, tối đamột màu nhấn có ý nghĩa.
- Silhouette rõ ở mobile, khoảng rỗng có chủ ý cho headline.
- Nét ngoài có thể2–4px ở viewBox1000px, hatch nhỏ hơn; điều chỉnh bằng kích
  thước xuất thật. Đây là ước lượng, không gọi là số đo của nguồn.
- Hatch hướng theo vật thể, mật độ hợp lý ở mảng bóng; giữ mặt/tay sáng và dễ đọc.
- Tránh noise phủ kín chữ, clipart tài chính chung, nét đen mặc định, chrome
  kim loại hoặc gradient nhựa khi đang theo hệ nét mực.

Prompt khởi đầu:
“Minh họa biên tập Việt Nam về [ẩn dụ], đường mực hồng tím mềm biến thiên nhẹ,
hatch chéo theo khối và halftone in lụa, hồng đậm/hồng nhạt với [accent],
nhân vật giản lược biểu cảm, góc hơi isometric, nền trong suốt, chừa khoảng
[bên trái/phải] cho chữ, không chữ trong ảnh.”
Dùng image generation cho tranh raster mới khi phù hợp. SVG/CSS cho hình vẽ
code-native. Đừng phủ thêm hatch lên PNG nguồn chỉ để làm “giống hơn”.

## Hệ3D/ảnh thật

Brand reference: heo hồng rounded với bề mặt mềm, highlight rộng, contact
shadow mềm; điện thoại là đạo cụ quy mô lớn; ánh sáng cảnh pastel sáng.
Người thật phải cùng phối cảnh/hướng sáng/shadow. Không thay key visual bằng
emoji heo hoặc khối3D chung. Scene có thể tách sky/phone/người/heo/shadow/
particle; ghi z-order và anchor khi có asset lớp thật.

## Icon

Xem icon thật của tab: có nhóm là ảnh màu, nhóm khác line/filled. Giữ viewBox,
strokeLinecap/Linejoin, tỷ lệ góc; icon mới cùng hệ có lưới/độ dày/quang học
nhất quán. Đừng trộn emoji, icon font, icon3D vào cùng hàng không có chủ đích.

## Animation đường vẽ

SVG nét thật: draw-on dashoffset, reveal mask, transform nhóm. Hatch và nét
chủ đạo tách riêng; chỉ animate nét có ý nghĩa. Raster: reveal mask hoặc dịch
cả lớp; không dùng stroke-dash cho raster. Khi nguồn là video, dùng video/poster.
Origin theo điểm tựa, biên độ nhỏ, không kéo giãn mặt. Preserve texture lúc scale.

## Manifest asset

Lưu source_url, local_path, SHA-256, kind, width/height hoặc viewBox, alpha,
source_page, role, focal_point, desktop/mobile variant, layer_order,
intended_motion và thông tin attribution/license nếu có. Vai trò suy luận gắn
nhãn. Với hình mới lưu prompt và gọi newly-created. Dữ liệu nguồn không tự
cấp phép cho sản phẩm khác; đừng gán MIT của công cụ REA lên tài sản MoMo.
