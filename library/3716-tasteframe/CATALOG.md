# CATALOG

เปิดไฟล์นี้เมื่อ `.tasteframe-state.json` อยู่ในเฟสที่ต้องใช้พาธแล้ว เปิดแถวของเฟสนั้นแถวเดียว ห้ามเปิดระหว่าง `phase` เป็น `interview`

| เปิดเมื่อ phase | ไฟล์ |
|---|---|
| ทุกเฟส | `SKILL.md` |
| `interview` | `director/taste-interview.md`, `templates/taste-profile.md` (ตัวตรวจเขียน `.tasteframe-state.json` เอง ห้ามแก้มือ) |
| `brief` | `director/brief.md`, `templates/brief.md`, `templates/scenes/` |
| `director` | `director/craft-card.md`, `director/plan.md`, `director/idea.md`, `director/story.md`, `director/brand.md`, `director/visual.md`, `director/explain.md`, `director/camera-light.md`, `director/rhythm-cutting.md`, `methods/routing.md`, `templates/direction.json`, `templates/storyboard.json`, `templates/shotlist.md`, `templates/sound-design.json` |
| `director` และต้องออกแบบเสียง | `director/sound-voice.md` |
| `director` และผู้ใช้เลือกลุคแล้ว | บล็อกเดียวของ `looks/families.md` ผ่าน `scripts/section.mjs looks/families.md "## <id>"` |
| `director` และทำคลิปโซเชียล | `reference/director/social.md` |
| `assets` หลัง `packageStatus: confirmed` | `ops/assets-gate.md`, `reference/ops/media-sources.md` เมื่อต้องตรวจแหล่งสื่อ |
| `build` หลัง `packageStatus: confirmed` | บล็อกตระกูลลุคที่เลือกใน `looks/families.md`, JSON จาก `scripts/study-ref.sh` (ถ้าผู้ใช้ส่งลิงก์ตัวอย่าง), `engines/build.md`, `director/craft-card.md`, `director/thai.md` |
| `build` และแผนมีช็อต 3D | `reference/engines/3d-scenes.md` |
| `qa` หลัง `packageStatus: confirmed` | `director/craft-card.md`, `director/qa.md`, `director/qa-rubric.md`, `director/tells-registry.md`, `engines/model-routing.md`, `scripts/extract-qa-frames.sh`, `scripts/contact-sheet.sh`, `scripts/verify.sh` |
| `render` หลัง `packageStatus: confirmed` | `engines/render.md`, `director/process.md`, `director/sound-voice.md`, `scripts/mix-vo.sh`, `scripts/mix-full.sh`, `scripts/verify.sh` |
| `render` และผู้ใช้ขอส่งงานไปตัดต่อต่อ | `engines/capcut-export/README.md` เท่านั้น ห้ามเปิดก่อนผู้ใช้ขอ |
| เมื่อต้องใช้กติกาการถาม หรือข้อยกเว้น | `ops/governance.md` อ่านเฉพาะหัวข้อที่ต้องใช้ |
| เมื่อตรวจที่มาของวัสดุ | `NOTICE.md` |

`director/shot-recipes.md`, `looks/techniques.md` เปิดทีละรายการในเฟส `director` หลังผู้ใช้เลือกทิศทาง ห้ามอ่านทั้งไฟล์

`ops/governance.md` ไม่ใช่ใบอนุญาตให้เริ่มสร้างภาพ การสร้างภาพเริ่มที่แถว `build`
