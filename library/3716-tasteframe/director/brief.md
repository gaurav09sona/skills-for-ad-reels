> Phase file. Paths are from the skill root. `SKILL.md` rules win over this file.
>
> **ล็อกเฟส:** เปิดไฟล์นี้เมื่อ `.tasteframe-state.json` เป็น `"phase": "brief"` ถ้ายังเป็น `interview` ให้กลับไปถามผู้ใช้

## เฟส 1 — บรีฟรายคลิป (Brief)

บรีฟคือเอกสารรายคลิป ส่วน TASTE.md คือเอกสารรายแบรนด์ — เริ่มเฟสนี้ด้วยการโหลด TASTE.md ของโปรเจกต์ก่อนเสมอ บรีฟห้ามขัดกับโปรไฟล์ ถ้าขัดกันให้ถามผู้ใช้ว่านี่คือข้อยกเว้นเฉพาะคลิปนี้หรือจะแก้โปรไฟล์ ใช้ `templates/brief.md` กรอกให้ครบทุกช่อง ถ้าผู้ใช้ตอบไม่ได้ ให้เสนอค่าเริ่มต้น (ที่มาจากโปรไฟล์ก่อนเสมอ) และขอการยืนยันเป็นข้อๆ อย่าเดาแล้วลุย ถ้าโหมดเอนจินยังไม่ถูกบันทึกในเฟส 0 เอเจนต์ให้ตัดสินจากฟีลงานในโปรไฟล์เองและบันทึกลง TASTE.md — ห้ามถามชื่อเอนจินกับผู้ใช้ (governance ข้อ 5)

สิ่งที่ต้องได้จากเฟสนี้:

- **กลุ่มเป้าหมาย** ใครดู ดูที่ไหน (TikTok / Reels / Shorts / หน้าเว็บ)
- **กฎข้อความเดียว (one-message rule)** ประโยคเดียวที่ผู้ชมต้องจำได้หลังดูจบ เขียนออกมาเป็นตัวอักษร — ถ้าบรีฟมี 3 ข้อความ ให้ตัดเหลือ 1 แล้วที่เหลือเป็นหลักฐานประกอบ
- **Hook ใน 2 วินาทีแรก** ภาพและข้อความแรกที่หยุดนิ้วโป้งได้ ระบุให้ชัดว่าเป็นภาพอะไร ข้อความอะไร — ห้ามเปิดคลิปด้วยโลโก้ fade-in
- **CTA ท้ายคลิป** การกระทำเดียวที่อยากให้ผู้ชมทำ (กดตะกร้า, ทักแชต, จอง, สมัคร)
- **สเปกแพลตฟอร์ม** ค่าเริ่มต้น: 9:16, 1080×1920, ฉบับร่าง 30fps (ฉบับจริง 60fps เมื่อมี 3D กล้องเคลื่อน หรือปากตัวละคร), 15 หรือ 30 วิ ตามที่บรีฟระบุ ความยาวนี้คือค่าที่ส่งให้ `scripts/verify.sh` — เปลี่ยนเฉพาะเมื่อผู้ใช้ระบุ
- **โทน** คำคุณศัพท์ 2–3 คำ + คลิปอ้างอิงถ้ามี
- **ของที่ต้องมี / ของที่ห้าม** แอสเซทบังคับ ราคาที่ห้ามแต่ง คำที่ห้ามใช้
- **Purpose and format (ask before any style).** Read `methods/routing.md`, Format fit. Record the primary platform, the one outcome that matters, and the visual format.

จบเฟส: สรุปบรีฟให้ผู้ใช้เห็นและทวนแก้ แล้วผ่านด่านยืนยันบรีฟ (`summary --stage brief` แล้ว `confirm-brief`) ตามหัวข้อ "ด่านยืนยัน" ใน `SKILL.md` บรีฟจะถูกทวนอีกครั้งในแพ็กเกจตอนปิดสัมภาษณ์ (ข้ามการสัมภาษณ์ได้เฉพาะภายใต้**โหมดสร้างเลย**เท่านั้น — ผู้ใช้สั่งข้าม/ย่อการสัมภาษณ์อย่างชัดแจ้งและบันทึกไว้ในช่อง "โหมดสร้างเลย" ของบรีฟ ตามนิยามใน `ops/governance.md` ข้อ 8 คำสั่งลอยๆ ว่า "ไม่ต้องถาม" โดยไม่มีการบันทึกไม่ถือว่าเปิดโหมด)

> **Governance (phase 1):** stage 2 (project) of the one interview (`ops/governance.md` §2). After `confirm-package`, follow the confirmed brief and report. A blocking fact the interview missed takes the §9 route: ask once, record it in the brief.

### คลังข้อเท็จจริงของสินค้า (Subject Inventory) — ทำพร้อมบรีฟทุกครั้ง

ก่อนจบเฟสนี้ ให้รวบรวม **ข้อเท็จจริงที่เป็นของสินค้า/แบรนด์นี้โดยเฉพาะ 8–12 ข้อ** ลงในส่วนที่ 11 ของบรีฟ (`templates/brief.md`) — นี่คือวัตถุดิบของข้ออ้าง (claim) ทุกข้อที่จะใช้ในคลิป ข้อเท็จจริงที่ดีต้อง "เป็นของเราคนเดียว" คือคู่แข่งพูดประโยคเดียวกันไม่ได้ เช่น:

- ตัวเลขจริงที่วัดได้: ความเข้มข้น, ขนาด, เวลา, ราคา, จำนวนลูกค้า, ระยะทาง — พร้อมที่มา
- วัสดุ ส่วนผสม กระบวนการผลิต หรือวิธีใช้ที่เฉพาะตัว
- หลักฐานที่มีอยู่จริง: เอกสารสเปก, ผลทดสอบ, รีวิวลูกค้าจริง, ภาพถ่ายสถานที่จริง
- คำพูดที่ลูกค้าใช้เรียกสินค้า/ปัญหาจริง (จากแชต รีวิว หรือคำของผู้ใช้)

ทุกข้อต้องมีช่อง **sourceOfTruth** กำกับ: มาจากไฟล์ไหน คำยืนยันของผู้ใช้ หรือหน้าเว็บจริงใด ข้อที่ยังยืนยันไม่ได้ให้ติดป้าย "รอการยืนยัน" — ข้อเท็จจริงที่ยังไม่ยืนยัน **ห้าม** ถูกใช้เป็น claim ในเฟส 2 จนกว่าผู้ใช้จะยืนยัน ถ้ารวบรวมได้ไม่ถึง 8 ข้อที่ยืนยันแล้ว ให้ถามผู้ใช้เพิ่มแทนการเดา — คลังนี้ตื้นเมื่อไหร่ คลิปจะลอยเป็นงาน AI ทั่วไปเมื่อนั้น เพราะไม่มีอะไรที่เป็นของแบรนด์จริงๆ ให้เล่า

## Word map (ทำก่อนงานภาพทุกชิ้น)

ไฟล์ `word-map.json` ในโฟลเดอร์งาน เป็นรายการ `[{"text":"คำ","start":1.10,"end":1.28}]` เวลาเป็นวินาทีในคลิป การตัด ซับไตเติล เอฟเฟกต์ และสื่อทุกชิ้นอิงเวลาจากไฟล์นี้ ตัวตรวจไม่ให้เข้าเฟส build ถ้าไม่มีไฟล์นี้

1. มีวิดีโอหรือเสียงแล้ว: `python scripts/word-map.py <ไฟล์> --out word-map.json --language th`
2. มีแค่ไอเดีย: เขียนบท ทำเสียงพากย์ แล้วรันคำสั่งข้อ 1 กับไฟล์เสียงนั้น
3. ใช้ ElevenLabs: ส่งไฟล์ไป scribe_v2 แบบ `timestamps_granularity=word` เก็บคำตอบเป็น JSON แล้วรัน `python scripts/word-map.py --scribe-json <ไฟล์> --out word-map.json`
4. เสียงไม่ได้เริ่มที่วินาที 0 ให้เติม `--offset <วินาทีที่เสียงเริ่มในคลิป>`
5. ไม่มีเสียงพูด และผู้ใช้สั่งเอง: เขียน `{"noVoice":"<เหตุผล>"}` ลงไฟล์นี้

ข้อ 1 ใช้ faster-whisper (ฟรี ทำงานในเครื่อง) ภาษาไทยต้องลง `pythainlp` ด้วย ไม่อย่างนั้นคำจะแตกเป็นชิ้นเล็ก ให้รันกับไฟล์เสียงพูดล้วน ไม่ใช่มิกซ์ที่มีเอฟเฟกต์ เพราะเสียงอื่นทำเวลาคำแรกเพี้ยน ชื่อยี่ห้อภาษาอังกฤษในเสียงไทยอาจถอดผิด ให้เทียบกับบททุกครั้ง

### Millisecond timing and the fallback ladder

Speech-to-text timing is good to about 0.1 s. Subtitles and pop-ups need better. When a script exists, use the aligner route. It adds `start_ms` and `end_ms` next to `start` and `end`. Old readers keep working.

**Fix the text before trusting the timing.** Timing is only as good as the words. A wrong word moved mean timing error from 35 ms to 124 ms in a test. Read the `.qa.json` file (`look_at`) after every run.

Pick the first row that fits:

| Situation | Command | Words | Timing |
|---|---|---|---|
| Script exists | `--text script.txt` | exact | median about 16 ms |
| Script, many English or trading words | `--text script.txt --scribe-json reply.json` | exact | Scribe clock merged: best on English words |
| No script, Scribe works | `--scribe` (costs credits) or `--scribe-json reply.json --align` | about 0.15% wrong | same aligner |
| No script, no Scribe | `--gemini` (through agy, no ElevenLabs credits) | about 0.7% wrong. Read it once | same aligner |
| No network | no flag (local Whisper) | about 14% wrong. Correct by hand, then rerun with `--text` | about 0.1 s until corrected |

The aligner needs optional packages and a 3 GB first download. If they are missing, the script says so and uses the plain route.

Where it fails, check by eye:
- English words. Median error 31 ms. Add the Scribe clock, or pass `--lex` with a Thai spelling.
- A /s/ sound after a pause. The start lands 130 to 150 ms late, on the vowel.
- Brand names right after a pause. Up to 309 ms late.
- Long spoken numbers. Confidence near 0. They appear in `look_at`.
- Script edited after the voice was recorded. The run still passes. Read `look_at`.

**Limit: human Thai speech is untested.** All scored audio was synthetic. The offsets were measured on synthetic voices, and one model card reports a different offset on human interviews. For a real voice, measure a few word starts by ear or waveform first. Apply any shift with `--offset-ms`.

## กลยุทธ์คลิป (ทำก่อนเขียนบท)

กรอก `strategy.json` ตาม `director/strategy.md` ก่อนจบเฟสนี้ ตัวตรวจไม่ให้เข้าเฟส director ถ้าไม่มีไฟล์นี้ โหมด Faceless กลยุทธ์คุมบทและเสียงทั้งหมด โหมด On-Camera กลยุทธ์คุมแค่การตัดต่อ ห้ามเขียนคำพูดของคนในคลิปใหม่

## Director rules for the brief

1. **Pre-fill first, then ask.** The agent fills the brief from evidence: site, copy, colours, logo and real product facts. It asks only what it cannot infer. All questions go in one batch at the start, with each default written out. It follows a recommend-first interview style: recommend first and show pictures first.
2. **One takeaway.** Name the one thing the viewer must leave with, plus one subject, one goal and one turn. If the user gives none, propose one.
3. **One-line spec.** ratio · res@fps · length · BPM · pace (calm/crisp) · sound mode · must it read muted?
4. **Taste dials.** Score the brand on 5 opposing pairs (−2…+2), using evidence. Reduce the result to an energy axis and a tone axis, then write it as one sentence.
5. **Format row.** Pick a row (launch 20–45 s, loop 4–15 s, sting 3–8 s, walkthrough 20–90 s, explainer 30/60 s). The row sets beat count, copy budget and deliverables.
6. **Real material only.** Every product claim, number or UI on screen traces to a real source (brag). Tone and jokes are free. Private or customer data is faked or frozen before the UI is rebuilt.
7. **Bans are the QA contract.** Copy the hard bans into the brief. List brand exceptions beside them. Critics check the film against this list.
8. **References are measured.** Measure each reference in numbers: shot lengths, still share, cuts, easing. Mark each technique as adopt or reject. Ask how close the copy should be.
9. **Awareness stage.** Name the viewer's awareness stage before line 1 (unaware → story open, most-aware → offer), from the `viewer` key. If the viewer does not know the product yet, follow `director/explain.md`. (Schwartz, o)
10. **Idea test.** Cover the logo. If a competitor could run the same film, the idea is weak (mmx; the formal gate is in `director/plan.md` §2.0).
