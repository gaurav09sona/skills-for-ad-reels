# Hệ thiết kế, chữ và token

## Bằng chứng

Custom property nguồn `--mobase-*` nằm trong CSS đã tải. Xem
`observed-tokens.json` cho giá trị đầy đủ, `assets/momo-tokens.css` để dùng.
Nguồn có alias font `Momo Trust Sans`, `MoMo Trusts Sans`...; chuẩn hóa về một
tên trong dự án. Phân biệt token nguồn và khuyến nghị cho nội dung mới.

## Màu nguồn

Pink 50 `#FEF1F9`, 100 `#FEE5F6`, 200 `#FECCED`, 300 `#FFA2DF`,
400 `#FE68C6`, 500 `#EB2F96`, 600 `#D42A87`, 700 `#CB0B6F`, 800 `#A70D5B`,
900 `#8B104E`.

Gray 50 `#FAF9FA`, 100 `#F5F4F5`, 200 `#E7E4E6`, 300 `#D6D1D4`,
400 `#A69BA2`, 500 `#796B73`, 600 `#574D53`, 700 `#443B41`,
800 `#292427`, 900 `#1C171A`. Gray nguồn có sắc ấm.

Màu bổ sung mức 500: blue `#429CFF`, green `#34C759`, purple `#AB55F3`,
red `#F74E57`, yellow `#FFCC00`, orange `#FA541C`.
Đây là bảng dùng chung; chọn màu theo trang, không rải tất cả lên UI.
“10 tư duy” còn có nền xanh bột/mực hồng tím của tranh; hero brand có bầu trời
xanh và nền hồng nhạt. Tập trung màu đậm ở CTA, chữ nhấn và focal point.
Một số hệ/logo cũ dùng hồng tím tối; không ép một mã “MoMo pink” lên mọi
năm/campaign. Website trắng/hồng không đồng nghĩa section nào cũng tô hồng.

## Font

- `Momo Trust Sans`: body, nav, control, mô tả; variable 300–800.
- `Momo Trust Display`: heading, tuyên ngôn; variable 100–900.
- `Momo Signature`: nhấn viết tay, 400; được khai báo trong CSS, chưa chứng
  minh là font của mọi chữ vẽ trong key visual.

Mỗi họ có Vietnamese + Latin Extended + Latin. CSS đi kèm giữ unicode-range
nguồn. Dùng font-display swap. Không tạo file riêng mỗi weight khi đã có
variable font; không fake italic nếu chưa có nguồn tương ứng. Preload subset
Latin/Việt thực sự quan trọng cho hero, tránh preload cả bộ không cần thiết.
Kiểm tra “Quản lý tài chính”, “Ưu đãi”, “Đăng ký”, “500.000₫”, “MoMo với AI”,
Ă Â Đ Ê Ô Ơ Ư và dấu ghép. Dấu tiếng Việt không được cắt bởi line-height hoặc
mask animate từng dòng quá chật.

Token size/line-height nguồn:
- xxs 10/16; xs 12/16; sm 14/20; base 16/24.
- lg 18/28; xl 20/28; 2xl 24/32; 3xl 30/36; 4xl 36/40.
- 5xl 48/1; 6xl 60/1; 7xl 72/1; 8xl 96/1; 9xl 128/1.
Line-height 1 là token, không bắt buộc mọi heading. Tôn trọng class override
và độ cao dấu của trang cụ thể.

Browser desktop khoảng 1265px đã đo:
- Body Sans 16/24 weight400, gray900.
- Nav Sans 14/20 weight700, h32, padding ngang8, radius6.
- H1 mục dịch vụ Display 30/36 weight700, pink600.
- Mô tả dưới H1 Sans 20/28 weight400, gray600.
- Tab icon 12/16; tab con 16/24 weight600.
- Hero brand Display60; class mobile36, lg48, xl60.
- Hero “10 tư duy” Display36 desktop; class mobile30.

Cho trang mới: heading dịch vụ thường 24–36px; campaign 36–60px; mô tả
16–20px; caption12–14px là khoảng khuyến nghị. Ngắt dòng theo nghĩa và bề rộng;
hard-break có chủ đích, kiểm tra cả mobile. Không dùng Display cho toàn bài dài.

## Container, nhịp và tỷ lệ

Wrapper nguồn max-width72rem=1152px, margin auto, padding1.25rem=20px;
CSS có override2rem từ min-width768px và browser desktop xác nhận32px mỗi bên.
Nguồn media context đã được kiểm tra ở stylesheet chung; sub-app có thể khác. Box-sizing border-box:
wrapper1152px với padding32px còn content1088px, không phải cộng padding ra ngoài.

Thang utility thường gặp4/8/12/16/20/24/32/40/48/56/64/80px. Section brand
source có py14 md:py20, tương ứng56->80px; hero viewport là trường hợp riêng.
Cho trang mới, cân nhắc48–80px giữa section và16–32px trong component;
đừng ép nhịp catalog dữ liệu lên storytelling.

## Radius/shadow nguồn

Radius none0, sm2, default4, md6, lg8, xl12, 2xl16, 3xl24, full9999px.
Card thường8–16; mảng campaign có thể24 hoặc biên vẽ riêng; pill cho control
mà nguồn dùng pill. Không tự bo mọi hình/section.

Small: `0 0 5px rgba(0,0,0,.02),0 2px 10px rgba(0,0,0,.06),0 0 1px rgba(0,0,0,.3)`.
Medium: `0 0 15px rgba(0,0,0,.03),0 2px 30px rgba(0,0,0,.08),0 0 1px rgba(0,0,0,.3)`.
Large: `0 0 30px rgba(0,0,0,.04),0 30px 60px rgba(0,0,0,.12),0 0 1px rgba(0,0,0,.3)`.
Border gray200 phân nhóm nhẹ; chỉ shadow lớp nổi/phần có bằng chứng. Không thêm
neon/glass blur/gradient border đồng loạt vào card.

## Áp dụng

Giữ token nguồn và override campaign tách nhau. Tailwind map màu dạng
`rgb(var(--mobase-pink-500) / <alpha-value>)`; pink500 mặc định Tailwind khác
Mobase. `font-momo-display` phải map font thật. Các alias semantic `--momo-*`
trong CSS đi kèm giúp ứng dụng framework khác mà không chép utility toàn site.
