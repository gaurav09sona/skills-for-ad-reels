# Motion: bằng chứng và tái dựng

## Phạm vi

Bundle `/tro-thu-tai-chinh` chứa GSAP/ScrollTrigger3.12.5, Lenis1.1.14, Swiper,
video MP4, CSS bounceIn/bounceOut. REA đã ghi tải trang, đợi, PageDown, đợi,
PageDown, đợi; xem rea-observations.json và ảnh assets/reference-motion/.
Đây là các trạng thái hữu hạn, không chứng minh mọi animation/mọi thiết bị.
Thấy source không đồng nghĩa đã đo hiệu quả runtime.

## Cơ chế nguồn

### Parallax

Source tạo timeline ScrollTrigger `{trigger:element,start:'top top',
end:'bottom 0%',scrub:1}`, tween yPercent mặc định10, duration1,
ease chuỗi`Power1.inOut`. Dùng alias hợp lệ trong GSAP hiện có (thường
`power1.inOut`) khi viết lại. Duration trong scrub là tỷ lệ timeline, không
phải1giây thực bất kể tốc độ cuộn.

### Headline hero

Source tính dịch từ section height và viewport, giữ chữ fixed trong đoạn đầu
rồi chuyển static với offset. Cue cuộn fade trong khoảng đầu50px.
Range tính động, không chép một số desktop cho mobile. Viết lại bằng pin có
spacing hoặc sticky nếu giữ được hành vi; so sánh trạng thái cuối và flow.

### Features/mascot

Trigger `top center+=50` thêm class`run-animation` vào mascot; features dùng
`top center`, end`+=480`, scrubtrue, class`on-view`/`run-animation`; leaveBack
gỡ class. Mascot khác dùng toggleClass`showMascot`. Phải đọc CSS class đi kèm
để biết thuộc tính nào animate; tên class không tự chứng minh keyframe.

### Card/modal

Source có scale0.9/0.15s/power2.out; nhánh khác opacity0/0.2s/power2.in rồi
nội dung opacity1/0.1s/power2.inOut; có clearProps. Modal mobile cho ảnh
opacity1+translate(0,0), duration0.3s, stagger0.2s, bắt đầu sau khoảng200ms.
Đây là consumer cụ thể, không dùng làm quy tắc cho mọi modal/card.

### Nền scene

Source đọc data-bgcolor của section và tween nền container duration1s khi vào
từ cả hai hướng. Không đổi nền bằng interval tách khỏi scroll. Kiểm tra độ
tương phản trong quá trình đổi, không chỉ hai màu đầu/cuối.

### Lenis

Source truyền smoothWheeltrue, smoothTouchtrue, syncTouchtrue, duration2,
touchMultiplier2. Một số option có thể cũ/không có hiệu lực ở implementation;
chỉ việc truyền giá trị là source-confirmed. Có ScrollTrigger.update/refresh
và raf chung. Không áp smooth scroll lên mọi trang hoặc tự hijack touch.

### CSS/video

Shared CSS có fadeInUp từ translateY2rem/opacity0, fadeInDown từ-2rem;
bounce/pulse/spin là utility, không chứng minh đang dùng ở mọi route.
BounceIn riêng brand đi từ scale0.3/opacity0 đến scale1.
Nguồn có video loop/muted/playsinline; features có autoplay, slide khác không
nhất thiết autoplay. MP4 không phải Lottie; dùng poster và loại media thật.

## Motion spec

Ghi cho mỗi hiệu ứng:
```
name, source_url, evidence_level,
trigger, targets, from, to, duration_ms, ease,
scroll_start, scroll_end, scrub, pin,
enter, leave, enter_back, leave_back,
mobile_behavior, reduced_motion_behavior, media_dependency
```
Chưa đo thì để unknown/null. GSAP/CSS thường dùng giây, spec dùng ms phải đổi
đơn vị; không nhầm0.3s thành0.3ms. Phân biệt animation theo thời gian và theo
progress cuộn. Record nào có giá trị đề xuất phải ghi recommended.

## Chuyển động cho trang mới

Đây là recommended, không phải số đo nguồn:
- Control/hover120–180ms, dịch0–2px hoặc đổi màu nhẹ.
- Reveal400–650ms, translateY16–32px, opacity0->1.
- Stagger nhóm60–100ms; tránh chờ từng card hoàn tất rồi mới hiện card kế.
- Float trang trí6–12px, chu kỳ3–5s, ease in-out, chỉ1–3điểm nhấn.
- Parallax lớp nền/focal/foreground, biên độ nhỏ, không làm target bấm chạy trốn.
- Draw-on SVG pathLength1, dasharray1, dashoffset1->0,600–1000ms/nét;
  delay theo ý nghĩa, không animate tất cả hatch.
- Không nhấp nháy/di chuyển số tiền hoặc thông tin quan trọng khi người dùng đọc.

## Kiến trúc

`assets/momo-motion.ts` dùng GSAP+ScrollTrigger theo scope component. Giữ
framework và version dự án; không bắt hạ/nâng để trùng version khảo sát.
React dùng ref/lifecycle thích hợp SSR và return cleanup; Vue/Svelte tương tự.
Timeline thuộc component nào được component đó dọn. Dùng context/matchMedia
và revert; không kill mọi ScrollTrigger toàn app.
Lenis nếu dùng chỉ có1instance ở app shell,1đường raf; teardown listener/ticker
đúng chủ sở hữu. Không gỡ global GSAP updateRoot theo source của site khác.
Refresh sau font/ảnh/layout sẵn sàng và resize thật, không refresh mỗi frame.

Chuyển động thường xuyên dùng transform/opacity. Tách wrapper layout với inner
animation để transform không đè căn chỉnh. Cẩn thận pin bên trong ancestor có
transform. Will-change chỉ khi cần; không đọc rect/ghi style cho hàng trăm con
trong cùng scroll event. Không đổi top/height liên tục để mô phỏng tween đơn giản.

## Progressive enhancement/reduced motion

HTML đọc được trước JS. Chỉ giấu để reveal sau khi init thành công; nếu init
lỗi, trả trạng thái visible. Reduced-motion: bỏ pin/parallax/float, cho nội dung
trạng thái cuối, poster thay autoplay, có play chủ động. Giữ focus/navigation.
Touch không phụ thuộc hover; test vuốt nhanh/đổi hướng. Video pause ngoài
viewport, catch play rejection, không tự có âm thanh, giữ ratio trước khi tải.
Khi media query đổi runtime, revert/init lại có scope, không để style opacity0.

## Kiểm tra

Xem đầu/25/50/75/cuối scene và cuộn ngược; so điểm bắt đầu/kết thúc, khoảng
cuộn, crop, tốc độ tương đối các lớp, trạng thái cuối. Test reload giữa trang,
back/forward, resize, font chậm, ảnh lỗi và reduce. Screenshot không đủ kết
luận chuyển động giống. Dùng cùng viewport/DPR nếu pixel compare.
