# Landing page chiến dịch: chọn họ và dựng đúng cấu trúc

Đọc cùng `animation-recipes.md`, `illustration-families.md` và dữ liệu
`campaign-layout-facts.json`. Mọi kết luận dưới đây thuộc snapshot 04/12/2026.
Có trang còn key visual nhưng đã đổi sang thông báo kết thúc; không suy ra trạng
thái chiến dịch từ tên route hoặc phần CSS còn sót lại.

## Hồ Cá Bạc Tỷ — `/ho-ca-bac-ty`

Họ: thế giới game dưới nước, xanh sâu, sinh vật 3D bóng mềm, chữ tiêu đề có khối.
Desktop hero phủ khung nhìn: ánh sáng từ mặt nước trên, rìa tối, san hô hai bên;
logo/điện thoại/cá vàng/tiền ở tâm; mô tả và cue cuộn dưới. Header chiến dịch
và CTA nổi là lớp khác. Mobile dùng bố cục cao, không chỉ crop giữa ảnh ngang.

Nguồn thực sự có các PNG trong suốt riêng: chữ, nước bắn, cá vàng, điện thoại,
đồng tiền. Cá chính chuyển động cả PNG; không có bằng chứng phần vây/đuôi của
PNG này được tách ra thành xương. Những bóng cá chạy ngang và bong bóng là
các phần tử DOM/CSS bổ sung. Giữ z-order: nền -> cá xa/bubble -> chữ/phone ->
cá chính/nước -> tiền foreground -> CTA/text. Quan hệ chính xác xem CSS của
route và ảnh REA; thứ tự trên là sơ đồ triển khai, không khẳng định tên layer gốc.

Để dựng mới: đặt scene tĩnh hoàn chỉnh trước, rồi thêm bob của cá, bubbles và
shadow fish. Các đường đi phải nằm sau chữ và không chặn pointer. Không biến
scene thành video nếu brief yêu cầu chỉnh từng asset.

## Đấu Trường MoMo — `/dau-truong-momo`

Họ: sân khấu pastel hồng/xanh, phối cảnh hội tụ, mây/khối kiến trúc dạng nét
vẽ và hatching, mascot cùng túi tiền có cảm giác khối. Header 64px, key visual
ngang, dưới là nội dung dịch vụ/hướng dẫn/FAQ. Hình tiêu đề và số tiền lớn là
asset có chữ, không phải toàn bộ được tạo bằng live text/font Display.

Đã thu được background desktop **1920×740** và mobile **1200×1440** cùng năm
PNG background-image riêng. Khung desktop dùng aspect-ratio 1920/740.
Các vị trí sau là source-confirmed, tính theo khung desktop:

- Mascot: width=383/1920×100%, top=28.5%, left=16.5%, aspect-ratio=381/372.
- Túi tiền: width=349/1920×100%, top=27%, left=65.3%, ratio=349/386.
- Dòng lời dẫn: width=485/1920×100%, top=34%, left=36.5%, ratio=452/43.
- Số thưởng: width=609/1920×100%, top=43.5%, left=33.5%, ratio=564/111.
- CTA vẽ: width=300/1920×100%, top=62.5%, left=41.6%, ratio=300/85.

Giữ khác biệt width utility và aspect-ratio của từng asset; đừng tự sửa hai bộ
số về cùng một tỷ lệ. Đặt phần tử layout ngoài, inner transform bên trong.
Mobile đến639px dùng canvas750/900 (cùng tỷ lệ với file1200×1440).
Nguồn override: mascot width267/750, top52.5%, left12.5%, z-index1; túi tiền
width322/750, top43.5%, left40.5%; lời dẫn width330/750, top21%, left28.5%;
số thưởng width410/750, top26.5%, left23.5%; CTA width239/750, top36.5%,
left34.5%. Bob mobile chỉ−4px, desktop−8px. Không áp tọa độ desktop lên mobile.
Một source có background-image thì chỉ đọc `<img>` sẽ bỏ sót lớp hero quan trọng.

Source có reveal bằng component motion (opacity/y, xem recipe), CSS intro lệch
nhịp, bob liên tục và pulse CTA. Không mặc định đây là GSAP.

## Đấu Trường Tri Thức — `/dau-truong-tri-thuc`

Lúc khảo sát có key visual cũ và một dialog thông báo phiên Đấu Trường MoMo mới.
Khảo sát đã ghi nhận cả lớp mờ/dialog; không dùng ảnh này để chứng minh nội dung
đằng sau đang tương tác đầy đủ. Cùng họ sân khấu, nhiều keyframe kế thừa trong
stylesheet, nhưng CSS có định nghĩa không chứng minh tất cả đang chạy.

## Bảo Vệ Đảo — `/bao-ve-dao`

Hero là tranh đảo/lâu đài dưới vòm khiên lục giác, nét đen/nâu mềm, màu xanh
sage và hồng nhạt, mây vẽ tay, chim biển và texture giấy. Hero desktop/mobile
là asset khác nhau; chữ trong tranh là baked-in. Dưới hero có bố cục giải thích
hai cột, lợi ích, bước học/chơi, thông tin tướng AI và hỏi đáp.

DOM có reveal trái/phải/fade-up 1s; không có bằng chứng cổng thành, chim và mây
trong JPG hero đang chuyển động tách riêng. Tái dựng đúng nguồn dùng tranh tĩnh
và reveal section. Muốn thêm chuyển động mới, tạo asset phân lớp mới và gắn nhãn
recommended thay vì tuyên bố đã khôi phục lớp từ JPG.

## Cùng học An Toàn Bảo Mật — `/cung-hoc-an-toan-bao-mat`

Họ: nét outline đen trên nền trắng, chỉ nhấn magenta; nhân vật trẻ giản lược,
két sắt/xích/camera/điện thoại làm ẩn dụ. Header magenta, chữ trắng. Hero rộng
có câu chữ ở trái và nhóm nhân vật ở phải, viền mảnh bo quanh một phần bố cục.
Sau đó là lời mở đầu, chuỗi bài học, đối tác và các mảng tính năng.

Đừng áp texture hatching hồng dày của “10 tư duy” lên họ này. Nhìn đường contour,
khoảng trắng và cách dùng một màu nhấn. Gallery trong source có main slider và
thumbnail desktop; autoplay delay4000ms, disableOnInteraction=false, navigation,
pagination clickable. Sự có mặt của component trong source cần đối chiếu việc
section cụ thể có được render; không gán autoplay cho mọi thẻ bài học.

## An toàn bảo mật — `/an-toan-bao-mat`

Họ: nền gần đen, text trắng, shield/điện thoại 3D hồng phát sáng, viền ribbon có
pattern. Desktop headline trái và video phải; mobile video trên, chữ dưới.
Headline desktop đo được 60px, các heading mục 36px ở viewport khảo sát.
Chữ nhấn gradient có textShine 2.5s; hero là MP4 thật với poster, autoplay,
muted, loop, playsinline. Một video nội dung khác không có loop/autoplay;
không sao chép thuộc tính của hero cho tất cả video.

Dưới hero: quyền riêng tư -> tab giải pháp/tình huống -> công nghệ -> thống kê/
đối tác -> quy chuẩn -> bản tin -> FAQ -> quiz -> hỗ trợ. Đã thao tác tab Cảnh
giác và xác nhận aria-selected/panel đổi. Skill này chỉ mô tả hình thức; những
phát biểu bảo mật hoặc số liệu của MoMo không tự trở thành nội dung sản phẩm mới.

## Lắc Xì — `/lac-xi`, `/lac-xi/gioi-thieu`

Snapshot là mùa 2026, nền vàng ấm, đỏ/hồng và vật phẩm 3D lễ hội. Hero có các
biến thể desktop/mobile rõ ràng, dưới là intro, nhóm giải thưởng và hướng dẫn.
Không tìm được keyframe inline ở lần đọc này; đừng tự khẳng định mascot đang
được animate chỉ vì tranh sinh động. Đọc cả chunk consumer: route entry chỉ
vài trăm byte có thể chỉ chuyển tiếp tới module số ở chunk khác.
`/lac-xi-2024` và `/lac-xi-2025` trả404 trong khảo sát, không phải bộ mẫu đang hoạt động.

## Kho Báu Biển Xanh, Tài Chính Du Ký

`/kho-bau-bien-xanh` đã thành trang cảm ơn năm2024: màu cyan, kho báu/sinh vật
biển/mascot3D. `/tai-chinh-du-ky` cũng là trang cảm ơn: phong cảnh xanh, núi,
bản đồ/đồng tiền và nhân vật game. Dùng làm tham chiếu ngôn ngữ artwork và
thành phần kết chiến dịch; không dựng lại trạng thái chiến dịch đang mở chỉ từ
CSS cũ còn tồn tại. Các số liệu/thời gian nằm trong ảnh phải khớp snapshot cần clone.

## MoMo Nhà Mình — `/momo-nha-minh`

Họ editorial đa sắc: gia đình contour rõ, mảng xanh dương/xanh lá/hồng, hatch
và chấm in ở một số vật thể, phông cảnh nhà cửa giản lược. Hero là carousel có
artwork, phần dưới là các tính năng gia đình, step/how-to. Không dùng stock-photo
ngẫu nhiên nếu brief muốn đúng ngôn ngữ này. Cùng là nét vẽ tay nhưng bảng màu
và mật độ cảnh khác “10 tư duy”.

## The Next KOC — `/the-next-koc`

Họ editorial tối: ảnh người thật đen trắng, typography chữ hoa lớn, accent hồng,
key visual cho cuộc thi. Snapshot có dialog “Chương trình đã kết thúc”. Đây là
một họ khác với mascot game hoặc tranh mực hồng; đừng ép cả website vào một mẫu.

## Hợp đồng tái dựng

Mỗi case giữ URL, ngày, trạng thái chiến dịch, source hash, desktop/mobile asset,
canvas ratio, layer anchors, media kind, trigger/timing và phạm vi đã kiểm chứng.
Dựng trạng thái tĩnh đúng trước, sau đó intro -> ambient loop -> tương tác.
Không để preloader che trang vô hạn nếu một asset không tải được. Khi làm sản
phẩm mới, thay nội dung/CTA/QR/thời gian bằng dữ liệu của sản phẩm đó.
