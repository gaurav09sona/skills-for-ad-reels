> Phase file. Paths are from the skill root. `SKILL.md` rules win over this file.
>
> **ล็อกเฟส:** เปิดไฟล์นี้เมื่อ `.tasteframe-state.json` เป็น `"phase": "qa"` และ `"packageStatus": "confirmed"` เกต DNA ตกถ้าเฟรมทำตามจุดที่ดูถูกของตระกูลลุคที่เลือก หรือไม่มีจุดที่ดูแพงของมัน แม้ `scripts/verify.sh` จะผ่าน `verify.sh` ตรวจได้แค่ไฟล์เปิดได้ ไม่ได้ตรวจว่าภาพเหมือนตัวอย่าง

## เฟส 5 — เกทคุณภาพ (QA Gates) — ต้องผ่านครบทั้ง 5 เกท

### เกท 0: ตัวตรวจอัตโนมัติ (ฉบับ Pro เท่านั้น ฉบับ Free ไม่มีไฟล์ `scripts/qa-check.sh` ให้ข้ามไปเกท 1 รีลสั้นทั้งสองฉบับใช้ `scripts/check-reel.mjs` ตาม `methods/short-reel.md`)
รันก่อนดูภาพทุกครั้ง: `bash scripts/qa-check.sh <หน้า.html> [ไฟล์.mp4] [เวลาตัดตามแผน เช่น "2.4,5.1"] --size 1080x1920`
- หน้า HTML ต้องมี `window.DUR` และ `window.seek(t)` ลูกศรหรือขีดชี้ใส่ `data-qa="decor"` กล่องแคปชันใส่ `data-qa="caption"` กล่อง UI ของสินค้าใส่ `data-qa="ui"` เพื่อยกเว้นด่านตัวอักษร 40px และด่านเวลาอ่าน
- `scripts/lint-text.mjs` (เรียกใน qa-check.sh) ตรวจข้อความทุก 0.1 วินาที: กล่องในขอบปลอดภัย คำไทยไม่แตกกลางคำ คีย์กับแคปชันไม่ซ้ำคำ (คีย์ใส่ `.key` หรือ `data-qa="key"`) ขอบปรับได้ด้วย `--top --bottom --left --right`
- คลิปที่มีเสียงพูดและคำบนจอ ให้เติม `--cues cues.json` ท้ายคำสั่ง ไฟล์นี้เป็น `[{"text":"คำบนจอ","start":วินาทีในคลิป}]` เรียงตามลำดับบนจอ `start` = เวลาเริ่มคำจาก STT ระดับคำ + จุดเริ่ม VO ในคลิป `scripts/check-word-sync.mjs` อ่านคำจากหน้าจริงทีละเฟรม คำบนจอที่ไม่ได้ขึ้นทีละคำ ใส่ทั้งวลีเป็น cue เดียว ข้อความที่วาดบน canvas อ่านไม่ได้ สคริปต์จะหยุดและบอก ให้ตรวจมือตามเกท 1
- ERROR หรือ FAIL ต้องแก้ก่อนไปเกทถัดไป WARN ให้เปิดดูเฉพาะเวลาที่มันบอก
- รอบส่งงาน (ใส่ไฟล์ MP4) ต้องมี `--strategy strategy.json` และ `--cues cues.json` เสมอ ขาดอันใดอันหนึ่ง = FAIL ตัวตรวจที่รันไม่ได้ (เช่นไม่มี puppeteer-core) = FAIL ไม่ใช่ "ข้าม" และห้ามเขียนว่า "ถูกต้องโดยการออกแบบ" งานที่ไม่มีหน้า HTML ให้ใส่ `none --no-page "เหตุผล"` งานที่ไม่มีคำพูดบนจอให้ใส่ `--no-captions "เหตุผล"`
- รอบส่งงานเขียนใบรับ `.tasteframe-qa.json` ในโฟลเดอร์งาน `scripts/guard.mjs check-deliver` (เรียกจาก `scripts/verify.sh`) ไม่ปล่อยงานถ้าไม่มีใบรับที่ผ่าน หรือไฟล์ที่ส่งไม่ใช่ไฟล์เดียวกับที่ตรวจ
- ป้ายที่บอกชื่อแท่งหรือวัตถุใส่ `data-label-for="<id ของวัตถุ>"` (R13: ป้ายหายก่อนวัตถุ = ERROR) เฟรม 0 ต้องไม่ใช่ภาพเฉลย (`render-check.sh` frame-0 spoiler) เสียงทั้งมิกซ์ต้อง −14 LUFS ±1 ปรับระดับทั้งมิกซ์ได้ แม้เสียงพูดเป็นไฟล์ที่ผู้ใช้ให้มา
- ส่งเฉพาะบรรทัดผลไปให้ผู้ตรวจ ไม่ต้องส่งเฟรม

- กลยุทธ์: เติม `--strategy strategy.json` ท้ายคำสั่ง ฉบับ Free ตรวจด้วยตาตามตารางท้าย `director/strategy.md`

### เกท 1: เฟรมนิ่งตามบีท
ใช้ `scripts/extract-qa-frames.sh` ดึงเฟรมที่ขอบบีททุกจุด + กลางบีท แล้ว **เปิดดูทุกเฟรม** ตรวจตามลำดับความถี่ของปัญหา: ระยะห่าง/การจัดวางล้นขอบ, ข้อความทับขอบเฟรมหรือหลุด safe zone (เนื้อหาสำคัญต้องอยู่ในช่วงกลาง 75% แนวตั้งของเฟรม 9:16 เพราะ UI แพลตฟอร์มบังบน–ล่าง), องค์ประกอบโผล่ก่อนทางเข้าหรือค้างหลังทางออก, สี hero ซ้ำเกิน 1 องค์ประกอบ, ลำดับเลเยอร์ผิด (grain/vignette ต้องอยู่บนสุด)

**คำตรงเสียง (ทุกฉบับ เมื่อมีเสียงพูดและคำบนจอ):** เสียงพูดคือนาฬิกาของคำบนจอ ห้ามพิมพ์คำด้วยอัตราคงที่ ดึงเวลาคำจาก STT ระดับคำของไฟล์ VO จริง เปิดเฟรมที่ตัวแรกของแต่ละคำโผล่ แล้วเทียบกับเวลาพูด คำต้องโผล่ห่างเวลาพูดไม่เกิน 70 ms (ราว 2 เฟรมที่ 30 fps) ทั้งก่อนและหลัง ฉบับ Pro ใช้ `--cues` ในเกท 0 ฉบับ Free เปิดเฟรมเทียบเอง
หลักฐาน: คลิปที่เจ้าของงานยอมรับคลาดสูงสุด 27 ms คลิปพิมพ์อัตราคงที่คลาด 173–747 ms ค่า 70 ms เป็นเพดานเริ่มต้น [?] ยังไม่เคยทดสอบช่วง 30–170 ms

### เกท 2: ตัวอักษรไทย
ตรวจจากเฟรมเดียวกับเกท 1: ไม่มีกล่อง tofu, วรรณยุกต์เกาะพยัญชนะถูกต้องทุกคำ, ขึ้นบรรทัดใหม่เฉพาะจุดตัดวลี ไม่ตัดกลางคำ, ข้อความแอนิเมชันทีละตัวอักษรใช้ grapheme cluster (เกทนี้เคยจับบั๊กคำว่า "คือ" สระหลุดได้จริง)

### เกท 3: Determinism
เรนเดอร์เฟรมเดิมซ้ำ (หรือเรนเดอร์คลิปซ้ำช่วงสั้นๆ) แล้วเทียบ — ต้องเหมือนกันทุกพิกเซล ถ้าไม่เหมือน ให้ล่าหา random ที่ไม่ seed, timer, หรือแอสเซทที่โหลดไม่ทัน ห้ามปล่อยผ่าน

### เกท 4: ไฟล์สุดท้าย
รัน `scripts/verify.sh <ไฟล์> 1080 1920 <ความยาวตามแผน>` บนไฟล์ที่จะส่งมอบจริง: codec ต้องเป็น h264, ขนาดถูกต้อง, ความยาวคลาดเคลื่อนไม่เกิน ±0.15 วินาที, มีแทร็กเสียงถ้าแผนมีเสียง

### เกท 5: DNA Check (ตรวจเทียบ TASTE.md)

เปิด TASTE.md เทียบกับเฟรมและตัวเลือกจริงทีละหมวด: สีตรงพาเลตต์โปรไฟล์ไหม, ฟอนต์และน้ำหนักตัวอักษรใช่ตัวที่โปรไฟล์ระบุไหม, บุคลิกการเคลื่อนไหว (easing signature, ความเด้ง/ลื่น/กระแทก) ตรงไหม, จังหวะตัดอยู่ในช่วงตัวเลขของโปรไฟล์ไหม, เสียงพากย์และ SFX ตรง sound signature ไหม, มีรายการใน do-not-do list โผล่มาไหม และคำถามตัดสินสุดท้าย: **"ถ้าเอาโลโก้ออก เฟรมนี้ยังบอกได้ไหมว่าเป็นงานของแบรนด์นี้ — หรือมันคือคลิป AI ทั่วไป?"** ถ้าตอบว่าแยกไม่ออก เกทนี้ตก ให้แก้ที่ตัวเลือก (สี/จังหวะ/motion) ไม่ใช่แก้ที่การตกแต่งเพิ่ม เกทนี้คือเกทที่ห้ามละเว้นที่สุดของสกิล เพราะมันคือเหตุผลที่สกิลนี้มีอยู่

**ตรวจความเข้าใจ (เมื่อ `viewer` อยู่สามระดับแรก):** ปิดเสียงแล้วดูแผ่นรวมเฟรม 1 fps ทีละช่วง แต่ละช่วงต้องตอบได้ว่า "ตอนนี้ใครทำอะไร แล้วได้ผลอะไร" ถ้าช่วงไหนตอบไม่ได้ หรือมีของเคลื่อนพร้อมกันเกินหนึ่งจุด หรือป้ายอยู่ห่างจากของที่มันพูดถึง ให้แก้ตาม `director/explain.md`

**วงจรแก้ (fix loop)**: เกทไหนตก → แก้ที่ต้นเหตุ → เรนเดอร์ใหม่ → ดึงเฟรมตรวจซ้ำ → ผ่านแล้วค่อยไปต่อ ถ้าแก้ 3 รอบยังไม่ผ่าน ให้รายงานผู้ใช้ว่าเกทไหนตกและเพราะอะไร พร้อมทางเลือก — ห้ามส่งมอบงานที่เกทตกโดยเงียบๆ

### แผ่นวิจารณ์ (Critique Sheet) — ให้คะแนนหลังผ่านเกททั้ง 5

เกททั้ง 5 คือผ่าน/ไม่ผ่าน ส่วนแผ่นนี้คือ "ดีแค่ไหน" — กรอกทุกครั้งก่อนส่งมอบ บันทึกผลลงช่อง `qa.critiqueRounds` ใน `direction.json` ของโปรเจกต์ ให้คะแนนแต่ละด้าน 0–10 แล้วถ่วงน้ำหนัก:

| ด้าน | น้ำหนัก | ดูจากอะไร |
|---|---|---|
| ไอเดียและความเป็นแบรนด์เฉพาะตัว | 25% | ผ่าน competitor-swap ไหม, signatureDevice ชัดและกลับมาปิดที่ CTA ไหม |
| ความชัดของข้อความและการเปิดคลิป | 15% | one-message จำได้ในครั้งเดียว, hook หยุดนิ้วใน 2 วิแรก |
| องค์ประกอบภาพ (composition) | 15% | ลำดับสายตา, เลเยอร์, safe zone, hero color เดียวต่อเฟรม |
| ตัวอักษรไทยและแคปชัน | 15% | grapheme ไม่แตก, อ่านทัน, ไม่ล้นขอบ, ตัดบรรทัดถูกจุด |
| แอสเซทและความจริงของหลักฐาน | 10% | ทุก claim มี proofAsset จริง, provenance ครบ |
| สีและความตรง DNA | 10% | ตรงพาเลตต์/ฟอนต์/จังหวะของ TASTE.md |
| เสียง | 5% | ตรง sound signature, SFX มีหน้าที่ ไม่รก |
| ความเนี้ยบของโมชั่น (motion polish) | 5% | จังหวะ HIT→hold, stagger, ไม่มีท่าซ้ำจำเจ |

**เพดานแข็ง (Hard Caps) — โดนข้อใดข้อหนึ่ง คะแนนรวมถูกกดทันทีไม่ว่าด้านอื่นจะดีแค่ไหน:**

- **หลักฐานปลอมหรือข้ออ้างไม่มีที่มา** (แต่ง UI/ตัวเลข/รีวิวขึ้นเอง) → คะแนนรวมสูงสุด **3/10** และถือว่าเกทตก ต้องแก้ก่อนส่งมอบเสมอ (ซ้ำกับกฎเหล็กข้อ 9)
- **สลับคู่แข่งแล้วยังใช้ได้ (competitor-swap fail)** → ด้านไอเดีย/แบรนด์เป็น 0 และคะแนนรวมสูงสุด **5/10**
- **ตัวอักษรไทยพัง**: สระ/วรรณยุกต์หลุดจากพยัญชนะ หรือแคปชันล้นจนอ่านไม่ได้ → ด้านตัวอักษรเป็น 0 และคะแนนรวมสูงสุด **5/10**
- **รายการใน do-not-do list ของ TASTE.md โผล่ในคลิป** → คะแนนรวมสูงสุด **4/10**
- **ทางเข้าเหมือนกันทุกบีท** (ท่าเดียวซ้ำทั้งคลิป) → ด้านโมชั่นสูงสุด 3 และคะแนนรวมสูงสุด **6/10**

ประกอบการตรวจทุกครั้งด้วย `director/tells-registry.md` — คลังอาการ "ดูเป็น AI" ที่ต้องไล่เช็กทีละข้อ (รายการต้องห้ามใน TASTE.md ชนะ registry เสมอเมื่อขัดกัน)

**ลำดับการแก้ (fix priority) — แก้ตามลำดับนี้เท่านั้น ห้ามข้ามไปขัดเงาก่อนแก้โครง:** ไอเดีย → ความชัดของการเปิดคลิป → องค์ประกอบภาพ → ตัวอักษรไทย/แคปชัน → แอสเซทและหลักฐาน → สี → เสียง → ความเนี้ยบของโมชั่น

**วินัยของวงจรวิจารณ์:** ทำได้สูงสุด **3 รอบ** แต่ละรอบแก้เฉพาะ **3 ประเด็นที่สำคัญที่สุด** ตามลำดับการแก้ด้านบน แล้วตรวจใหม่ทั้งแผ่น ครบ 3 รอบแล้วยังคะแนนรวมต่ำกว่า 7/10 หรือยังติด hard cap ให้รายงานผู้ใช้พร้อมคะแนนและประเด็นที่เหลือ — ห้ามวนแก้ไม่รู้จบและห้ามส่งมอบเงียบๆ

> **Governance (phase 5, exception hook, not a routine gate):** QA fixes inside the confirmed package are class A: fix by the fix order and the critique loop, then report. If QA finds a taste or direction problem the package did not cover (the DNA check says the film is not this brand, or a fix touches the TASTE.md do-not-do list), that is a `ops/governance.md` §9 exception: show options, ask once, record the answer in the profile or brief.

### QA orchestration

The lead agent (director tier) keeps the project, TASTE.md, `direction.json` and every decision, and never opens raw frames or long logs. Parallel QA subagents on the cheapest vision tier that still reads well (default Haiku-class) look at frames and return a short verdict. Only the lead orders fixes, changes direction or accepts a deviation, and the lead records the result in the `qa` field of `direction.json`. Work split, verdict format and the Layer 0–3 flow (ffmpeg filter, sheets, full frames, 12-frame strips): `engines/model-routing.md` §0–§6.

- **Two QA modes, chosen by what must be judged:**
  - **FULL-FRAME** — เฟรมเดี่ยวคุณภาพเต็ม อ่านทีละใบ ใช้เมื่อต้องตัดสินระดับพิกเซล: องค์ประกอบภาพ/คอมโพสิชัน (เกท 1), ตัวอักษรไทยและ grapheme (เกท 2), และเฟรมนิ่งเทียบ DNA (เกท 5)
  - **CONTACT SHEET** — `scripts/contact-sheet.sh`, 2 fps (a frame every 0.5 s), JPEG, one sheet per beat or span, at most 30 cells per sheet, every cell labelled with seconds. Cell size follows the QA model's budget class (default HIGH: 240 px for 9:16, 320 px for 16:9). It judges **pacing, dead or still frames and whether a transition exists**. **Never use it to judge text, pixel detail or smoothness.** Full parameters: `engines/model-routing.md` §4–§5.
  - **REVIEW PACK (Booster Pack)** — `scripts/film-review.sh <mp4> <outdir> "<hit times>" ["<planned cuts>"]` runs Layer 0, the overview sheet, a full-size sheet of every hit and a strip per hit in one call. Use it instead of building sheets by hand; every hit beat must be in the list.
  - **Layer 0 first, strips for smoothness:** run Layer 0 (ffmpeg cuts, motion peaks, dead frames; 0 vision tokens) before any visual check. Spots a sheet flags (cuts, peaks, stepped transitions) get a 12-frame strip at source fps (`scripts/contact-sheet.sh --strip`). After a fix, re-check only the fixed span.
- **คนตรวจต้องไม่ใช่คนทำ:** แผ่นวิจารณ์และ hard caps ให้ซับเอเจนต์ที่ไม่ได้เขียนฉากนั้นเป็นคนให้คะแนน ชั้นผู้กำกับห้ามให้คะแนนงานของตัวเองแล้วอนุมัติเอง

## Critic rules

1. **Self-critique before the first render.** Write the 3 notes a tough director would give, and fix them.
2. **Watch it like the audience first.** Make a preview, measurements and 12 fps contact sheets. Add consecutive frames around fast effects. Check the first second after each scene change. Check 8 beats frame by frame for whole-frame pulsing.
3. **Review order:** sound → rhythm → camera → direction → frames.
4. **Use a clean-context reviewer.** It gets only the video, brief, spec and storyboard. Every finding cites a frame number. "All pass" with no evidence is rejected.
5. **A verifier tries to refute each P0/P1.** It drops issues that are invisible at normal speed.
6. **Gate:** 11 rubric dimensions scored 1–5. Every dimension needs ≥ 3, Finish and Sync need 5, and the mean must be ≥ 4.2. No open P0 is allowed. Stop after 5 rounds at most, then state what would still change.
7. **Carry check.** Reject a cut where the carrier was replaced, even if the rhythm passes.
8. **Transcribe the voice back** and compare it to the script.

## Control & QA additions

1. Lock the key still before motion. (dsk)
2. Motion budget per shot: 1 subject action, 1 camera move, 1 environment motion. (dsk)
3. Handoff: last frame of beat N = first frame of N+1. (mmx, ✔ with cinetic continuity) Object state across a hard cut: `director/rhythm-cutting.md` Director rhythm rule 17.
4. Never-ship list: page chrome, slide layouts, invented stats, slogan copy. (mmx)
5. Failure codes + cheapest fix first. 3 failed designs → redesign the shot. (dsk)
6. NOTE.md at delivery: what is real vs generated. No self-certify. (mmx)
7. **Frame-diff scan before eyes.** Measure the mean frame difference (`tblend=all_mode=difference,signalstats`). Flag spikes over 3× the median that are not planned cuts. Flag still spans of 1 s or more. Look only at flagged spots.
8. **Strips by frame number.** Pull strips with `select='between(n\,N\,N+22)*not(mod(n-N\,2))'`. Do not seek with `-ss` for QA strips. It landed on the wrong frames.
9. **No line crosses a card.** At every reveal, no border, connector or dashed frame may cut through another element. A boundary frame wraps its contents with margin.
10. **Brand word must be heard.** Measure every spoken brand mention in the final mix. Each one stays within 3 dB of the others. A hit SFX or music swell never lands on it.
11. **Speech-to-text cannot judge a homophone brand.** Scribe can write a Thai brand name as a different English spelling in every take. If the transcript differs only in spelling, make a short A/B clip and let the user choose by ear.
12. **Review at full size.** Study references and review our frames at native size (720+ px wide), side by side at the same size. Never judge look or motion from 200–300 px tiles or 1–2 fps sheets. Judge smoothness from consecutive-frame bursts at native fps. `scripts/film-review.sh` (Booster Pack) builds the full-size hit sheet and the strips.
13. **Every hit beat is in every review sheet.** A frame sample that skips a hit proves nothing. Every check list includes caption vs 3D screens and signs.
14. **Board match.** A motion pass keeps the approved still's framing and exposure at every approved hero time. Passing scripted checks does not prove the frame matches the board. Check: at each hero time, subject fill within ±0.05 and hero mean luma (the hero box: head or face) within ±15 % of the approved still (`scripts/check-seek-page.mjs --board`, Booster Pack; without it, crop the frame beside the still at the same size). Label cap height 16–18 px at 720 wide, measured on the crop.
15. **Checks inside a shot miss three things.** Each cut, each text card under a beam and each caption line need their own check: cut continuity (`director/rhythm-cutting.md` rule 17), glow over text (`director/camera-light.md` Light 13), caption vs voice (`director/thai.md` functional rules).
16. **Seek-page checker (Booster Pack).** Run `scripts/check-seek-page.mjs` on every 3D / 2.5D seek page before the review pack. Fix every FAIL first. A new geometry check uses model-tight boxes; crop a few flagged times before ordering a fix round.

## Checking a reviewer's claims
A low-resolution review can call motion in flight a glitch, or a write-on line clipped text.
Open a full-size frame before fixing any picture claim. Skip false claims and record them.
Use a second reviewer before you act on a low score that does not match the frames.
