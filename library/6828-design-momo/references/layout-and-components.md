# Bố cục, thành phần và responsive

## Chọn cấu trúc

MoMo có nhiều ứng dụng Next.js dưới các base path. Cùng tên class không đảm
bảo cùng implementation. Chọn1–2 trang chuẩn gần brief, tra page-catalog.md.

## Trang chủ/dịch vụ

Thứ tự trang chủ quan sát: header sticky -> hero carousel -> heading/mô tả
 dịch vụ -> tab danh mục icon -> tab dịch vụ con với ảnh/mô tả/CTA -> tin mới
-> ưu đãi -> cụm giá trị/điện thoại -> hướng dẫn onboarding -> blog -> an toàn
bảo mật -> footer nhiều nhóm. Không phải landing page nào cũng cần đủ các mục.

Hero trang chủ dùng banner ảnh, có slide chứa chữ/CTA vẽ sẵn trong artwork.
Có asset tên1920x740; xác minh kích thước ảnh thực trước khi áp tỷ lệ.
Tại viewport khoảng1265px, banner sau header64px cao khoảng488px. Mũi tên tròn
trắng có shadow, dot ở đáy. QR quảng cáo nổi bên phải là lớp chiến dịch toàn
site, không phải nội dung cố định của mọi hero.

Khung dịch vụ: heading giữa, mô tả ngắn, dải tab icon đều, active hồng. Panel
con có hai cột ảnh/lợi ích, mobile xếp dọc. Giữ thứ tự đọc hợp lý trong DOM.
Trang product có thể dùng hero hai cột -> lợi ích -> hướng dẫn -> ưu đãi -> đối tác
-> FAQ -> CTA tải app. Khi clone giữ nguồn; làm mới chọn phần phục vụ quyết định.

## Brand `/tro-thu-tai-chinh`

Hero có bầu trời pastel, điện thoại/khinh khí cầu ở phải, người thật và heo3D,
headline ở trái, AI màu gradient. Header rút gọn logo, khác nav trang chủ.
Có cue cuộn xuống. Tiếp theo: scene features/video -> tuyên ngôn -> mascot/câu
chuyện ->5 nhóm tiện ích -> video AI theo nhóm ->2 mảng kết câu chuyện.
Giữ chuyển nền, chiều sâu và scene; không biến thành grid card SaaS đều nhau.
Hero chữ và hình là lớp riêng. Đọc motion.md trước khi dùng fixed/pin.

## Giáo dục `/10-tu-duy-tai-chinh`

Logo tối giản đầu trang. Hero nền xanh bột, Display hồng bên trái, tranh mực
hồng lớn bên phải. Sau lời mở đầu là10 mục, mỗi mục có tên và tranh poster.
Tranh hatch/halftone với ẩn dụ tài chính; không thay bằng10 icon outline chung.
Poster có chữ bên trong không nên crop giữa mất nội dung.

## Campaign/game `/bonbon`

Artwork chứa phần lớn ngôn ngữ bố cục. Dùng picture/source theo media; giữ lớp
nền, chữ vẽ, nhân vật, vật phẩm, đường đi và card nhiệm vụ độc lập nếu có lớp.
Trang cũ có thể nằm trong shell mới: ghi thời điểm snapshot để tránh trộn phiên
bản. Vùng click vẫn là button/link thật với hit area và label đúng.

## Các họ khác

- Cinema: poster dọc, lịch/ngày/địa điểm, rạp/phim, card ảnh đậm.
- Nhà xe/du lịch: bộ lọc/tìm kiếm, danh mục, thông tin hãng. Hàng nghìn URL
  thường dùng chung template, không phải hàng nghìn hệ thiết kế.
- Nhân Ái/Heo Đất: câu chuyện, ảnh thật, tiến độ, card dự án, CTA quyên góp.
  Số tiền/trạng thái là dữ liệu, cần giữ nghĩa và độ dễ đọc.
- Blog/tin: breadcrumb, title, metadata, cover, body đọc được, bài liên quan.
- Hỏi đáp/hướng dẫn: nhóm chủ đề, accordion/search, step và ảnh điện thoại.
- Tài chính/bảo hiểm/giao thông: có sub-app/CSS riêng. Dựng frontend theo brief;
  đừng tự thêm thu thập định danh hay thao tác tài chính khi chỉ được yêu cầu UI.

## Header và nav

Trang chủ64px, sticky top0, nền trắng, shadow/border nhẹ, wrapper1152px.
Logo trái, nav14/20bold, search phải. Menu nhiều cấp cần pointer/keyboard;
mobile menu có Escape, focus về trigger, cuộn riêng. Brand header có thể chỉ
logo theo nguồn. Không ép nav toàn site lên mọi campaign.

## Button/link

Khớp solid/outline/ghost. Nav ghost đo được h32/r6; CTA nội dung thường lớn
hơn, khuyến nghị vùng bấm44–48px cho trang mới. Primary hồng với chữ tương phản;
hover đổi màu/nhấn sáng nhẹ; focus ring rõ. Loading không đổi width; disabled
có trạng thái dễ hiểu. Label tiếng Việt ngắn, cụ thể và đúng hành động.

## Card và ảnh

Card tin: ảnh ngang, title2–3dòng, metadata xám; campaign có thể là artwork;
phim dùng poster dọc. Không ép mọi ảnh vuông. Object-fit cover cho thumbnail/
ảnh chụp; contain cho tranh trong suốt và mockup cần giữ đủ hình. Radius8–16
hoặc theo nguồn, không phóng khoảng trắng đến mất density.

## Tab/carousel

Active rõ qua màu/underline/nền đúng nguồn. Tablist liên kết panel, hỗ trợ
bàn phím. Dải icon/poster mobile cuộn ngang có dấu hiệu còn nội dung.
Carousel có next/prev; tốc độ/autoplay lấy đúng source khi cần clone, không gọi
mặc định thư viện là thông số MoMo. Không auto-scroll control cần đọc liên tục.

## FAQ, stepper và QR

FAQ button+aria-expanded, tránh nhảy layout bất ngờ. Stepper số/tên/ảnh điện
thoại đồng bộ khi đổi bước. QR của sản phẩm mới phải dẫn đích mới thật; đừng
chép QR MoMo chỉ để giống. Lớp QR nổi có nút đóng và margin mép, không che CTA.

## Footer

Clone giữ nhóm/density/căn cột của nguồn. Sản phẩm mới dùng tên/địa chỉ/link
được cung cấp; không chép hotline hoặc pháp nhân MoMo làm filler.

## Responsive

Ngưỡng utility phổ biến640/768/1024/1280/1536px; xác minh CSS route trước khi
nói đó là ngưỡng chính xác của thành phần.
- 390px: một cột, gutter20, ảnh mobile riêng; tránh chữ đơn độc/cắt dấu.
- 768px: có thểhai cột, kiểm tra vùng chữ và tranh không chồng.
- 1280px: wrapper1152 border-box; content1088 ở padding32.
- 1440px: giữ độ dài dòng; full-bleed hero có thể vượt wrapper nhưng text bám lưới.

Dùng minmax(0,1fr), min-width0 cho flex/grid, aspect-ratio và kích thước ảnh.
Hạn chế fixed-height nội dung; clamp thích hợp trang mới, giữ size/breakpoint
nguồn nếu clone URL cụ thể. Tránh overflow hidden toàn body để che lỗi tràn.
