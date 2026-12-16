# Pet Care – Veterinary Clinic Management System
โครงงาน IT234 Introduction to Database สำหรับสาธิตการทำงานของคลินิกด้วย Flask, Jinja2 และ SQLite ภาษาไทย มี Chart.js, Lucide และ Kanit ใน static พร้อมไฟล์ลิขสิทธิ์

![ภาพรวม](docs/dashboard.png)

## เปิดบนเครื่อง Windows
เปิด PowerShell ที่โฟลเดอร์ PetCare เครื่องที่ติดตั้งแล้วและมี database.db ใช้เฉพาะบรรทัดสุดท้าย

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path database.db)) { .\.venv\Scripts\python.exe init_db.py }
.\.venv\Scripts\python.exe app.py
```
เปิด http://127.0.0.1:5000/ และหยุดด้วย Ctrl+C ทดสอบด้วย Python 3.13 เครื่องอื่นแนะนำ Python 3.11 ขึ้นไป บน macOS/Linux ใช้ python3 และ .venv/bin/python แทน

## สาธิต
1. เพิ่มเจ้าของด้วยเบอร์ 9–10 หลักขึ้นต้นด้วย 0 แล้วเพิ่มสัตว์ เลือกเจ้าของที่ลงทะเบียน อายุแสดงตามจำนวนเดือนเต็มโดยประมาณ
2. เลือกสัตว์และแพทย์เพื่อสร้างนัด ลองนัดแพทย์ซ้ำเวลาเดิม แล้วเปลี่ยนสถานะในหน้าต่างแก้ไข ปฏิทินเลือกเดือนด้วยลูกศรและกดนัดเพื่อดูรายละเอียด
3. เลือกนัดที่ไม่ยกเลิกเพื่อบันทึกผลรักษา เปลี่ยนสถานะนัดเป็นเสร็จสิ้นแยกต่างหาก เปิดรายละเอียดการรักษาเพื่อพิมพ์ หรือเปิดจากหน้าสัตว์ รายการในตารางเลื่อนด้านข้างได้
4. เปิดภาพรวมดูรายได้ตามวันที่รักษา 6 เดือนรวมเดือนนี้ นับนัดวันนี้ทุกสถานะยกเว้นยกเลิก นัดล่าสุดเรียงตามรหัสที่เพิ่มล่าสุด นัดถัดไปใช้เฉพาะรอยืนยันและยืนยันแล้ว เวลา UTC+7
5. สำรอง database.db เมื่อปิดเซิร์ฟเวอร์แล้วก่อนย้ายข้อมูล init_db.py จะไม่เขียนทับไฟล์เดิม ข้อมูลเริ่มต้น 96 รายการอิงวันสร้างฐาน

## ทดสอบ
```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
npm.cmd install --no-save --no-package-lock playwright-core
node tests/browser.cjs
```
สองบรรทัดท้ายเป็นการทดสอบเพิ่มเติมบน Windows ใช้ Node.js และ Microsoft Edge พอร์ต 5187 ต้องว่าง ทั้งสองชุดสร้างฐานชั่วคราวแยกจากฐานหลัก สคริปต์เบราว์เซอร์เขียนภาพ docs/dashboard.png

## GitHub
สร้าง repository ว่างบน GitHub ตรวจ git status ก่อนเพิ่มไฟล์ ห้ามเผยแพร่ข้อมูลลูกค้าจริง ฐานข้อมูลถูกละเว้นด้วย .gitignore ผู้ดาวน์โหลดสร้างใหม่จาก init_db.py

```bash
git init
git add README.md .gitignore app.py init_db.py schema.sql requirements.txt docs templates static tests
git status
git commit -m "Build Pet Care for IT234"
git remote add origin https://github.com/USERNAME/PetCare.git
git push -u origin HEAD
```
แทน USERNAME ด้วยบัญชีจริง หากมี origin แล้วให้ตรวจ git remote -v และข้ามขั้นตอนเพิ่ม remote

## เอกสาร
[ฐานข้อมูล](docs/database_design.md) · [ER Diagram](docs/er_diagram.dbml) · [ตัวอย่าง SQL](docs/sql_examples.md) · [PythonAnywhere](docs/deployment.md) · [บันทึก AI](docs/ai_log.md)

ระบบสาธิตไม่มีการเข้าสู่ระบบหรือแยกสิทธิ์ ผู้ที่เข้าถึงเว็บสามารถอ่านและเปลี่ยนข้อมูลได้ ใช้เฉพาะข้อมูลจำลอง การค้นหาและกรองทำในเบราว์เซอร์จากข้อมูลที่ Flask อ่านจาก SQLite เมื่อเปิดหน้า เหมาะกับชุดข้อมูลขนาดเล็ก
