import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'database.db'


def now():
    return datetime.now(timezone(timedelta(hours=7)))


def connect(path):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con


def initialize(path=DB):
    if Path(path).exists():
        raise FileExistsError('มีฐานข้อมูลอยู่แล้ว กรุณาสำรองและย้ายไฟล์ก่อน')
    con = connect(path)
    today = now().date()
    with con:
        con.executescript((ROOT / 'schema.sql').read_text(encoding='utf8'))
        for i, name in enumerate('กมลวรรณ ธนกร สุภาวดี ณัฐพล ปวีณา ศิริพร อาทิตย์ พิมพ์ชนก ธีรภัทร วิภาดา มานะ พัชรา'.split()):
            surname = 'ใจดี รักสุข บุญมี วงศ์แก้ว ศรีทอง แสงจันทร์ สุขใจ ยิ้มแย้ม ทองดี พูนทรัพย์ ชัยกุล นาคงาม'.split()[i]
            con.execute('INSERT INTO owners VALUES(NULL,?,?,?,?)',
                        (name+' '+surname, f'08123456{i:02}', f'owner{i}@example.com', f'{12+i}/4 ถ.ลาดพร้าว กรุงเทพฯ'))
            vet = 'ปิยะ ชนิดา พลอยใส ธนา รัตนา ดนัย ปรียา วรพล ธิดา นรินทร์ จิราภา ศุภชัย'.split()[i]
            specialty = 'อายุรกรรม ศัลยกรรม ทันตกรรม โรคผิวหนัง จักษุวิทยา สัตว์พิเศษ โรคหัวใจ เวชศาสตร์ฉุกเฉิน'.split()[i%8]
            con.execute('INSERT INTO veterinarians VALUES(NULL,?,?,?,?)',
                        (vet+' '+'ทองดี พูนทรัพย์ ชัยกุล นาคงาม ใจดี รักสุข บุญมี วงศ์แก้ว ศรีทอง แสงจันทร์ สุขใจ ยิ้มแย้ม'.split()[i], specialty, f'09245678{i:02}', f'vet{i}@example.com'))
        for i, name in enumerate('โมจิ ลัคกี้ ถุงเงิน มะลิ โกโก้ ซูชิ ชูใจ มะตูม ไข่ตุ๋น ข้าวปั้น ทองเอก ใบบัว ไมโล พุดดิ้ง ส้มส้ม น้ำตาล บัวลอย มะขาม ถั่วงอก ฟ้าใส'.split()):
            species, breed, weight = [
                ('แมว','เปอร์เซีย',4),('สุนัข','โกลเด้น',24),('กระต่าย','ฮอลแลนด์ลอป',1.6),
                ('สุนัข','ชิบะ',9),('แมว','วิเชียรมาศ',3.5),('สุนัข','ปอมเมอเรเนียน',3),
                ('แมว','บริติช',5),('สุนัข','บีเกิล',11),('สุนัข','คอร์กี้',12),('นก','ค็อกคาเทล',0.1)][i%10]
            con.execute('INSERT INTO pets VALUES(NULL,?,?,?,?,?,?,?)',
                        (i%12+1,name,species,breed,['ผู้','เมีย'][i%2],(today-timedelta(days=200+i*95)).isoformat(),weight))
        for i in range(32):
            day = today-timedelta(days=(19-i)*9) if i<20 else today+timedelta(days=max(0,i-27))
            status = 'Completed' if i<20 else ['Confirmed','Pending','Confirmed','Cancelled'][i%4]
            reason = 'ตรวจสุขภาพ ฉีดวัคซีน ตรวจผิวหนัง ติดตามอาการ ตรวจช่องปาก'.split()[i%5]
            con.execute('INSERT INTO appointments VALUES(NULL,?,?,?,?,?,?)',
                        (i%20+1,i%12+1,day.isoformat(),f'{9+i%10:02}:30',reason,status))
            if i<20:
                diagnosis, detail, med = [('สุขภาพปกติ','ตรวจร่างกายทั่วไป',None),('สุขภาพปกติ','ให้วัคซีนประจำปี',None),('ผิวหนังอักเสบ','ตรวจและทำความสะอาดผิว','ยาทาผิว'),('แผลดีขึ้น','ล้างแผล',None),('พบหินปูน','ทำความสะอาดฟัน',None)][i%5]
                con.execute('INSERT INTO treatments VALUES(NULL,?,?,?,?,?,?)',
                            (i+1,diagnosis,detail,med,450+(i*371)%1500,day.isoformat()))
    con.close()


if __name__ == '__main__':
    initialize()

