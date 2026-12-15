---
name: design-momo
description: >-
  Thiết kế, dựng lại và tinh chỉnh website hoặc landing page theo MoMo (momo.vn):
  font MoMo Trust, hệ màu Mobase, bố cục responsive, minh họa nét vẽ tay hoặc 3D,
  animation CSS/GSAP, video, truyện cuộn dọc và tương tác. Dùng khi yêu cầu design MoMo,
  giống MoMo, clone giao diện MoMo, landing page chuyển động kiểu MoMo, hoặc
  cung cấp URL MoMo để tái tạo. Có quy trình REA để kiểm tra nguồn. Không dùng
  cho tích hợp API thanh toán thuần backend hoặc câu hỏi sử dụng dịch vụ.
---

# Design MoMo

Tạo giao diện có độ tương đồng cao với đúng trang MoMo được chọn: hình khối,
kiểu chữ, nhịp bố cục, minh họa và hành vi chuyển động. Tài liệu được rút từ
HTML/CSS/JavaScript công khai, quan sát browser và khảo sát REA ngày 04/12/2026.
Đây là bộ hướng dẫn tái dựng, không phải tài liệu nội bộ của MoMo.

## Chọn đúng họ thiết kế

Nếu có URL, lấy URL đó làm chuẩn ưu tiên. Nếu chỉ nói “kiểu MoMo”, chọn họ phù
hợp mục đích rồi triển khai; không cần hỏi lại các lựa chọn nhỏ.

- Website dịch vụ/ưu đãi/tài chính: khung Mobase trắng/hồng, header gọn, hero
  có ảnh, tab dịch vụ, card, hướng dẫn và FAQ.
- Brand storytelling như `/tro-thu-tai-chinh`: scene lớn, ảnh 3D/video, chữ
  Display, phối lớp và animation theo cuộn.
- Giáo dục như `/10-tu-duy-tai-chinh`: tranh mực hồng có hatch, nền pastel
  xanh/hồng, câu chữ ngắn và minh họa ẩn dụ.
- Campaign như `/bonbon`: key visual riêng, asset cắt lớp, nhiệm vụ/phần
  thưởng và picture desktop/mobile.
- Game nhiều lớp như `/ho-ca-bac-ty`, `/dau-truong-momo`: CSS keyframes, asset
  trong suốt, nhịp intro/loop và bố cục mobile riêng.
- Nét đen nền trắng như `/cung-hoc-an-toan-bao-mat`, đảo pastel như `/bao-ve-dao`:
  chọn đúng họ nét vẽ, không áp hatch hồng cho tất cả.
- Bảo mật nền tối như `/an-toan-bao-mat`: video3D hồng, live text trắng/gradient.
- Cinema, du lịch, nhà xe, quyên góp: giữ đặc điểm ngành của đúng trang đó.

Đừng biến mọi brief thành một trang màu hồng với nhiều khối bo tròn. Khi clone
chính xác, giữ cấu trúc nguồn; khi làm mới, giữ ngôn ngữ hình ảnh phù hợp và
nội dung người dùng yêu cầu.

## Tài liệu cần đọc

Luôn đọc [hệ thiết kế](references/design-system.md) và
[bố cục/thành phần](references/layout-and-components.md).

- Có animation/storytelling: đọc [motion](references/motion.md). Với chiến dịch/game,
  đọc [công thức đã đo](references/animation-recipes.md) và chọn cơ chế CSS,
  component motion, GSAP, video hoặc scroll-snap đúng nguồn.
- Dựng một campaign cụ thể: đọc [playbook](references/campaign-playbook.md).
- Có tranh/icon/mascot/đường vẽ: đọc [minh họa](references/illustration.md) và
  xem ảnh thực trong `assets/reference-images/`. Các họ bổ sung được mô tả trong
  [phân loại nét vẽ](references/illustration-families.md); tra asset bằng
  `scripts/query_assets.py` và xem `assets/campaign-reference/`.
- Có URL mới hoặc cần sát bản gốc: đọc [REA](references/rea-workflow.md), tra
  [danh mục trang](references/page-catalog.md) và [nguồn](references/sources.md).
- Trước bàn giao: đọc [kiểm tra chất lượng](references/quality.md).
- Xem [ví dụ](references/examples.md) khi cần chọn hướng theo brief.

Tra JSON lớn có chọn lọc; không tải toàn bộ danh mục URL vào ngữ cảnh.

## Quy trình

### 1. Khóa tham chiếu

Xác định URL/họ trang, đối tượng, nội dung, CTA và mức tương đồng. Lập scene/
section map: thứ tự, nền, độ rộng/cao, lưới, breakpoint, asset và hành vi.
Quan sát desktop/mobile, trạng thái tương tác liên quan; dùng snapshot đóng
gói nếu nguồn đã đổi hoặc không truy cập được.

Dùng ba nhãn trong ghi chú: `observed` (đã đo/đã thấy), `source-confirmed`
(thấy trong mã phát hành), `recommended` (đề xuất/ước lượng). Thư viện có trong
bundle không chứng minh mọi trang hoặc mọi phần tử đang dùng nó.

### 2. Chốt asset/token

Dùng `assets/momo-tokens.css` và `assets/momo-fonts.css` làm nền. Chép cả
`fonts/` cạnh CSS hoặc sửa đường dẫn tương đối có chủ đích. Font chia subset:
phải giữ Latin + Latin Extended + Vietnamese; một file Vietnamese có thể
không chứa chữ Latin cơ bản, dẫn tới fallback và sai hình dáng chữ.

Tra `assets/asset-manifest.json` cho URL gốc/hash/tên file. Giữ tỷ lệ, alpha,
điểm neo và đúng biến thể mobile/desktop. Asset nguồn là tài sản tham chiếu
MoMo; tách với asset tự tạo của sản phẩm mới và giữ xuất xứ. Không gán giấy
phép MIT của REA cho font hoặc tranh MoMo.

### 3. Khớp khung tĩnh

Khớp font, container, lưới, khoảng trắng, key visual trước khi thêm motion.
Giữ framework/quy ước dự án. Dùng HTML semantic, CTA là button/link thật;
không đặt mọi nội dung trong một ảnh lớn. Chữ baked-in của poster vẫn cần
nội dung truy cập được tương ứng.

Có thể khởi đầu trang mới từ `assets/starter/landing.html`; thử các lớp campaign
ở `assets/starter/campaign-lab.html`. Đây là mã mẫu tạo
mới, không phải bản clone hoàn chỉnh của momo.vn.

### 4. Tái dựng chuyển động

Ghi trigger, target, from/to, duration/ease, scroll start/end, scrub/pin,
cuộn ngược, mobile, reduced motion và phụ thuộc media cho từng hiệu ứng.
Dùng `assets/momo-motion.ts` cho GSAP theo scope component. GSAP/ScrollTrigger
cho timeline cuộn; CSS/Web Animations cho phản hồi nhỏ; video thật khi nguồn
là video. Không đổi video thành parallax rồi tuyên bố giống nguyên bản.

Với thư viện poster kiểu “10 tư duy”, tái tạo dialog/scroll-snap và chuỗi khung
ảnh bên trong, không chỉ mở lớn thumbnail. `references/story-chapters.json`
giữ cấu trúc và URL các chương.

Không sao chép việc gỡ global GSAP ticker hoặc kill mọi ScrollTrigger từ
bundle: các cơ chế đó phụ thuộc kiến trúc toàn trang và có thể phá phần khác.

### 5. So sánh và bàn giao

Kiểm tra 390, 768, 1280, 1440 CSS px và viewport nguồn nếu cần. So sánh đầu,
giữa, cuối trang; ít nhất một trạng thái trước/sau cho tương tác chính.
Motion cần xem cả chuỗi và cuộn ngược, không chỉ một ảnh cuối.
Sửa theo tác động: font -> layout -> key visual -> màu -> motion -> chi tiết.
Báo phần đã kiểm tra, phần thay thế và phần chưa kiểm chứng. Không tuyên bố
“mọi trang”/“pixel perfect” chỉ từ một sitemap hoặc một screenshot.

## Dấu hiệu đã xác nhận

- Sans cho body 16/24; Display cho heading; Signature cho nhấn viết tay.
- Sans variable 300–800; Display 100–900; Signature 400.
- Mobase pink-500 `#EB2F96`, pink-600 `#D42A87`, pink-700 `#CB0B6F`.
- Gray-900 `#1C171A`, gray-600 `#574D53`.
- Wrapper max-width 72rem; padding 20px, desktop đo được 32px.
- Header trang chủ sticky 64px; nav 14/20 bold, cao 32px, radius 6px.
- H1 mục dịch vụ đo được 30/36px; hero brand 60px ở viewport khoảng 1280px.
- Bundle brand có GSAP/ScrollTrigger 3.12.5, Lenis 1.1.14, Swiper, MP4.
  Đây là phiên bản ghi nhận, không phải yêu cầu cài đúng version cho mọi dự án.

Các trang cũ có thể đã kết thúc hoặc đổi phiên. Phân biệt artwork còn truy cập
được, CSS còn tồn tại và animation thực sự đang chạy; ghi readiness/overlay và
trạng thái chiến dịch trong bằng chứng. Đọc phạm vi mới nhất ở sources.md.

## Hoàn thành khi

Đúng họ thiết kế, nội dung/CTA hoạt động, font/asset tải được, mobile không
tràn ngang, animation có cleanup/reduced motion, kết quả được đối chiếu với
nguồn ở những trạng thái đã cam kết.
