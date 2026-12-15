> Phase file. Paths are from the skill root. `SKILL.md` rules win over this file.
>
> **ล็อกเฟส:** เปิดไฟล์นี้เมื่อ `.tasteframe-state.json` เป็น `"phase": "build"` และ `"packageStatus": "confirmed"` ก่อนเขียนฉากแรกต้องเปิดบล็อกตระกูลลุคที่บันทึกใน `direction.json` (`node scripts/section.mjs looks/families.md "## <id>"`) ลุคคือทิศทาง ไม่ใช่ prompt ตายตัว งานที่ทำตามจุดที่ดูถูกของตระกูลนั้น เกตนี้ตก

## เฟส 4 — สร้างภาพ (Build) — เอนจินตามโหมดใน TASTE.md

> **Governance (phase 4):** all plan work is class A (act, then report). A part that cannot be done, or a taste deviation the interview did not decide, takes the `ops/governance.md` §9 route (ask once, record). No silent fixes, no batch questions.

ก่อนเขียนฉากแรก ให้ทำสี่อย่างนี้ตามลำดับ ข้ามข้อใดข้อหนึ่งแล้วไฟล์วิดีโอที่เรนเดอร์ได้ยังถือว่าเกตตก:

1. อ่านบล็อกตระกูลลุคที่เลือกใน `looks/families.md` แล้วเขียนลง `direction.json` ว่าจะทำจุดที่ดูแพงอย่างไร และหลบจุดที่ดูถูกอย่างไร พร้อมตัวเลขจากไฟล์ผู้กำกับ (เลนส์ แสง จำนวนเฟรม easing)
2. เลือกเครื่องมือตามบรรทัด `engine:` ของตระกูลนั้น และตาม `methods/routing.md` แล้วเขียนฉากจากแผนผู้กำกับ
3. ถ้าผู้ใช้ส่งลิงก์ตัวอย่างมา ใช้ JSON จาก `scripts/study-ref.sh` ที่ sub-agent สรุปไว้ในเฟส 2 แล้วบันทึกว่าเฟรมนี้ยืมท่าใดจาก `keep` ถ้าไม่มีลิงก์ ให้ทำตามบล็อกตระกูลลุคใน `looks/families.md` ห้ามเปิดคลิปหรือเฟรมเองใน context หลัก
4. ใช้สคริปต์ใน `scripts/` ตอนตรวจ ห้ามเขียนตัวตรวจเองแล้วให้ผ่านเพราะไฟล์เปิดได้

### เอนจิน: HyperFrames ทำฉาก Remotion ประกอบและส่งออก

ทั้งฉบับ Free และ Pro ใช้ค่าเริ่มต้นคือ Hybrid ใช้สองเอนจินคู่กัน เอเจนต์เลือกเอง ไม่ถามผู้ใช้ ถ้า TASTE.md บันทึกโหมดเอนจินไว้ ให้ทำตามนั้น

| งาน | เอนจิน | แท็กในช็อตลิสต์ |
|---|---|---|
| ฉากโมชันกราฟิก: ตัวอักษรเคลื่อนไหว รูปเปลี่ยนร่าง อนุภาค 3D HUD พลังงานแบบ showreel | HyperFrames + GSAP (Three.js เมื่อแผนสั่ง 3D) | `[H]` |
| งานที่ guard พิมพ์ `DEPTH_BRIEF` (พรีเมียม มีมิติ): โมชันกราฟิก 2.5D ชั้นระนาบซ้อนลึก มีกล้อง เบลอตามระยะ และแสง | ชุด `engines/parallax-data/` (HTML/CSS ล้วน ไม่ใช้ WebGL) เริ่มจาก `kit.js` + `demo.html` อ่าน `engines/parallax-data/README.md` ก่อน ห้ามปั้นวัตถุ 3D สำหรับฉากข้อมูล | `[H]` |
| ฉาก canvas หรือ three.js ที่มีฟังก์ชัน `render(t)` เอง | ตัวจับเฟรม Playwright ของโปรเจกต์ | `[C]` |
| ฉาก 3D ดินปั้นที่ต้องการแสงนุ่ม เงาสัมผัส DOF แบบภาพสินค้า | Blender Cycles headless — อ่าน `engines/3d-blender.md` ก่อน | `[C]` |
| ฉากเนี๊ยบสะอาด: การ์ด UI ตัวเลขนับ กราฟข้อมูล ภาพถ่ายสินค้า | Remotion | `[R]` |
| ประกอบทุกช็อต + ตัวอักษรไทยชั้นบน + แคปชัน + เสียง + ส่งออกไฟล์สุดท้าย | Remotion (ดูเฟส 6) | — |

ขั้นตอน:

1. เขียนแท็ก `[H]` `[C]` หรือ `[R]` ทุกแถวในช็อตลิสต์ก่อนเริ่มสร้าง
2. สร้างทีละช็อต หนึ่งไฟล์ต่อหนึ่งช็อต ห้ามเขียนทั้งคลิปในไฟล์เดียวครั้งเดียว
3. เรนเดอร์ช็อต `[H]` และ `[C]` เป็นคลิปแยกที่ `shots/<shotId>.mp4` ช็อตที่ต้องซ้อนบนภาพอื่นใช้ไฟล์พื้นโปร่ง (`.webm` หรือ `.mov`)
4. ตรวจแต่ละช็อตด้วยเรนเดอร์ร่างก่อน (`hyperframes render --quality draft` หรือ `render.mjs --scale 0.5 --mb 1`)
5. ช็อต `[R]` อยู่ในโปรเจกต์ Remotion ตัวเดียวกับที่ใช้ประกอบในเฟส 6

ทุกช็อตต้องใช้ beat grid ขนาดเฟรม fps และ design token ชุดเดียวกัน เพราะเฟส 6 จะต่อมันเป็นคลิปเดียว

ถ้าเครื่องไม่มีบาง runtime:

- ไม่มี HyperFrames ให้ทำช็อต `[H]` เป็น `[C]` แล้วบอกผู้ใช้ด้วยภาษาคนธรรมดา
- ไม่มี Remotion ให้ประกอบด้วย ffmpeg ตามเฟส 6 ข้อสำรอง
- งานด่วนหรือมีแค่เบราว์เซอร์กับ ffmpeg ให้ใช้ `[C]` ทั้งคลิป

ฉากหน้าจอแอปหรือเว็บ ให้แคปหน้า HTML จริงเป็นภาพนิ่ง แล้ววาดฉากใหม่ในเอนจิน ใส่ annotation และการขยับได้ ห้ามอัดหน้าจอจริง และห้ามขอให้ผู้ใช้เปิดสิทธิ์ของระบบปฏิบัติการ ตัวเลขและข้อความบนจอต้องมาจากหน้าจริง

### Track A — Remotion (งานสะอาด ลื่น ระดับ launch film)

- โครงโปรเจกต์: `src/index.ts` (registerRoot) → `Root.tsx` (Composition: ขนาด/fps/ความยาวจากแผน) → `src/scenes/*.tsx` → `src/components/*.tsx` แอสเซทผู้ใช้อยู่ใน `public/` เรียกผ่าน `staticFile()`
- สร้างไฟล์ theme กลางก่อนเขียนฉากแรก: สี, ฟอนต์, easing curves, spring presets ทุกคอมโพเนนต์อ่านจากที่นี่เท่านั้น
- ค่าตั้งต้น: `npm install remotion @remotion/cli react react-dom` (+ `@remotion/transitions`, `@remotion/motion-blur`, `@remotion/google-fonts` ตามต้องการ) — แต่ฟอนต์หลักของงานไทยให้ bundle ไฟล์ไว้ในโปรเจกต์เสมอ (ดู thai-layer)
- วิดีโอแอสเซทใช้ `<OffthreadVideo>` เสมอ ไม่ใช้ `<Video>`
- เรนเดอร์: `npx remotion render src/index.ts <CompId> out/video.mp4 --codec h264 --crf 18`
- ถ้า Chromium อัตโนมัติโหลดไม่ได้ (sandbox/ออฟไลน์): หา binary ที่มีอยู่ (`which chromium chromium-browser google-chrome`, โฟลเดอร์ Playwright) แล้วส่ง `--browser-executable=<path>`; ถ้าเจอ error "Old Headless mode has been removed" ให้ใช้ binary แบบ `headless_shell` แทน
- หมายเหตุสัญญาอนุญาต: ตัวไลบรารี Remotion มีเงื่อนไขของมันเอง (ฟรีสำหรับบุคคลและบริษัทขนาดเล็กไม่เกิน 3 คน; ทีมใหญ่กว่านั้นต้องดูเงื่อนไขเชิงพาณิชย์ของ Remotion) — แจ้งผู้ใช้ถ้างานเป็นของบริษัทใหญ่

### Track B — HyperFrames + GSAP (งาน kinetic / ว้าว / 3D)

- ตั้งโปรเจกต์ด้วย `npx hyperframes init` และตรวจสภาพแวดล้อมด้วย `npx hyperframes doctor` (ต้องมี Node และ FFmpeg)
- หลักการเรนเดอร์: HyperFrames seek ไทม์ไลน์ GSAP ที่ pause ไว้ทีละเฟรมใน headless Chrome — เขียนโค้ดแบบ **clock pattern**: มีฟังก์ชัน `draw(t)` ตัวเดียวที่คำนวณสไตล์ทุกอย่างจากเวลา t วินาทีล้วนๆ (เหมือนอ่าน frame ใน Remotion) GSAP มีไว้จัดคิวทวีน ส่วนสถานะสุดท้ายของทุกเฟรมต้องคำนวณซ้ำจาก t ได้เสมอ
- Vendor ทุกไลบรารี (GSAP, Three.js) ลงเครื่อง ห้ามโหลดจาก CDN ตอนเรนเดอร์
- ฟอนต์: วางไฟล์ในโฟลเดอร์แอสเซทและประกาศ `@font-face` ครบทุก family/weight ที่ใช้
- Three.js: ใช้เฉพาะฉากที่แผนระบุว่าต้องการ 3D — สร้าง stage แยกต่อฉาก, กล้องตัดตามบีท (camera cuts), วัสดุเงา/แก้ว/โลหะตามแบรนด์, bloom เฉพาะจุดไฮไลต์จุดเดียว อย่าเปิด 3D ทั้งคลิปถ้าแผนไม่ได้เรียก
- หนึ่งเจ้าของต่อหนึ่ง property: ถ้า GSAP tween แตะ property ไหน ห้าม `draw(t)` แตะ property เดียวกัน

### Track C — HTML seek(t) fallback (ไม่มี runtime เฉพาะทาง)

- ไฟล์ HTML เดียวจบ: มีฟังก์ชัน `render(t)` ที่กำหนดสไตล์ทุกองค์ประกอบจากเวลา t ล้วนๆ **ห้ามใช้ CSS transition, CSS animation, timer หรือ state ที่สะสมข้ามเฟรม** — ทุกเฟรมต้องคำนวณจาก t สดๆ เสมอ (นี่คือเงื่อนไขที่ทำให้เรนเดอร์ซ้ำได้เฟรมเดิมเป๊ะ และเรนเดอร์เฉพาะช่วงที่ขาดได้)
- ตัวจับเฟรม: สคริปต์ (Playwright/Puppeteer) เปิดหน้าเว็บ, เรียก `render(t)` ทีละเฟรมตาม fps, screenshot แต่ละเฟรมเป็น PNG, แล้วรวมด้วย ffmpeg เป็น MP4
- ก่อนจับเฟรมแรก ต้องรอให้ **ฟอนต์และรูปภาพทุกไฟล์โหลดและ decode เสร็จ** (รอทั้ง font loading และ image load events) — เฟรมที่จับก่อนภาพพร้อมจะเพี้ยนและไม่ deterministic (บทเรียนจากงานจริง)
- ค่าสุ่มทุกชนิดต้อง seed คงที่ ห้ามใช้ `Math.random()` เปล่าๆ
- เอนจินนี้คือ fallback ที่พกพาง่ายสุด คุณภาพเพดานต่ำกว่า Track A/B เล็กน้อย แต่ใช้ได้ทุกที่ที่มีเบราว์เซอร์กับ ffmpeg
- ตัวจับเฟรมใส่จำนวน worker ตามจำนวนคอร์ลบสอง (Mac 10 คอร์ใช้ 8) เพราะค่าเริ่มต้นที่ 1 ช้ามาก
- ตอนตรวจใช้ครึ่งความละเอียดและ motion blur ต่ำ ตอนส่งมอบค่อยใช้ค่าเต็ม งานจริงครั้งหนึ่งใช้ worker 1 กับ motion blur 3 แล้วคลิป 80 วินาทีใช้เวลาเรนเดอร์ 39 นาที

#### Probe contract สำหรับหน้า seek (ใช้กับ `scripts/check-seek-page.mjs` ใน Booster Pack)

หน้า seek ทุกแบบ (three.js, แคนวาส, DOM) เปิดสัญญานี้ไว้ ตัวตรวจจะวัดทีละเฟรมก่อนเรนเดอร์ได้ โดยไม่ต้องเขียนตัวตรวจใหม่ทุกงาน กล่องคือ `[x0,y0,x1,y1]` หน่วย px ของ viewport ของที่ไม่อยู่บนจอไม่ต้องส่ง

- `window.ready === true` เมื่อฟอนต์ รูป และโมเดลโหลดครบ, `window.seek(t)` วาดเวลา t จาก t ล้วนๆ
- `window.__probe(t)` คืน `{ hero, subjects: {ชื่อ: กล่อง}, text: {...}, tags: {...}, ui: {...}, points?, mouth?, captions?: [{id, text}] }` — `hero` คือกล่องหัวหรือหน้าตัวเอก, `subjects` คือของที่ห้ามถูกบัง, `text` คือแคปชันและการ์ดข้อความ
- `window.__probeMeta` (ไม่บังคับ) = `{ cuts: [t], mouthTrack: [[t, "state"]], safe, lumaLimit, lumaSkip, allowOverlap }` — `cuts` คือคัตที่วางแผนไว้
- รัน: `node scripts/check-seek-page.mjs <url|page.html> --win a,b [--fps 30] [--board board.json] [--words vo-words.json] [--size 1080x1920]` ทีละช่วงเวลา ห้ามรันหลายช่วงพร้อมกัน ช่วง `a,b` ตรวจเฟรมตั้งแต่ a ถึงก่อน b (เฟรม b เป็นของช่วงถัดไป) โค้ดออก 0 ผ่าน 1 ไม่ผ่าน 2 ตรวจไม่ได้
- ตรวจ: ข้อความ/ป้าย/UI ทับตัวแบบหรือทับกันเอง, หัวตัวเอกชิดขอบเกิน 4 %, luma p99 ต่อกล่องไม่เกิน 235 (กล่องข้อความแยกบรรทัด แสงฟุ้งทับการ์ดข้อความจึงตก), ภาพกระตุก, ภาพค้าง, ปากเทียบ mouth track, fill ต่อช็อต, ของแต่ละชิ้นอยู่หรือหายสองฝั่งของคัต
- `--board` เทียบเฟรมฮีโร่ที่อนุมัติแล้ว (fill ต่างเกิน 0.05 หรือ luma ต่างเกิน 15 % = ตก), `--words` เทียบแคปชันกับคำพูด (คำปฏิเสธหายหรือหายทั้งบรรทัด = ตก) รายละเอียดทุกฟิลด์อยู่หัวไฟล์สคริปต์

### ไวยากรณ์การเคลื่อนไหว (Motion Grammar — ใช้ร่วมกันทุกเอนจิน)

- **สเปกทางเข้ามาตรฐาน**: อย่างน้อย 3 คุณสมบัติพร้อมกัน เช่น opacity 0→1 + translateY 24–40px → 0 + scale 0.96→1 (หรือ blur 8px→0 แทน scale) ระยะเวลา 12–24 เฟรม, stagger 3–6 เฟรมระหว่างสมาชิกกลุ่ม
- **easing**: ห้าม linear กับทางเข้า ทางเข้าใช้ spring หรือ ease-out ทางออกใช้ ease-in กล้องใช้ ease-in-out ทางออกสั้นกว่าทางเข้า (ราว 10 เฟรมออก 20 เฟรมเข้า ที่ 30fps)
- **ไม่มีอะไร linear**: รวมถึง opacity ด้วย ห้ามใช้ expo (ที่ 60fps กระโดด 1–2 เฟรม) ใช้ quart-out เข้า, cubic-in ออก, UI ใช้ spring, สไลด์มี overshoot เล็กน้อย
- **งาน UI ที่มีแพนกล้อง**: เรนเดอร์ 60fps ใส่ motion blur ตามทิศความเร็วบนจอ และตั้งเพดานไว้ (แรงเกินตัวหนังสือเละ) ข้อความที่นิ่งแล้วต้องไม่มี filter ค้าง
- **เรื่องที่ใช้ข้อมูลชุดเดียว**: ใช้การ์ดชุดเดิมต่อเนื่องข้ามฉาก แล้วให้กล้องพาไป ไม่สร้างการ์ดใหม่ทุกฉาก (ผู้ใช้เลือกแบบนี้ในงานจริงครั้งหนึ่ง)
- **ชั้นภาพ**: ทุกฉากมีอย่างน้อย 3 ชั้นซ้อนกัน (พื้นหลัง ตัวหลัก รายละเอียดหรือข้อความ)
- **ภาพนิ่ง**: ภาพนิ่งทุกภาพต้องมี Ken Burns (ซูมหรือเลื่อนช้าๆ) ห้ามค้างนิ่งสนิท
- **จังหวะฉาก**: HIT (องค์ประกอบหลักลงจอด) → hold นิ่ง 15–20 เฟรม → build ต่อ → HIT ถัดไป
- **สี**: หนึ่งเฟรมมี hero color ได้สีเดียว สีเน้น (accent) ใช้กับองค์ประกอบที่สำคัญที่สุดของเฟรมนั้นเท่านั้น
- **ตัวเลข/เคาน์เตอร์** ต้องหมุนจบและนิ่งสนิทก่อนฉากจบ ห้ามตัดหนีตัวเลขที่ยังวิ่ง
- **Determinism**: เวลา t เดียวกันต้องได้เฟรมเดียวกันเสมอทุกครั้งที่เรนเดอร์ — นี่คือฐานของ QA และการเรนเดอร์ซ่อมเฉพาะช่วง ใครทำลาย determinism (timer, random ไม่ seed, โหลดภาพไม่รอ) ถือว่าบั๊ก
- **กล้อง**: push-in ช้า (ขยาย 8–15%) ให้ความรู้สึกพรีเมียม, punch-in cut ให้พลังงาน, orbit ใช้กับสินค้า 3D/ภาพสินค้าฮีโร่ — เลือกตามที่เขียนไว้ในช็อตลิสต์เท่านั้น อย่าเพิ่มการเคลื่อนกล้องที่แผนไม่ได้สั่ง
## โหมดแก้ฟุตเทจเดิม (Editing Existing Footage)

ถ้างานคือแต่งคลิปที่มีอยู่ (ใส่แคปชัน intro/outro เกรดสี) ไม่ใช่สร้างใหม่: `ffprobe` คลิปต้นฉบับก่อนเพื่อรู้ความยาว/fps, ตั้งค่าคอมโพสิชันตามคลิป, วางฟุตเทจเป็นชั้นแอสเซท (Remotion ใช้ `<OffthreadVideo>`), แล้วซ้อนกราฟิก/แคปชัน/grade ตามเฟส 4–6 ตามปกติ แคปชันที่ sync กับคำพูดต้องยึดเวลาจาก transcript จริง ไม่เดา

## ลูปพรีวิว: ทำหลังแก้ทุกครั้ง

หลังแก้ทุกครั้ง อย่าเรนเดอร์ทั้งเรื่อง ให้เรนเดอร์เฉพาะช่วงที่แก้ แล้วดูเป็นแผ่นภาพเดียว:

`bash scripts/preview-range.sh <โฟลเดอร์โปรเจกต์> <จากวินาที> <ถึงวินาที> [index.html]`

สคริปต์เรนเดอร์ช่วงนั้นด้วย HyperFrames คุณภาพร่าง แล้วทำ contact sheet ต่อ เวลาในแผ่นเริ่มที่ 0 = วินาทีเริ่มต้นของช่วง (วัดแล้ว: ช่วง 5 วินาทีของฟิล์ม ShopKud ใช้ราว 21 วินาที) ต้องเป็นไฟล์ 24/25/30/60 fps

## Seek page card
The page contract every flow v2 gate reads (`flow.mjs get engines/build.md#Seek page card`).
- One file `scene/index.html` at the brief's aspect (1080 wide). It sets `window.DUR` (seconds) and `window.seek(t)`, which draws time t.
- Deterministic: every pixel depends only on t. No `Date.now()`, no `requestAnimationFrame` clock, no `Math.random()` without a fixed seed, no CSS transitions or animations that run on their own.
- Seeking backwards must give the same frame as seeking forwards. Build each element's state from t, never from the previous frame.
- Async assets: set `window.ready = true` (or resolve `window.assetsReady`) only after fonts and images are loaded.
- Bundle fonts and images next to the page; no network at render time.
- Probe: `window.__probe(t)` (called right after `seek(t)`) returns `{ hero: box|null, subjects: {name: box}, text: {name: box}, tags: {name: box}, ui: {name: box} }`; a box is `[x0,y0,x1,y1]` in viewport CSS px; leave out what is off screen. Optional `window.__probeMeta = { cuts: [t,...], allowOverlap: [[nameA,nameB]] }`.
- Mark the caption box `data-qa="caption"` (or `#cap`) and decor arrows `data-qa="decor"` so the text and frame lints can find them.
- Gates: `flow.mjs check 4` runs check-seek-page, lint-text (safe zone, Thai wraps) and lint-frames on this page.
