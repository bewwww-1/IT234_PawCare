# SQL ที่ใช้จริงใน app.py

## owners
LEFT JOIN คงเจ้าของที่ยังไม่มีสัตว์ COUNT รหัสสัตว์จะได้ศูนย์

```sql
SELECT o.*, COUNT(p.pet_id) AS pet_count FROM owners o
LEFT JOIN pets p ON o.owner_id=p.owner_id GROUP BY o.owner_id ORDER BY o.owner_id DESC;
```

## pets
จับคู่สัตว์กับเจ้าของผ่าน owner_id

```sql
SELECT p.*, o.full_name AS owner FROM pets p
INNER JOIN owners o ON p.owner_id=o.owner_id ORDER BY p.pet_id DESC;
```

## veterinarians
นับทุกนัดรวมที่ยกเลิก แพทย์ที่ไม่มีนัดยังปรากฏ

```sql
SELECT v.*, COUNT(a.appointment_id) AS visits FROM veterinarians v
LEFT JOIN appointments a ON v.vet_id=a.vet_id GROUP BY v.vet_id ORDER BY v.vet_id DESC;
```

## appointments
อ่านชื่อสัตว์ เจ้าของ และแพทย์ เรียงตามนัดที่เพิ่มล่าสุด

```sql
SELECT a.*, p.pet_name, p.species, o.full_name AS owner, v.full_name AS vet FROM appointments a
INNER JOIN pets p ON a.pet_id=p.pet_id
INNER JOIN owners o ON p.owner_id=o.owner_id
INNER JOIN veterinarians v ON a.vet_id=v.vet_id ORDER BY a.appointment_id DESC;
```

## treatments
เริ่มจากการรักษา ย้อนไปยังนัดเพื่อหาสัตว์ เจ้าของและแพทย์ หนึ่งแถวต่อการรักษา

```sql
SELECT t.*, a.pet_id, p.pet_name, o.full_name AS owner, v.full_name AS vet FROM treatments t
INNER JOIN appointments a ON t.appointment_id=a.appointment_id
INNER JOIN pets p ON a.pet_id=p.pet_id
INNER JOIN owners o ON p.owner_id=o.owner_id
INNER JOIN veterinarians v ON a.vet_id=v.vet_id ORDER BY t.treatment_date DESC, t.treatment_id DESC;
```

## การเขียนและสรุปข้อมูล
แทน ? ด้วยค่าผ่าน sqlite3.execute แยกจากข้อความ SQL โดยเลือกชื่อตารางและคอลัมน์จากรายการที่กำหนดในแอป

```sql
INSERT INTO owners(full_name,phone,email,address) VALUES(?,?,?,?);
UPDATE owners SET full_name=?,phone=?,email=?,address=? WHERE owner_id=?;
DELETE FROM owners WHERE owner_id=?;
SELECT substr(treatment_date,1,7),SUM(treatment_cost) FROM treatments GROUP BY 1 ORDER BY 1;
```
