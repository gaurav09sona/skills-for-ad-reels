# ทิศทางสด: ให้ผู้ใช้เลือกจากภาพตัวอย่างที่ทำจากคำตอบของเขาเอง

รอบ 2 (ลุค) และรอบ 3 (สี ตัวหนังสือ ความลึก การขยับ การเปลี่ยนฉาก ความถี่ เสียง) ไม่ใช้การ์ดตายตัว เอเจนต์อ่านคำตอบรอบ 1 แล้วหารูปแบบ จากนั้นให้ผู้ช่วยเร็วทำภาพตัวอย่างสามทิศทาง ผู้ใช้เลือกจากภาพ ไม่ได้เลือกจากคำบรรยาย

## ขั้นตอน

1. **อ่านรูปแบบจากคำตอบ** เขียนสั้น ๆ ลง `<โฟลเดอร์งาน>/boards/live/brief.md`
   - คำของผู้ใช้ที่บอกรสนิยม (คัดตรง ๆ ไม่แปลงเป็นภาษาการตลาด)
   - สิ่งที่ห้าม จาก `notMe`
   - คนดูรู้จักสินค้าแค่ไหน จาก `viewer` ถ้าคนดูยังไม่รู้จักสินค้า ทุกทิศทางต้องโชว์วิธีทำงานได้ชัดตาม `director/explain.md` ทิศทางต่างกันที่ลุค ไม่ใช่ที่ความชัด
   - ข้อเท็จจริงของงาน: แพลตฟอร์ม สัดส่วนจอ พาดหัวจริง ประโยคจริง ชื่อสินค้า สีโลโก้ถ้ามี
   - ค่าที่ผู้ใช้ล็อกแล้ว (ถ้ามี) ห้ามเปลี่ยน
   - สามทิศทางที่ต่างกันจริง แต่ละทิศทางเป็นประโยคเดียว: ทิศทางแรกตรงคำเขาที่สุด ทิศทางที่สองไปทางที่เขาบอกว่ารัก ทิศทางที่สามคือทางเลือกที่ต่างชัด
2. **ให้ผู้ช่วยเร็วทำภาพ** เรียกผู้ช่วยรุ่นเร็วสามตัวพร้อมกัน (Claude Code: Agent `model: "haiku"`) ตัวละหนึ่งทิศทาง ใช้ข้อความสั่งด้านล่าง
3. **ประกอบบอร์ด** รัน `node scripts/board.mjs live --project <โฟลเดอร์งาน>` แล้วส่งทุกรูปจากบรรทัด `IMAGE` เข้าแชท
4. **ถามป๊อปอัปเดียว** ตัวเลือก A B C ตามการ์ด ข้อแรกคือคำแนะนำ มีช่องพิมพ์เอง ถ้าผู้ใช้บอกว่าชอบบางส่วนจากหลายทิศทาง ให้ทำรอบใหม่หนึ่งรอบจากส่วนที่เขาชอบ
5. **บันทึก** อ่าน `d<ตัวอักษร>.json` ของทิศทางที่เลือก แล้ว `answer` ทุกคีย์ที่ยังอยู่ใน `ASK` ตามค่าในไฟล์ รหัส `recipe` `technique` `layout` ให้เอเจนต์เลือกจาก `choice-menu.mjs` ให้เข้ากับทิศทางนั้น แล้วเขียนในสรุปว่าเอเจนต์เลือกให้

## ข้อความสั่งผู้ช่วย (เติมในวงเล็บเหลี่ยม)

```text
Write two files, nothing else.
Direction: [ประโยคเดียวของทิศทางนี้]
User words: [คำของผู้ใช้จาก brief.md]
Never: [สิ่งที่ห้าม]
Viewer: [ระดับการรู้จักและสิ่งที่ต้องเข้าใจ จาก viewer]
Locked: [ค่าที่ล็อกแล้ว หรือ none]
Real copy: headline "[พาดหัวจริง]", line "[ประโยครองจริง]", product "[ชื่อสินค้า]"
Style id: choose one from [รายการ 12 รหัสใน looks/families.md] that fits the direction.

1) [โฟลเดอร์งาน]/boards/live/d[A|B|C].html
   One page, exactly 1600x900 px, body margin 0, no scroll.
   Top 600 px: the hero frame of this direction ([16:9 หรือ 9:16 ตามงาน] centred), with the real copy.
   Bottom 300 px: three small frames side by side, labelled 1 2 3 in Thai-free digits,
   showing how one moment moves or changes scene in this direction (start, middle, end).
   Draw everything with HTML, CSS and inline SVG. Fonts: Google Fonts with Thai support only.
   No external images, no copied logos, no real screenshots. It must look finished and specific to this product.
2) [โฟลเดอร์งาน]/boards/live/d[A|B|C].json
   {"label": "2-5 everyday Thai words a person can picture",
    "desc": "one short Thai sentence: what the viewer sees, and why it fits the user's own words",
    "style": "<style id>",
    "color": "<name>: <bg> <ink> <accent> <secondary> as hex",
    "type": "<Google font display>/<body>",
    "depth": "flat|soft|deep", "motion": "smooth|bounce|snap|float|spring",
    "transition": "cut|slide|fade|morph|zoom|wipe", "pace": "slow|medium|fast|build",
    "sound": "<music feel in Thai>, soft|steady|punchy|build"}
Reply with only the two paths.
```

## กติกา

- ภาพตัวอย่างใช้พาดหัวและประโยคจริงของงานเสมอ ห้ามใช้ข้อความสมมติ เพราะผู้ใช้ต้องเห็นคลิปของตัวเอง
- สามทิศทางต้องต่างกันที่เห็นได้ทันที (สี ความลึก หรือวิธีเล่า) ไม่ใช่ต่างแค่เฉดสี
- ห้ามเปิดหรืออ่านไฟล์ HTML ของผู้ช่วยเองในหน้าหลัก ดูได้แค่รูปบอร์ดเมื่อต้องตรวจว่าภาพพังไหม
- ถ้าภาพไหนพังหรือว่าง ให้สั่งผู้ช่วยตัวนั้นทำใหม่หนึ่งครั้ง ก่อนส่งบอร์ด
- ถ้าเครื่องไม่มีผู้ช่วยรุ่นเร็ว ให้เอเจนต์ทำสามไฟล์เอง ตามสเปกเดียวกัน
