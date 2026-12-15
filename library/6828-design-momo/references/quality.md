# Kiểm tra trước bàn giao

## Độ giống

Cùng URL, viewport, DPR, scroll offset, tab/slide/FAQ state và font-ready.
Banner/video/quảng cáo đổi theo thời gian: dùng snapshot asset tương ứng.
Sửa ưu tiên: font/linebreak -> container/section/gutter -> silhouette/vị trí/
crop key visual -> nền/màu/texture -> motion -> radius/border/shadow/icon.
Nếu image diff, xem overlay và nguyên nhân, không chỉ score vì antialiasing/
DPR/video frame có thể làm nhiễu.

## Functional và ngữ nghĩa

CTA đúng đích, link/button đúng loại; tab đổi panel; menu/carousel/FAQ dùng
keyboard/touch; Escape đóng lớp, focus về trigger, hidden panel không nhận
focus. Không tạo flow giao dịch chỉ để demo có vẻ đầy đủ.
Alt có nghĩa với ảnh nội dung; trang trí alt rỗng/aria-hidden; heading/landmark/
label đúng. Chữ nhỏ hồng trên pastel và button phải đủ tương phản thực tế.

## Font/asset

Font đủ subset, được áp, không fallback Latin hoặc dấu Việt, không fake bold.
Ảnh không méo, alpha đúng, không crop mất chữ vẽ sẵn, đủ resolution, logo giữ
tỷ lệ. Width/height hoặc aspect-ratio giữ layout khi tải chậm. Asset mới/nguồn
phân biệt được. Kiểm tra live text không trùng với chữ đã có trong poster.

## Responsive

390/768/1280/1440px; không tràn ngang document, kể cả decoration transformed.
Cuộn ngang chỉ trong vùng có chủ ý. Không cắt dấu/đơn chữ, sticky không che
control. Picture mobile đúng; heading dài và zoom vẫn đọc được. Không giấu
lỗi overflow bằng hidden toàn body.

## Motion

Cuộn xuống/lên/nhanh, resize/orientation, reload giữa trang, back/forward.
Không init nhân đôi, không leak raf/ticker/listener, không kill phần khác.
JS lỗi vẫn đọc được; reduce bỏ pin/parallax/float và autoplay, có poster/play
chủ động. Source-confirmed gắn đúng URL/selector; biến duration trong vendor
không phải timing hero.5 bước capture không chứng minh mọi animation.

## Hiệu năng

Video dưới fold tải khi cần, có poster nhẹ, pause ngoài viewport; không tự
âm thanh. Preload font quan trọng, lazy-load ảnh dưới; giữ kích thước media.
Chủ yếu transform/opacity; không đọc/ghi layout liên tục trên scroll.

## Bàn giao

Nêu đã xây gì, cách chạy, font/asset dùng, viewport/trạng thái đã kiểm tra,
phần thay thế/chưa kiểm chứng. Thiếu artwork/layer thì ghi giới hạn cụ thể và
giải pháp gần nhất; không tuyên bố khôi phục hoàn toàn source hoặc pixel perfect.
