# Các họ minh họa MoMo đã đối chiếu

Đừng áp một công thức “nét MoMo” lên mọi chiến dịch. Chọn theo URL, chất liệu,
mật độ nét và mục đích. Tra file thật bằng `python scripts/query_assets.py
"bao-ve-dao" --limit 6`, sau đó dùng view_image xem file trả về. Dữ liệu đầy đủ
ở `campaign-assets.json`; ảnh đóng gói nằm trong `assets/campaign-reference/`.

## A. Editorial hatch hồng — “10 tư duy tài chính”

Đã xem hero, poster và khung truyện bên trong dialog. Mực hồng tím, hatch theo
hình khối, halftone/chấm in ở bóng, vùng trắng/hồng phấn thoáng. Một accent xanh
cho tiền hoặc mảng nền xanh bột; nhân vật giản lược nhưng tư thế kể chuyện.
Khung truyện dùng tranh và câu chữ có nhấn vài từ hồng, không phải chỉ minh họa
đứng riêng. Chapter1 có cấu trúc câu hỏi -> nhận định -> gợi mở -> gợi ý/CTA;
chỉ gọi đây là cấu trúc đã thấy ở chương đó, không áp lên mọi chương.

Khi tạo mới: chọn một ẩn dụ gắn trực tiếp nội dung. Giữ mặt/tay đủ sáng, texture
ở khối/bóng; tránh phủ noise lên toàn ảnh. Nếu cần anim tay/đồng tiền, tạo layer
mới; PNG của nguồn không cung cấp rig. Danh mục10chương và các ảnh body được
trích trực tiếp từ __NEXT_DATA__, lưu ở `story-chapters.json`.

Prompt mẫu tạo mới: “Minh họa biên tập về [ẩn dụ], mực hồng tím, contour mềm,
hatch cong theo khối, halftone in lụa, nền pastel thoáng, nhân vật biểu cảm,
chừa khoảng cho headline live, không chữ trong ảnh.”

## B. Outline đen trên nền trắng — “Cùng học An Toàn Bảo Mật”

Hero có hai người trẻ dùng điện thoại, két sắt/xích/camera và khung viền mảnh;
ảnh mở đầu có nhân vật chỉ tay cạnh khiên/ổ khóa. Nét đen mảnh nhưng rõ, hình
phẳng và ít màu, magenta là điểm nhấn. Độ trống của nền trắng là thành phần
chính. Có mảng tóc/đồ đậm làm tương phản, không cần hatch dày hay giả3D.

Đây là trường hợp nét đen **đúng với nguồn**. Hướng dẫn tránh outline đen chung
ở tài liệu hệ hatch hồng chỉ áp cho họA, không phải cấm nét đen toàn skill.
Muốn đúng họB: ưu tiên silhouette, biểu cảm, đường contour và vị trí màu nhấn;
không dùng gradient kim loại, neon hoặc phông cảnh quá chi tiết.

Prompt tạo mới: “Tranh biên tập contour đen trên nền trắng, nhân vật trẻ Việt
Nam giản lược, [đạo cụ ẩn dụ], đường nét rõ và mảnh, chỉ một accent magenta,
vùng trắng rộng, mảng tóc đen, không chữ, không3D.”

## C. Bản đồ/đảo pastel — “Bảo Vệ Đảo”

Hero là tranh phong cảnh: lâu đài trên đảo, cây/nhân vật nhỏ, khiên vòm lục giác,
mây và chim. Nét viền hơi không đều, gần bút mực/chì; xanh sage/olive, hồng đất,
kem, texture giấy/lớp màu nhẹ. Các hình phụ như túi tiền/quiz dùng contour dày
hơn và mảng phẳng, nên đừng giả định mọi asset trong cùng trang cùng độ dày nét.

Bố cục panorama phải giữ điểm tụ và khoảng trời. Mobile có bản crop/biến thể
cao riêng. JPG hero gồm cả cảnh và chữ baked-in: đó là một lớp raster. Không
tự tách chim/mây/vòm khiên bằng CSS và gọi là layer đã khôi phục. Nếu người
dùng muốn hoạt họa cảnh mới, vẽ tách background, đảo, kiến trúc, vòm, nhân vật,
mây/chim và shadow, rồi kiểm tra chúng cùng phối cảnh.

Prompt: “Đảo nhỏ/lâu đài [chủ đề], tranh tay contour mực mềm, màu sage/hồng đất/
kem, texture giấy nhẹ, phong cảnh kiểu bản đồ truyện, khoảng trời thoáng,
chi tiết có chọn lọc, không chữ, không render kim loại.”

## D. Editorial gia đình đa sắc — “MoMo Nhà Mình”

Nhóm người/gia đình nét contour, xanh dương hoặc xanh lá làm mảng chính, hồng
cho phông cảnh/đồ vật; có hatch/chấm ở khối đồ và phụ kiện. Bố cục gần gũi,
nhà cửa đơn giản, cảnh sinh hoạt và quan hệ giữa các nhân vật là nội dung.
Mỗi hero có thể là tranh ngang đã ghép text và mảng nền. Giữ đúng ảnh slide,
không lấy một người cắt riêng từ poster rồi làm thành mascot chung toàn app.

Tạo tranh mới cùng hệ bằng scene có một tương tác rõ: bố mẹ/con cùng lên kế
hoạch, chia việc, đánh dấu mục tiêu. Tránh thêm hàng loạt đồng tiền bay nếu
trọng tâm nguồn là kết nối gia đình.

## E. Sân khấu pastel có hatch/khối — “Đấu Trường MoMo”

Phông cảnh xanh/hồng có phối cảnh mạnh, các cạnh viền rõ và texture dạng lưới/
hatch. Mascot, cuốn sách và túi tiền có khối2.5D, bề mặt mịn xen texture.
Chữ sự kiện/số thưởng là artwork có viền/bóng. Không thể thay bằng vài chữ
Display có text-shadow rồi kỳ vọng silhouette giống hệt.

Lần khảo sát này có file layer thật qua background-image CSS: mascot, túi tiền,
lời dẫn, số thưởng và CTA. Dùng layer này để dựng chuyển động, giữ alpha/crop và
anchor nguồn. File background desktop/mobile có tỷ lệ khác nhau. Đừng animate
hatch chi tiết độc lập khỏi vật thể; chỉ transform layer lớn.

## F. Game3D dưới nước/lễ hội — Hồ Cá, Kho Báu, Lắc Xì

Hồ Cá: xanh sâu/cyan, cá vàng mềm bóng, coin và phone ở phối cảnh rõ, ánh sáng
trên mặt nước. Kho Báu: cyan sáng, mascot và rương/đạo cụ3D. Lắc Xì2026:
vàng/đỏ/hồng, nhân vật chủ đề Tết và quà vật chất3D.

Khớp hướng sáng, highlight, shadow tiếp xúc và tỷ lệ nhân vật. Giữ depth bằng
nền/đạo cụ/nhân vật/foreground riêng nếu có asset thật. Sprite/raster phân lớp
không chứng minh website có WebGL hoặc model3D chạy realtime. Với exact clone,
đừng dựng Three.js chỉ vì ảnh trông có khối; dùng loại asset source thực tế.

## G. Security3D trên nền tối

Shield/phone hồng trên gần đen, highlight viền, bloom nhẹ và ribbon có pattern;
hero dùng video để tạo vòng chuyển động. Poster là fallback cùng bố cục, không
phải asset đủ để suy ra toàn bộ vòng quay. Không animate một JPG xoay phẳng và
gọi là tái tạo video3D. Bản mới có thể dùng video mới, model có nguồn hoặc
một scene tĩnh được ghi rõ là thay thế.

## H. Editorial ảnh người thật — The Next KOC

Ảnh chân dung đen trắng, typography trắng lớn trên nền tối, accent magenta;
phần lớn ấn tượng đến từ crop mặt, bố cục text và tương phản. Đây không phải
họ minh họa mascot. Tách portrait khỏi chữ nếu có asset; nếu chỉ có key visual
ghép, giữ nguyên ảnh và bổ sung live heading semantic khi cần.

## Hợp đồng asset trước khi animate

Với mỗi file ghi: URL/hash, page/selector, width/height, alpha, role, media query,
focal point, layer order, loại source và mức chắc chắn. Những anchor chưa đo
để null; không điền số giả cho manifest có vẻ đầy đủ. Hình có chữ phải ghi
baked_in_text hoặc needs_review; tách câu chữ ra khỏi PNG chỉ khi được dựng mới.
Đường vẽ thật trong SVG có thể draw-on; raster chỉ reveal/move cả layer.

Khi học phong cách từ ảnh nguồn, lưu prompt và phân biệt ảnh newly-created.
Giữ xuất xứ MoMo cho các file gốc. Không nhúng logo/QR/đối tác vào sản phẩm mới
chỉ vì chúng có sẵn trong snapshot.
