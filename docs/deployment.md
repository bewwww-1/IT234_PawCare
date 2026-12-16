# นำ Pet Care ขึ้น PythonAnywhere
เผยแพร่แล้วที่ [Pet Care](https://sorasak1.pythonanywhere.com/) วันที่ 16 ธันวาคม 2569 ด้วยข้อมูลจำลอง รอบนี้เปิดถึง 16 มกราคม 2570 ต่ออายุที่ Web > Run until 1 month from today ก่อนหมดอายุ บัญชีนี้ใช้ Python 3.10 และติดตั้งไลบรารีแยกไว้ใน ~/PetCare/vendor โดยเพิ่ม ~/PetCare และ ~/PetCare/vendor ใน sys.path ของ WSGI สำรอง WSGI เดิมไว้ที่ ~/AQUAE_wsgi_before_petcare_*.bak ขั้นตอนด้านล่างสำหรับติดตั้งใหม่ด้วย virtualenv อ่านประกอบ [คู่มือ Flask ของ PythonAnywhere](https://help.pythonanywhere.com/pages/Flask/)

1. อัปโหลดไฟล์โครงการเข้า /home/USERNAME/PetCare หรือ clone จาก GitHub ผ่าน Bash console แทน USERNAME ทุกตำแหน่งด้วยชื่อบัญชี ไม่ต้องส่ง .venv และ node_modules ขึ้นไป
2. เลือก Python รุ่นที่บัญชีรองรับให้ตรงกันทั้ง virtualenv และ Web ตัวอย่างนี้ใช้ 3.11 รันใน Bash

```bash
cd ~/PetCare
python3.11 -m venv ~/.virtualenvs/petcare
source ~/.virtualenvs/petcare/bin/activate
python -m pip install -r requirements.txt
test -f database.db || python init_db.py
python -m unittest discover -s tests -v
```

3. ที่ Web เลือก Add a new web app แล้วเลือก Manual configuration และ Python รุ่นเดียวกับข้อ 2 ระบุ Virtualenv เป็น /home/USERNAME/.virtualenvs/petcare และ Source code เป็น /home/USERNAME/PetCare
4. เปิดไฟล์ WSGI ของเว็บนี้แล้วใช้เนื้อหาดังนี้

```python
import sys
sys.path.insert(0, '/home/USERNAME/PetCare')
from app import app as application
```

5. จับคู่ URL /static/ กับ /home/USERNAME/PetCare/static/ เท่านั้น เก็บ database.db นอก static กด Reload แล้วเปิด URL จากหน้า Web ตรวจกราฟและแบบฟอร์ม หากเกิดข้อผิดพลาดให้ดู Error log ตรวจพาธ รุ่น Python และสิทธิ์เขียนโฟลเดอร์ฐานข้อมูล
6. สำรองฐานข้อมูลก่อนอัปเดตโค้ด อย่ารันเซิร์ฟเวอร์พัฒนาบนโฮสต์ เพิ่มระบบยืนยันตัวตนและกำหนดสิทธิ์ก่อนให้ผู้ใช้ภายนอกเข้าถึงข้อมูลจริง

