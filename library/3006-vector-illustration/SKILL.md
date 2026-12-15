---
name: vector-illustration
description: >-
  Craft rich, detailed multi-layer 2D vector illustrations in SVG using
  gradients, masks, clipping paths, lighting, glow filters, textures, and
  organic silhouettes suitable for animated educational documentaries.
---

# Vector Illustration

## Name
`vector-illustration`

## Description
Thiết kế và lập trình đồ họa vector 2D chi tiết, giàu chiều sâu cho phim tài liệu hoạt hình bằng SVG nhiều lớp (gradients, masks, clipping paths, SVG filters, ánh sáng, bóng đổ, bề mặt và cấu trúc hữu cơ) — vượt xa các hình học tròn/vuông đơn sơ.

## Instructions
1. **Rich Multi-Layer Construction**: Mỗi vật thể chính (ví dụ Mặt Trời, Trái Đất, tàu vũ trụ, công trình lịch sử, sinh vật) phải có tối thiểu 4–6 lớp chi tiết thay vì 1 hình tròn đơn màu:
   - Hình khối nền (base silhouette + shading gradient).
   - Chi tiết bề mặt (lục địa, địa hình, tế bào plasma, mây, kiến trúc, vết nứt/hố thiên thạch).
   - Lớp ánh sáng & bóng đổ (rim light, day/night terminator mask, cast shadow).
   - Lớp khí quyển / phát sáng (atmosphere limb glow, corona, SVG blur/glow filter).
   - Thành phần chuyển động phụ (mây trôi, tai lửa plasma, ánh sáng nhấp nháy).
2. **Unique SVG IDs**: Luôn tạo ID duy nhất cho `<linearGradient>`, `<radialGradient>`, `<clipPath>`, `<mask>`, `<filter>` bằng `React.useId()` để tránh xung đột khi nhiều component cùng render.
3. **Reusable Parameterized Components**: Đóng gói hình minh họa thành component tái sử dụng trong `src/components/` (ví dụ `DetailedSun`, `DetailedEarth`, `LightBeamSequence`, `LayeredIllustration`) nhận props điều chỉnh góc sáng, tiến độ animation và kích thước.
4. **No Generic Basic Icons**: Không thay thế một vật thể kể chuyện bằng icon 24px phóng to; hãy vẽ minh họa vector đầy đủ chi tiết.

## Workflow
1. Phân tích cấu trúc thực tế của đối tượng (ví dụ: Mặt Trời gồm quang cầu, sắc cầu, tai lửa, nhật hoa; Trái Đất gồm đại dương, lục địa, mây, khí quyển, vùng ngày/đêm).
2. Dựng cấu trúc SVG phân lớp rõ ràng với `<defs>` (gradients, clipPaths, filters).
3. Gắn tham số `frame` cho các chi tiết sống động (mây trôi, plasma rung động, vùng sáng dịch chuyển).
4. Kiểm tra độ sắc nét khi phóng to (close-up) bằng camera.

## Input Requirements
- Đặc tả đối tượng từ `visual-storytelling` và bảng màu từ `src/config/design-system.ts`.

## Output Requirements
- React SVG illustration components chất lượng cao, nhiều lớp, tái sử dụng được trong `src/components/`.

## Best Practices
- Khi áp dụng `<linearGradient>` lên đường thẳng ngang/dọc trong SVG, luôn đặt `gradientUnits="userSpaceOnUse"` hoặc dùng `<rect>` thay cho `<line>` để tránh lỗi bounding box bằng 0.

## Validation Checklist
- [ ] Vật thể có nhiều lớp chi tiết (bề mặt, bóng đổ, ánh sáng, khí quyển/glow), không chỉ là hình tròn/vuông phẳng.
- [ ] Mọi SVG `<defs>` ID đều là duy nhất (`useId()`).
- [ ] Sắc nét khi camera zoom cận cảnh (`close-up`).
- [ ] Hoàn toàn deterministic theo `frame`.
