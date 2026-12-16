# พจนานุกรมข้อมูล Pet Care
แยกข้อมูลบุคคล สัตว์ ตารางนัด และผลรักษาเพื่อลดการบันทึกซ้ำ เจ้าของมีสัตว์ได้หลายตัว สัตว์และแพทย์แต่ละรายมีได้หลายนัด หนึ่งนัดมีหลายการรักษาได้ ทุก FK ต้องมีแถวแม่และไม่ลบต่อเนื่อง เพื่อรักษาประวัติ

ใช้ INTEGER AUTOINCREMENT เป็นรหัสถาวร TEXT เก็บภาษาไทย เบอร์โทรที่ขึ้นต้นด้วยศูนย์ วันที่ YYYY-MM-DD และเวลา HH:MM ตามเวลาไทยเพื่อเรียงลำดับได้ REAL รองรับทศนิยม ค่ารักษาแสดงสองตำแหน่ง หากใช้ทำบัญชีควรเปลี่ยนเป็นจำนวนเต็มสตางค์
ช่องที่ไม่มี NOT NULL และไม่ใช่คีย์หลักเว้นว่างได้เมื่อไม่ทราบหรือไม่มีข้อมูล แอปแปลงช่องว่างเป็น NULL จึงเว้นอีเมลได้หลายราย อีเมลที่ระบุห้ามซ้ำภายในตาราง
ดัชนีเฉพาะแถวที่ไม่ยกเลิกบังคับเวลาเริ่มนัดของแพทย์ไม่ให้ซ้ำ รวมถึงตอนเปลี่ยนสถานะกลับมา ใช้ schema.sql เป็นข้อกำหนดจริงสำหรับ CHECK และดัชนีนี้

## owners

ฟิลด์ | ความหมาย | ชนิดและข้อจำกัด
---|---|---
owner_id | รหัสเจ้าของ | INTEGER PRIMARY KEY AUTOINCREMENT
full_name | ชื่อ-นามสกุล | TEXT NOT NULL
phone | เบอร์โทรศัพท์ | TEXT NOT NULL
email | อีเมล | TEXT COLLATE NOCASE UNIQUE
address | ที่อยู่ | TEXT

## pets

ฟิลด์ | ความหมาย | ชนิดและข้อจำกัด
---|---|---
pet_id | รหัสสัตว์เลี้ยง | INTEGER PRIMARY KEY AUTOINCREMENT
owner_id | รหัสเจ้าของ | INTEGER NOT NULL REFERENCES owners(owner_id)
pet_name | ชื่อสัตว์เลี้ยง | TEXT NOT NULL
species | ประเภท | TEXT NOT NULL
breed | สายพันธุ์ | TEXT
gender | เพศ | TEXT NOT NULL
birth_date | วันเกิด | TEXT
weight | น้ำหนัก(กก.) | REAL CHECK(weight > 0)

## veterinarians

ฟิลด์ | ความหมาย | ชนิดและข้อจำกัด
---|---|---
vet_id | รหัสสัตวแพทย์ | INTEGER PRIMARY KEY AUTOINCREMENT
full_name | ชื่อ-นามสกุล | TEXT NOT NULL
specialization | ความเชี่ยวชาญ | TEXT NOT NULL
phone | เบอร์โทรศัพท์ | TEXT NOT NULL
email | อีเมล | TEXT COLLATE NOCASE UNIQUE

## appointments

ฟิลด์ | ความหมาย | ชนิดและข้อจำกัด
---|---|---
appointment_id | รหัสนัดหมาย | INTEGER PRIMARY KEY AUTOINCREMENT
pet_id | รหัสสัตว์เลี้ยง | INTEGER NOT NULL REFERENCES pets(pet_id)
vet_id | รหัสสัตวแพทย์ | INTEGER NOT NULL REFERENCES veterinarians(vet_id)
appointment_date | วันที่นัด | TEXT NOT NULL
appointment_time | เวลา | TEXT NOT NULL
reason | เหตุผล | TEXT NOT NULL
status | สถานะ | TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Confirmed','Completed','Cancelled'))

## treatments

ฟิลด์ | ความหมาย | ชนิดและข้อจำกัด
---|---|---
treatment_id | รหัสการรักษา | INTEGER PRIMARY KEY AUTOINCREMENT
appointment_id | รหัสนัดหมาย | INTEGER NOT NULL REFERENCES appointments(appointment_id)
diagnosis | ผลวินิจฉัย | TEXT NOT NULL
treatment_detail | รายละเอียดการรักษา | TEXT NOT NULL
medication | ยาที่ได้รับ | TEXT
treatment_cost | ค่ารักษา(บาท) | REAL NOT NULL CHECK(treatment_cost >= 0)
treatment_date | วันที่รักษา | TEXT NOT NULL
