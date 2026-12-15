---
name: reusable-motion-library-evolution
description: >-
  Quy trình tự động hóa phát hiện, trích xuất, tham số hóa và lưu trữ các motion graphic tái sử dụng
  vào thư viện tập trung src/motion-library/ cho mọi dạng video (Paper Editorial, Tech Explainer, Ranking, Vox Collage).
---

# Reusable Motion Library Evolution System

Quy chuẩn và quy trình bắt buộc dành cho AI khi phát hiện hoặc tạo mới các motion graphic, cơ chế vật lý (mechanics), visual metaphors hoặc UI mockups trong bất kỳ dự án video nào (`videos/<video-name>/` hoặc `src/videos/`).

Mục tiêu: **Không bao giờ viết lại từ đầu những motion graphic đã làm**. Mọi chuyển động hay, ẩn dụ thị giác độc đáo, và linh kiện tương tác đều được đưa vào thư viện tập trung duy nhất: `src/motion-library/` để tái sử dụng chỉ bằng 1 dòng import.

---

## 1. Tiêu Chuẩn Đánh Giá Motion Graphic Đạt Chuẩn Lưu Trữ

Một component được coi là "đạt chuẩn thư viện" khi thỏa mãn 3 yếu tố:

1. **Tính chất vật lý & nhịp điệu (Physical & Dynamic Grammar)**:
   - Có cơ chế chuyển động nhân quả rõ ràng: mở nắp gập 3D, rơi tự do va chạm có thụt lún (`recoil`), nảy đàn hồi (`dampedOscillation`), rung lắc (`haptic tremors`), hoặc bồng bềnh hữu cơ (`continuousFloat`).
   - Tuyệt đối không lưu các card tĩnh chỉ fade-in đơn điệu.

2. **Khả năng khái quát hóa (Genre-Agnostic & Zero Hardcoded Text)**:
   - Không gắn chặt vào một kịch bản cụ thể. Mọi chữ, icon, số liệu, màu sắc, ảnh chụp đều phải được đưa vào `props`.
   - Luôn định nghĩa bộ dữ liệu mẫu mặc định (`defaultProps` hoặc fallback items) đẹp mắt, chuẩn tỉ lệ để khi render showcase không bị lỗi.

3. **Tính độc lập & an toàn khung hình (Frame-Deterministic Remotion)**:
   - Sử dụng `useCurrentFrame()`, `spring()`, `interpolate()` thuần túy của Remotion hoặc các hàm tính toán xác định.
   - Không dùng `setInterval`, `setTimeout`, hoặc state ngẫu nhiên phụ thuộc thời gian thực.

---

## 2. Cấu Trúc Thư Mục Chuẩn Tại `src/motion-library/`

Thư viện được phân loại theo danh mục chức năng rõ ràng:

```
src/motion-library/
├── core/
│   ├── tokens.ts         # Bảng màu, typography, Google Fonts (Fraunces, Inter), spring configs
│   └── physics.ts        # getSmoothEntrance, dampedOscillation, continuousFloat
├── folders/              # Bìa hồ sơ, folder 3D, dossier khách hàng, kẹp tài liệu
│   ├── IsometricFolder.tsx   # Folder xanh 3D mở nắp bung 3 thẻ mobile/screenshot
│   └── CustomerDossier.tsx   # Hồ sơ khách hàng với tab manila và con dấu dập
├── notifications/        # Khung viền thiết bị di động, Dynamic Island, tin nhắn dồn dập
│   └── PhoneNotificationBezel.tsx # Bezel iPhone rung chấn, Dynamic Island và alert Zalo/Mail
├── cards/                # Thẻ thông tin, bài toán dồn dập, silo phân mảnh, so sánh bản nháp
│   ├── StackedQueryCards.tsx      # 3 thẻ câu hỏi rơi tuần tự có lực đè recoil và badge
│   ├── SiloFragmentCards.tsx      # Thẻ silo dữ liệu rời rạc có vạch đứt đoạn đỏ
│   ├── ApprovalStampCard.tsx      # Thẻ bản thảo quy trình kèm dấu mực nảy mạnh
│   └── DraftIterationCompare.tsx  # 2 bản nháp bị gạch chéo (/) so sánh với bản chuẩn
├── mechanics/            # Ẩn dụ cơ khí, tương tác vật lý phức tạp
│   ├── PromptVaultChest.tsx       # Rương kho báu mở nắp có khóa phát sáng
│   ├── TypewriterPaperPrinter.tsx # Trục máy đánh máy / in giấy cuộn (116m) kèm bánh răng quay
│   ├── AgentEcosystemHub.tsx      # Đầu Agent trung tâm tỏa ống dẫn kinetic nối 4 app
│   ├── ReceiptPrinterRoller.tsx   # Trục in hóa đơn giấy chạy liên tục
│   ├── ClockworkGears.tsx         # Bánh răng đồng hồ cơ khí ăn khớp quay ngược chiều
│   ├── IndustrialPowerSwitch.tsx  # Cầu dao công nghiệp gạt đóng/ngắt nguồn
│   ├── DraftingRulerGauge.tsx     # Thước kẹp / đồng hồ đo áp suất
│   ├── ModularDockingChassis.tsx  # Khe cắm khay module mở rộng
│   └── SteeringHelm.tsx           # Bánh lái hải trình
├── inputs/               # Điều khiển tương tác, con trỏ, ô nhập liệu
│   ├── ClaudeChatInputBar.tsx     # Khung chat Claude có đính kèm file prompt.txt & caret
│   ├── PencilDraftingSheet.tsx    # Bản thảo kẹp Binder clip vẽ nét mực bút chì thời gian thực
│   ├── ClaudeChatBox.tsx          # Hộp chat prompt kèm hiệu ứng gõ phím
│   ├── MouseCursor.tsx            # Con trỏ chuột click nảy
│   ├── WritingPencil.tsx          # Ngòi bút chì vẽ nét mực theo thời gian thực
│   └── DraftingPaperSheet.tsx     # Bản vẽ kỹ thuật giấy kẻ ô
├── ui/                   # Giao diện màn hình, tìm kiếm, ecosystem icons
│   ├── MacFinderWindow.tsx        # Cửa sổ macOS Finder chọn tập tin có con trỏ click nảy
│   ├── SearchDesktopMockup.tsx    # Thanh tìm kiếm Spotlight với text gõ tự động
│   └── AppTileStack.tsx           # Dàn icon ứng dụng (Google, Zalo, Notion, Slack, CRM)
├── paper/                # Chất liệu giấy tactile mỹ thuật
│   ├── PaperBackground.tsx        # Nền giấy hạt grain SVG và góc căn bản vẽ
│   ├── PaperCard.tsx              # Thẻ giấy bo tròn chuẩn editorial
│   ├── BinderClip.tsx             # Kẹp bướm kim loại
│   └── WaxSealBadge.tsx           # Con dấu sáp niêm phong đỏ
├── typography/           # Tiêu đề biên tập động
│   └── KineticTitleBadge.tsx      # Eyebrow pill + tiêu đề lớn tương phản Terracotta
├── Showcase.tsx          # Các composition kiểm thử độc lập cho từng motion graphic
└── index.ts              # Export duy nhất của toàn bộ thư viện
```

---

## 3. Quy Trình 5 Bước Tự Động Lưu Trữ Khi Tạo Motion Graphic Mới

Khi bạn (AI) vừa thiết kế xong một visual graphic hoặc một cảnh quay có chuyển động đặc sắc:

### Bước 1: Trích xuất thành Component độc lập
Tách logic đồ họa ra khỏi logic cảnh thoại (bỏ các text cố định của voiceover, timing voiceover). Tạo file mới trong thư mục phù hợp tại `src/motion-library/<category>/<ComponentName>.tsx`.

### Bước 2: Định nghĩa TypeScript Props chuẩn mực
- Props phải cho phép tùy biến: `delay`, `scale`, `width`, `height`, màu sắc, danh sách items, và children/customContent nếu có.
- Cung cấp dữ liệu mẫu mặc định (`defaultProps`) sống động và thẩm mỹ cao để component luôn hiển thị đẹp ngay cả khi không truyền props.

### Bước 3: Export tập trung tại `src/motion-library/index.ts`
Thêm dòng export:
```ts
export * from './<category>/<ComponentName>';
```

### Bước 4: Tạo Composition Showcase
Thêm composition preview vào `src/motion-library/Showcase.tsx` và đăng ký trong `src/Root.tsx` dưới nhánh `<Folder name="Motion-Library">`:
```tsx
<Composition
  id="motion-<component-slug>"
  component={<ComponentName>Showcase}
  durationInFrames={120}
  fps={30}
  width={1080}
  height={1920}
/>
```

### Bước 5: Kiểm tra Typecheck & Render Test
Chạy kiểm tra bắt buộc:
1. `npx tsc --noEmit`: Đảm bảo 0 lỗi TypeScript.
2. Render still frame bằng Remotion để kiểm tra hình ảnh trực quan:
   ```bash
   npx remotion still src/index.ts motion-<component-slug> output/test-<component-slug>.png --frame=45
   ```

## 4. Danh Sách Linh Kiện Hiện Có Trong Thư Viện (Sẵn Sàng Import)

| Danh Mục | Thư Mục | Các Linh Kiện Sẵn Dùng |
| :--- | :--- | :--- |
| **Code & Terminal** | `src/motion-library/code-terminal/` | `TerminalSimulator`, `CodeReveal`, `CodeDiffWipe`, `CodeAccordion`, `CommitGraph`, `FileTreeReveal` |
| **Quét & Mockup Thiết Bị** | `src/motion-library/cards/` | `ScreenScanPhone`, `MacFinderWindow`, `GithubRepositoryTree` |
| **Bảng Giá & Hóa Đơn** | `src/motion-library/cards/` | `SubscriptionPricingTable`, `SubscriptionBillCard` ($0/mo strikethrough) |
| **Danh Mục & Kỹ Năng** | `src/motion-library/cards/` | `ElevenSkillsCard`, `ConnectorCatalogPanel`, `AppStoreListingCard` |
| **Thương Hiệu & Sơ Đồ** | `src/motion-library/cards/` | `UiBrandCard` (`motion-ui-brand`), `BrandIdentityStudioCard`, `ScreenFlowDiagramCard` |
| **Landing Page & Commerce** | `src/motion-library/ui/` | `StandardLandingCard`, `CommerceLandingCard` |
| **Nhập Liệu & Ô Tìm Kiếm** | `src/motion-library/inputs/` | `GoogleSearchPillBar`, `PromptInputBar`, `ClaudeChatInputBar` |
| **Thẻ Thông Tin & Hồ Sơ** | `src/motion-library/cards/` & `folders/` | `StackedQueryCards`, `IsometricFolder`, `CustomerDossier`, `PhoneMailDropStation` |
| **Ẩn Dụ Cơ Khí** | `src/motion-library/mechanics/` | `PromptVaultChest`, `TypewriterPaperPrinter`, `AgentEcosystemHub`, `DistractionClutterCutout`, `AdToPageSyncPanel`, `CompressionShortcutTrack` |

> [!TIP]
> **Quy tắc Độc lập & Tái sử dụng**:
> Khi thêm bất kỳ component mới nào, luôn đổi các tên định danh cục bộ (ví dụ: `replica-brand` đổi thành `ui-brand`, `11-skills` đổi thành `skills-catalog`). Mọi giá trị text, icon, giá tiền, logo đều được cung cấp qua `props` với bộ `defaultProps` đầy đủ.
