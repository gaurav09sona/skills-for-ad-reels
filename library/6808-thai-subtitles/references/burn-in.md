# Burn ซับไทยลงวิดีโอ

สคริปต์ใช้ ffmpeg ตัวกรอง `subtitles` (libass) ซึ่งจัดสระ/วรรณยุกต์ไทยถูกเมื่อ ffmpeg ถูก build กับ HarfBuzz
(ทดสอบแล้วบน macOS กับ ffmpeg จาก Homebrew)

## เช็กเครื่องก่อน
```bash
ffmpeg -hide_banner -filters | grep -E " subtitles | ass "
```
ไม่มี → ffmpeg รุ่นนั้นไม่มี libass: ติดตั้งรุ่นเต็ม (macOS `brew install ffmpeg`, Windows `winget install Gyan.FFmpeg` รุ่น full)

## ทดสอบคำจริงก่อนใช้งานจริง (ครั้งแรกของทุกเครื่อง)
burn ซับ 1 ประโยคที่มีคำยาก เช่น "นี้ ใช้ ด้วย ที่ปั้นน้ำ กี่โมง" แล้วซูมดูภาพ:
สระบน + วรรณยุกต์ต้องซ้อนกันถูก ไม่ทับ ไม่ลอยไปตัวอื่น · ไม่ผ่าน → เปลี่ยนฟอนต์ (`--font "Noto Sans Thai"`) หรือเปลี่ยน ffmpeg

## ฟอนต์ไม่ได้ติดตั้งในเครื่อง
วางไฟล์ .ttf ไว้ในโฟลเดอร์ แล้วใช้ `--fonts-dir path/to/fonts --font "ชื่อฟอนต์" --font-file path/to/fonts/ไฟล์.ttf`

## ทางเลือกถ้าเครื่องไม่มี libass
เอาไฟล์ `subs/subtitles-th.srt` ไปใส่ใน CapCut / Premiere / DaVinci แล้วตั้งสไตล์ตามสเปก
(เครื่องมือเหล่านี้จัดสระไทยถูก) — เวลายังมาจาก timestamp ของเสียงเหมือนเดิม

## ข้อควรระวัง
- burn ซับ **ก่อน** ต่อฉากจบ/ฉากเปิด ถ้าต่อฉากเปิดทีหลัง ต้อง `--offset` เท่าความยาวฉากเปิด
- คลิปจากมือถือ (MOV) อาจหมุนภาพหลัง burn → เช็กกว้าง×สูงหลัง burn ทุกครั้ง
- อย่า burn ซ้ำลงไฟล์ที่ burn แล้ว — burn จาก `edit/picture.mp4` เสมอ
