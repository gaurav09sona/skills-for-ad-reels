# Công thức animation đã khảo sát bổ sung

Bằng chứng nguồn trong `campaign-motion-facts.json`; quan sát browser trong
`campaign-observations.json`; các ảnh và bước REA trong `campaign-captures.json`.
Các giá trị source-confirmed thuộc đúng route/selector dưới đây. Mẫu CSS/JS
đi kèm là triển khai viết lại có scope, không phải source nguyên trạng của MoMo.

## 1. Không chọn engine theo thương hiệu

- Brand `/tro-thu-tai-chinh`: GSAP/ScrollTrigger/Lenis + video.
- Hồ Cá: phần tử DOM với CSS keyframes và asset raster phân lớp.
- Đấu Trường: intro CSS và reveal component motion; bundle consumer có
  `initial:{opacity:0,y:50}`, animate theo in-view, transition duration0.6s,
  delay=0.1×index, easeOut. Không chứng minh version Framer từ tên alias minify.
- Gallery: Swiper có cấu hình riêng theo consumer.
- Security hero: MP4; gradient live text là CSS.
- “10 tư duy”: dialog và cuộn dọc scroll-snap, không phải hero parallax.

Nếu dự án đã có engine khác, có thể viết cơ chế tương đương và kiểm tra hành vi;
không cài tất cả các thư viện chỉ để trang “giống MoMo”.

## 2. Hero Đấu Trường: intro và vòng lặp tách nhau

Quan sát computed style sau khi loading đã tắt:
- Mascot: snakeItem, duration4s, delay2s, infinite; CSS source có alternate.
  Keyframe50% translateY(-8px), đổi thành−4px ở max-width639px. Source còn có transition đầu vào1.1s ease-out,
  delay0.8s từ scale0/translateX(-160%) sang trạng thái bình thường.
- Túi tiền: fadeInUp0.5s, delay1.2s, một lượt, fill-mode both.
- Dòng lời dẫn: fadeInUp0.6s, delay0.8s.
- Số thưởng: zoomIn0.8s, delay1.2s, scale0.3 lên bình thường; opacity đạt1 ở50%.
- CTA: hai animation `bounceIn, playnow`, duration `0.8s, 2.5s`, delay `1.8s, 4s`,
  iteration `1, infinite`. Bounce có các mốc scale0.3 ->1.05 ->0.9 ->1.

playnow: scale1 ở0%, 1.05 ở10%,1 ở20%,1.05 ở30%,1 ở40%,1.05 ở50%,
1 ở60%, giữ1 đến100%. Có khoảng nghỉ trong chu kỳ; không thay bằng pulse đều
liên tục nếu cần clone đúng. SlideShine giữ vị trí ngoài khung đến50% rồi quét
qua từ trái sang phải ở100%; gắn với mask đúng hình khi nguồn có mask.

Tách wrapper giữ tọa độ/phối cảnh với inner intro/loop. Nếu intro và bob cùng
viết transform trên một node, chúng có thể ghi đè nhau. Trình duyệt nguồn có
quy tắc cascade cụ thể; implementation mới nên tách lớp để dự đoán được.

## 3. Hồ Cá: bob, cá xa, bubbles

Cá hero PNG: `snakeItemFish` duration2s linear, delay2s, infinite; ở50%:
`translate(0,-8px) rotateY(15deg)`. Đây là cả ảnh cá, không phải rig vây.

Bóng cá trái: width12vw max220px, ratio160/72, top90px; animation20s linear.
Nguồn đi từ margin-left:-40vw/left0 đến margin-left16vw/left100vw.
Bóng cá phải: width20vw max300px, ratio332/90, bottom100px;36s linear,delay10s;
đi từ margin-right:-70vw/right0 đến margin-right25vw/right100vw.
Nguồn dùng left/margin; nếu viết lại bằng translate cho hiệu năng thì đo lại
đường đi và thời điểm ra/vào, không gọi là sao chép nguyên CSS.

Bubbles nền:
- Source consumer tạo đúng15wrapper, mỗi wrapper chứa một bubble child.
- left=100×random+1 phần trăm; delay=8×random−5 giây, tức[-5,3).
- duration=9×random+7 giây, tức[7,16); scale child=0.6×random+0.4, tức[0.4,1).
- CSS gốc wrapper có `bubble 15s ... infinite, sideWays 4s ... infinite alternate`.
- Nhưng inline animationDuration chỉ có **một** giá trị random: theo quy tắc CSS
  danh sách, giá trị đó áp lặp cho cả hai animation. Không báo thời lượng thực
  luôn15s và4s khi computed style đã bị inline override.
- bubble đi lên−120vh; sideWays dịch margin-left0->3em. Nếu tối ưu sang
  transform, dùng wrapper cho chuyển động dọc và child/inner cho ngang/scale.
- Delay âm giúp scene đã có bóng nước ở nhiều độ cao khi bắt đầu; không đổi
  tất cả delay thành dương rồi so screenshot đầu trang.

Bubble gần cá dùng bubbleFour: scale0/translateY0 -> scale1/translateX(-0.4em)/
translateY(-100px); có các duration1–2.9s và delay khác nhau theo selector.
Trong lần đo: nhóm đầu2/1/1.8/1.7s, delay1/1.1/1.2/1.3s; nhóm khác có giá trị
2.6–2.9s. Giữ đúng nhóm, đừng gộp thành một cấu hình chung.

Khi kiểm thử, dùng seed cho implementation mới để snapshot ổn định; source
MoMo dùng Math.random. Ghi seed là công cụ QA, không phải hành vi gốc. Dọn đúng
15node đã tạo khi unmount; đừng xóa mọi node có class bubble trên toàn trang.

## 4. Reveal và tên keyframe bị trùng

`fadeInUp` ở shared stylesheet có thể đi từ32px, nhưng ở arena là10% chiều
cao phần tử. Cùng tên không đảm bảo cùng định nghĩa. `fadeInLeft/Right` trong
một số campaign bắt đầu từ±100%, thời lượng1s; đó là một đoạn dịch lớn.
Gắn namespace cho keyframes khi đưa nhiều recipe vào cùng dự án, tránh route
này đổi chuyển động route khác. Với trang mới có thể giảm biên độ, ghi rõ là đề xuất.

## 5. Security video và text shine

`textShine`2.5s ease-in-out infinite: background-position100%50% ->0%50%.
Chỉ chữ được clip gradient; giữ live text/fallback color để vẫn đọc được nếu
background-clip không hỗ trợ. Đừng animate opacity cả câu để giả hiệu ứng shine.

Hero video có poster, muted, loop, autoplay, playsinline. Video “thông tin cá
nhân” trong cùng route không có loop/autoplay. Pause video khi ra viewport/tab
ẩn; với reduce dùng poster và play chủ động trong implementation mới. Việc
source có autoplay không chứng minh source đã hỗ trợ reduced motion.

## 6. Hộp truyện “10 tư duy”

Bấm card tư duy mở dialog chứa nhiều khung ảnh dọc, không phải chỉ phóng to một
poster. Chương1 có9khung, khung cuối có link riêng. Danh mục các chương và URL
ảnh nằm trong `story-chapters.json`; không cần đoán từ tên file.

Desktop đã đo width420px, max-height=viewport−64px; một scroll region cao bằng
dialog, `snap-y snap-mandatory overflow-y-auto scroll-smooth`. Các trang ảnh
liên tiếp tạo scrollHeight bằng nhiều lần chiều cao một khung; thanh thông tin
và nút đóng nằm trong hệ lớp riêng. Mobile phải kiểm tra full-height và safe-area.

Computed animation mở: `enter`0.3s cubic-bezier(0.4,0,0.2,1). Source class có
fade-in và slide-in; đừng suy ra chỉ opacity. Escape đã đóng dialog sau pha
exit; kiểm tra sau animation kết thúc trước khi kết luận nút/keyboard không chạy.

Implementation mới cần button trigger, dialog có tên, focus trap/restore,
Escape, khóa cuộn nền có dọn dẹp và nội dung thay thế cho ảnh chứa chữ.
Không đưa QR quảng cáo toàn site vào hộp truyện mới chỉ vì nó xuất hiện trong ảnh nguồn.

## 7. Readiness và trạng thái kết chiến dịch

Một screenshot loader không phải hero bị thiếu. Trang có thể chờ tải asset,
cập nhật progress, sau đó thêm class run-animation/in-view. Thu ít nhất một
trạng thái sau khi overlay không chặn thao tác và nội dung có opacity1.
Không dùng thêm một khoảng sleep dài chung cho tất cả trang; chờ điều kiện của
đúng component khi có thể, hoặc ghi rõ khoảng quan sát hữu hạn.

Các route cũ có thể tự mở popup kết thúc/mời sang phiên mới. Đóng thông báo
thông thường khi cần đọc lớp dưới và ghi lại thao tác, không tự bấm CTA chuyển
sang flow app. Không nhầm lớp phủ kết thúc với animation chính của hero.

## 8. Dùng các helper đi kèm

`assets/momo-campaign-motion.css` có keyframe namespaced cho bob, bubbles,
intro stage và shine. `assets/momo-campaign-motion.js` tạo particles có seed,
reveal theo IntersectionObserver, xử lý media-query, visibility và cleanup.
`assets/starter/campaign-lab.html` cho thử bằng chính ảnh lớp đã khảo sát.
Các helper là reconstruction; cho exact clone vẫn đối chiếu layout/timing/source.

Helper pause theo trạng thái tab ẩn; chưa tự pause vòng lặp khi scene ra khỏi viewport.
Nếu cần hành vi đó, thêm observer riêng theo root và gộp cả hai điều kiện pause.
Gói lưu 3 khung truyện mẫu; danh mục 86 URL không đồng nghĩa có đủ ảnh offline.
