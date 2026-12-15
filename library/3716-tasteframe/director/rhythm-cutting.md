# Timing and Cutting — จังหวะเวลาและการตัดต่อสำหรับ Motion Graphics

> ส่วนอื่นย้ายไป `reference/director/rhythm-cutting.md` แล้ว (เหลือเฉพาะที่ใช้ตอนรัน) ไฟล์นั้นไม่ได้ส่งมากับสกิล ห้ามเปิดตอนรัน

คู่มือกำหนดจังหวะของคลิปโมชันกราฟิก ตั้งแต่โครงสร้างบีทใหญ่ของทั้งคลิป ไปจนถึงการตัดย่อยระดับเฟรม และการวางเสียงให้ตรงกับภาพ เขียนสำหรับคลิปโซเชียลสั้นเป็นหลัก (15 และ 30 วินาที) ที่ 30fps

> แก่นของเอกสารนี้: โมชันกราฟิกคืองานตัดต่อ ไม่ใช่งานทำภาพเคลื่อนไหวแยกชิ้นแล้วมาวางต่อกัน ภาพจะดูแพงหรือดูราคาถูก ตัดสินกันที่จังหวะตัดและการหยุดนิ่งพอ ๆ กับดีไซน์ของตัวกราฟิกเอง

---

## 1. หลักการพื้นฐาน

### 1.1 การตัดต้องลงบนบีทและบนจุดเปลี่ยนความหมาย

ทุกการตัด (cut) ต้องมีเหตุผลอย่างใดอย่างหนึ่งจากสองข้อนี้

- **ลงบนบีท (beat)** — จังหวะดนตรี จังหวะเสียงพูด หรือจังหวะโครงสร้างของคลิป
- **ลงบนจุดเปลี่ยนความหมาย (meaning change)** — ประโยคเปลี่ยนเรื่อง ข้อมูลใหม่เข้ามา อารมณ์เปลี่ยน

ถ้าตัดโดยไม่มีเหตุผลทั้งสองข้อ ผู้ชมจะรู้สึกสะดุดโดยไม่รู้สาเหตุ และถ้ามีข้อมูลใหม่เข้ามาแต่ภาพไม่ตัดตาม ผู้ชมจะรู้สึกว่างานช้าและน่าเบื่อ

### 1.2 ต้องมีอะไรเคลื่อนไหวภายใน 15 เฟรมแรก

ที่ 30fps 15 เฟรมแรกเท่ากับ **0.5 วินาทีแรก** ของคลิป

ภายในกรอบเวลานี้ ต้องมีองค์ประกอบใดองค์ประกอบหนึ่งเริ่มเคลื่อนที่แล้ว — ตัวอักษรพุ่งเข้า ภาพซูมเข้า กราฟิกวาดเส้น หรือวัตถุเลื่อนเข้าจอ ห้ามเปิดคลิปด้วยภาพนิ่งสนิทแล้วค่อยเริ่มขยับทีหลัง เพราะผู้ชมตัดสินใจเลื่อนผ่านตั้งแต่เสี้ยววินาทีแรก

### 1.3 ห้ามนิ่งเกิน 3 วินาทีโดยไม่มีองค์ประกอบใหม่

ในคลิปโซเชียล **ห้ามปล่อยช่วงใดของคลิปเกิน 3 วินาทีโดยไม่มีองค์ประกอบภาพใหม่เข้ามาเลย**

องค์ประกอบใหม่นับรวมทั้งชิ้นใหญ่และชิ้นเล็ก เช่น

- การ์ดหรือภาพใหม่ตัดเข้ามา
- ตัวอักษรชุดใหม่ หรือคำไฮไลต์คำใหม่
- การ punch-in / ซูมเปลี่ยนระยะ
- ไอคอน แถบกราฟ หรือเส้นขีดเน้นปรากฏเพิ่ม

กฎนี้เป็นขั้นต่ำเรื่ององค์ประกอบใหม่ ส่วนการขยับเล็ก ๆ ต้องมีทุก 0.5 วินาที ตาม `director/craft-card.md` §2 (ข้อนั้นชนะ) กฎนี้ไม่ได้แปลว่าต้องเปลี่ยนฉากทุก 3 วินาที แต่แปลว่าสายตาผู้ชมต้องได้ของใหม่ให้ตามอย่างต่อเนื่อง ถ้าบีทหนึ่งยาว 4 วินาที ให้ใช้การตัดย่อยภายในบีท (ดูหัวข้อ 3) มาช่วย

### 1.4 Seams: overlap 4-8 frames, transition 8-14 frames

Counts are at 30 fps; scale them with the frame rate.

- **Scene change: overlap 4-8 frames.** The incoming scene starts to move before the outgoing one has gone. No frame at the seam is empty, and none is a bare swap of two still layouts.
- **Designed transition (wipe, push, morph, zoom-through): 8-14 frames.** Under 8 reads as a glitch. Over 14 reads as a slow dissolve and drains the pace.
- The seam lands on a sound or a word onset. A smash cut is the one planned exception: 0 frames, once per film, at the reveal.
- Write the overlap and the transition length for every seam in the spec. Check: `director/qa-rubric.md` seam check.

---

## 2. Beat Grids — โครงสร้างจังหวะหลักของคลิป

Beat grid คือแผนที่ของคลิปทั้งไฟล์: แต่ละบีทคือหนึ่งช่วงความคิดหลัก มีหน้าที่ของตัวเอง และมีเวลาที่กำหนดตายตัว เสียงพากย์ ข้อความหลัก และภาพหลักของบีทนั้นต้องเริ่มพร้อมกันที่จุดเริ่มบีท

### 2.1 คลิป 15 วินาที — โครงสร้างเปิดตัว 4 บีท

โครงสร้างนี้ทดสอบแล้วว่าใช้ได้ดีกับคลิปเปิดตัวสินค้า/บริการสั้น ๆ แบ่งเป็น 4 บีทที่เวลา **0 / 3 / 7 / 11 วินาที**

| เวลาเริ่ม | บีท | หน้าที่ | สิ่งที่ต้องเห็น/ได้ยิน |
| --- | --- | --- | --- |
| 0s | 1 — Hook / คำถามเปิด | หยุดนิ้วผู้ชมด้วยคำถามหรือปัญหาที่โดน | เปิดกลางแอ็กชันหรือคำถามตัวใหญ่ ไม่ใช่โลโก้ เสียงพากย์บรรทัดแรกเริ่มที่เฟรมแรก |
| 3s | 2 — มันคืออะไร | ตอบทันทีว่าสิ่งนี้คืออะไร แก้ปัญหาอะไร | สินค้า/บริการปรากฏครั้งแรก ข้อความอธิบายสั้น 1 ประโยค |
| 7s | 3 — หลักฐาน / คุณสมบัติ | ให้เหตุผลที่เชื่อถือได้ | คุณสมบัติหลัก หลักฐาน ตัวเลข หรือภาพการใช้งาน เรียงเป็นจุดสั้น ๆ |
| 11s | 4 — โลโก้ + CTA | ปิดการขายและฝังการจดจำแบรนด์ | โลโก้ lockup เต็มรูปแบบ + คำกระตุ้น (CTA) ค้างจนจบคลิป |

ลักษณะเฉพาะของโครงสร้าง 15 วินาที:

- ช่วง 0–3s สั้นและแรงที่สุด มีหน้าที่เดียวคือไม่ให้ผู้ชมเลื่อนผ่าน
- ช่วง 3–7s และ 7–11s ยาวบีทละ 4 วินาที เพื่อให้มีเวลาแสดงข้อมูลและให้ผู้ชมอ่านทัน (เทียบเวลาอ่านขั้นต่ำใน `director/thai.md` §4)
- ช่วงสุดท้ายยาว 4 วินาที (11–15s) ซึ่งรวมเวลาค้างโลโก้ตามกฎในหัวข้อ 2.3

### 2.2 คลิป 30 วินาที — โครงสร้าง 6 บีท

| เวลาเริ่ม | บีท | หน้าที่ | สิ่งที่ต้องเห็น/ได้ยิน |
| --- | --- | --- | --- |
| 0s | 1 — Hook | ดึงความสนใจด้วยปัญหา คำถาม หรือผลลัพธ์ที่น่าทึ่ง | เปิดกลางเหตุการณ์ ข้อความฮุกตัวใหญ่ เสียงเริ่มทันที |
| 4s | 2 — ปัญหา (Problem) | ขยายปัญหาให้ผู้ชมรู้สึกว่าเรื่องนี้เกี่ยวกับตัวเอง | ภาพสถานการณ์ปัญหา ข้อความสั้นที่พูดถึงความเจ็บปวดของผู้ชม |
| 9s | 3 — สินค้าเข้าสู่จอ (Product enters) | เปิดตัวสินค้า/บริการในฐานะคำตอบ | ช็อตเปิดตัวสินค้าชัดที่สุดของคลิป จังหวะ drop ของดนตรีลงที่ช็อตนี้ |
| 15s | 4 — Feature A | คุณสมบัติหลักข้อแรก พร้อมวิธีใช้หรือผลลัพธ์ | ภาพคุณสมบัติ + ข้อความสั้น + ไฮไลต์คำสำคัญ |
| 21s | 5 — Feature B / หลักฐาน | คุณสมบัติข้อที่สอง หรือหลักฐานยืนยัน เช่น ตัวเลข รีวิว ก่อน–หลัง | เปลี่ยนมุมภาพจากบีทก่อนให้ชัด เพื่อให้รู้สึกว่าเป็นข้อมูลใหม่ |
| 26s | 6 — ข้อเสนอ + CTA + ค้างโลโก้ | ปิดด้วยราคา/ข้อเสนอ คำกระตุ้น และโลโก้ | ราคา (ถ้ามี) ตีลงจออย่างมีน้ำหนัก โลโก้ lockup ค้างจนจบ |

ลักษณะเฉพาะของโครงสร้าง 30 วินาที:

- สองบีทแรก (0–9s) ใช้เล่าเรื่องฝั่งผู้ชมล้วน ๆ ยังไม่ขายของตรง ๆ
- จุดกึ่งกลางคลิป (15s) คือจุดที่ผู้ชมตัดสินใจดูต่อหรือเลื่อนผ่าน จึงวาง Feature ที่แข็งแรงที่สุดไว้ที่บีท 4
- บีทสุดท้ายเริ่มที่ 26s และยาวถึง 30s ให้เวลาทั้งการแสดงข้อเสนอและการค้างโลโก้ในเฟรมเดียวกัน

### 2.2b 45-60 s grid (draft, not yet measured on a finished film)

Scale the 30 s grid by 2 and add one proof beat. Check it against the real voice timing with `scripts/check-strategy.mjs --schedule`.

| Start (60 s film) | Beat | Job |
| --- | --- | --- |
| 0 s | Hook | Problem, question or result in the first 2 s |
| 6 s | Problem | Make it personal to the viewer |
| 16 s | Product enters | The answer, shown once |
| 26 s | Feature A | Main use, with a visible result |
| 38 s | Proof | The problem's own number changes state |
| 50 s | Offer + CTA + logo hold | Ask as text; hold at least 2 s |

For a 45 s film scale all starts by 0.75.

### 2.3 กฎของบีทสุดท้าย

**บีทสุดท้ายของทุกคลิป ต้องค้างโลโก้ lockup เต็มรูปแบบอย่างน้อย 2 วินาที**

- Lockup หมายถึงโลโก้ในรูปแบบสมบูรณ์ (สัญลักษณ์ + ชื่อแบรนด์ + แท็กไลน์ถ้ามี) ไม่ใช่โลโก้เล็กมุมจอ
- 2 วินาทีนี้คือนิ่งแบบตั้งใจ: ไม่มีองค์ประกอบอื่นแย่งความสนใจ อาจมีเพียงการเคลื่อนไหวเบามาก เช่น แสงหรือพื้นหลังขยับช้า ๆ
- ข้อยกเว้น: หนังที่ `ending.mode` เป็น `resolve` (เช่น showcase หรือ reference) ปิดด้วยภาพที่ตอบคำถามเปิด ค้างอย่างน้อย 1.5 วินาที ไม่มี CTA และไม่บังคับโลโก้ (`director/strategy.md` §4)
- ห้ามยัดข้อมูลใหม่ลงในช่วงค้างโลโก้ ราคาและ CTA ต้องปรากฏก่อนหรือพร้อมโลโก้ตั้งแต่ต้นบีทสุดท้าย ไม่ใช่โผล่มาในช่วงท้ายของช่วงค้าง

---

## 5. Hook Timing — สองวินาทีแรกตัดสินทุกอย่าง

### 5.1 กฎของ 2 วินาทีแรก

ผู้ชมตัดสินใจดูต่อหรือเลื่อนผ่านภายใน **2 วินาทีแรก** ดังนั้นช่วงเปิดคลิปห้ามใช้ไปกับพิธีการใด ๆ

- **เปิดกลางแอ็กชัน (mid-action)** — เริ่มตอนเหตุการณ์กำลังเกิดอยู่แล้ว เช่น สินค้ากำลังถูกใช้งาน มือกำลังหยิบของ ภาพก่อน–หลังกำลังเปลี่ยน
- **หรือเปิดด้วยคำถาม/ข้อความฮุกทันที** — คำถามที่ตรงกับปัญหาผู้ชม ขึ้นเต็มจอพร้อมเสียงพากย์บรรทัดแรก
- **ห้ามเปิดด้วยโลโก้ fade-in เด็ดขาด** โลโก้ที่ค่อย ๆ จางเข้ามาบนจอว่าง คือการใช้ 2 วินาทีที่มีค่าที่สุดไปกับสิ่งที่ผู้ชมไม่มีเหตุผลให้สนใจเลย และเป็นสัญญาณของงานโฆษณาแบบเก่าที่ผู้ชมเลื่อนหนีโดยอัตโนมัติ

### 5.2 ตำแหน่งของแบรนด์ในคลิป

แบรนด์ต้องปรากฏแบบค่อยเป็นค่อยไปตามลำดับนี้

1. **ภายในวินาทีที่ 3 อย่างช้าที่สุด** แบรนด์ปรากฏครั้งแรกในฐานะองค์ประกอบสนับสนุน (supporting element) เช่น โลโก้เล็กบนสินค้า ชื่อแบรนด์ในบรรทัดข้อความ หรือสี/สไตล์ของแบรนด์ที่เห็นได้ชัด — เพื่อให้ผู้ชมที่ดูต่อเชื่อมโยงเนื้อหากับแบรนด์ได้ตั้งแต่ต้น
2. **ระหว่างคลิป** แบรนด์อยู่แบบสนับสนุนต่อไป ไม่แย่งบทจากสินค้าและเนื้อหา
3. **ท้ายคลิปเท่านั้น** ที่แบรนด์ขึ้นเป็นพระเอกด้วยโลโก้ lockup เต็มรูปแบบในบีทสุดท้าย ตามกฎค้างโลโก้อย่างน้อย 2 วินาทีในหัวข้อ 2.3

จำลำดับง่าย ๆ: **เนื้อหานำ แบรนด์ตาม ปิดท้ายด้วยแบรนด์เต็มรูปแบบ** — ไม่ใช่กลับกัน

---

## จังหวะหนังเปิดตัว

- ผ่อนจังหวะเมื่อผู้ชมต้องอ่านหรือทำตาม ให้ผลลัพธ์อ่านทันก่อนตัด ไม่เพิ่มข้อมูลเพื่อเติมช่องว่าง
- ช่วงปิดด้วยอุปกรณ์/CTA ถือค้างนานกว่าช็อตอื่นเพื่อให้อ่าน ไม่เร่งตามกฎ 3 วินาทีของคลิปสั้น
- ความยาวช็อตต่อสไตล์ให้วัดจากคลิปอ้างอิงของผู้ใช้ ไม่มีค่าตายตัว


## Director rhythm rules

1. **Rhythm is contrast, drawn as a curve.** Fast everywhere is as flat as slow everywhere.
2. **Grid math.** beat = 60/BPM × fps frames. Fit the grid to detected beats (residual ≤ 15 ms). Test 0.5×/1×/2× tempo.
3. **Density budget.** Allow 2–4 events per bar at the hook, 4–8 at the peak and 1–2 in the resolve. No stretch longer than about 2 bars passes with nothing new.
4. **Shot length by pace.** Calm: median 100–160 frames @60, cap 240. Crisp: 60–90, cap 180. Explainer: cut every 4–6 s, max 7 s.
5. **At each section boundary, change at least 2 things:** scale, speed, ease, camera, density, colour or music texture. Never end two shots the same way.
6. **Allow 3 full-frame hits at most, ≥ 16 beats apart.** Other beats move only the main element.
7. **One speed change, one held breath, one stop before the drop.** The stop is about 1 s of near silence, then picture and sound hit on the same frame. In clips under about 10 s, 0.28 s was enough (one clip). Loudness margins: `director/sound-voice.md` §3.2.
8. **Fast means fewer words, not earlier cuts.**
9. **Cut criteria order:** emotion > story > rhythm > eye trace > screen plane > 3D space. If a cut breaks a rule, the spatial rules go first.
10. **Cut on the event, not the clock.** Cut when the reveal finishes or the text lands, never mid-move. Judge at full speed. Hold 1 beat past "read" before a reveal.
11. **Shot length has a mean and a spread.** Hollywood ASL (average shot length) fell from ~10 s to under 4 s. Short films default to 2–4 s, and holds over 5 s are only for deliberate beats. Mix a few long holds among short cuts in a 1/f-like pattern. More motion inside a shot means a longer shot. Faster cuts mean less motion inside each shot.
12. **Build and release.** Build with shorter holds and tighter framing. Release with a longer hold, less audio and an empty frame.
13. **Beat grid use.** Major events land on bar starts and small events on quarter notes. Not every cut goes on the beat. Hero holds last 2–3 beats. Cuts every 0.5–1 s need a sound hit on each cut.
14. **Motion timing.** Frame count is the energy control: same distance, fewer frames = faster. Use "on ones" (a new frame every frame) for fast readable action and "on twos" for slow, smooth motion. Ease-in-out is the default, and linear is only for loops and tickers. If a move looks jerky, fix the spacing before the easing. Sized anticipation goes before a big move, and logos and cards settle with follow-through.
15. **Captions.** Thai: hold times in `director/thai.md` §4, line rules in §3 (Netflix Thai ≤17 CPS: `director/thai.md` functional rules). English: hold each caption for words × 0.36 s + 0.5 s. Use 2 lines at most, each ≤ 68 % of the width.
16. **Social hook.** Rule §5.1 applies. Something visual changes about every 1.5–4 s, and the viewer gets a new question every 15–25 s (`director/strategy.md` §2). Retention % claims conflict, so use them only as a check, never as a target.
17. **Cut continuity.** An object never changes state or vanishes across a cut without a visible cause. End the shot with the object leaving frame (lift, slide), or keep its state across the cut. Check: list each object's state on both sides of every cut and crop the last and first frame side by side; `scripts/check-seek-page.mjs` (Booster Pack) lists which objects stay, leave or enter at each cut; judging the state change stays a crop check.

## Evidence: talking-head clips

Counts are top 40 vs bottom 40 clips by views.

- **STRONG: longer clips do better.** Median 84.5 s vs 49 s (2026-only 74 vs 49). Do not cut a story short just to be short.
- **WEAK: fewer beats per minute.** 5.7 vs 8.6. Let each point breathe.
- **WEAK: open by addressing the viewer** ("ถ้าคุณ…"). 10/40 vs 3/40.
- **WEAK: include both a proof beat and a twist.** 24 vs 17.
- **WEAK: end with one CTA line.** 31 vs 21.

These come from one sample in one format (talking head), so treat WEAK items as defaults to test, not laws. Contrarian hooks, cut rate, caption position and save/series prompts showed no signal.

