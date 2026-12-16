import os
import re
import sqlite3
from datetime import date, timedelta
from flask import Flask, abort, g, jsonify, render_template, request
from init_db import DB, connect, now

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.sort_keys = False
app.config.update(DATABASE=os.getenv('PETCARE_DB', str(DB)), MAX_CONTENT_LENGTH=100000)
queries = {
    'owners': """SELECT o.*, COUNT(p.pet_id) AS pet_count FROM owners o
LEFT JOIN pets p ON o.owner_id=p.owner_id GROUP BY o.owner_id ORDER BY o.owner_id DESC""",
    'pets': """SELECT p.*, o.full_name AS owner FROM pets p
INNER JOIN owners o ON p.owner_id=o.owner_id ORDER BY p.pet_id DESC""",
    'veterinarians': """SELECT v.*, COUNT(a.appointment_id) AS visits FROM veterinarians v
LEFT JOIN appointments a ON v.vet_id=a.vet_id GROUP BY v.vet_id ORDER BY v.vet_id DESC""",
    'appointments': """SELECT a.*, p.pet_name, p.species, o.full_name AS owner, v.full_name AS vet FROM appointments a
INNER JOIN pets p ON a.pet_id=p.pet_id
INNER JOIN owners o ON p.owner_id=o.owner_id
INNER JOIN veterinarians v ON a.vet_id=v.vet_id ORDER BY a.appointment_id DESC""",
    'treatments': """SELECT t.*, a.pet_id, p.pet_name, o.full_name AS owner, v.full_name AS vet FROM treatments t
INNER JOIN appointments a ON t.appointment_id=a.appointment_id
INNER JOIN pets p ON a.pet_id=p.pet_id
INNER JOIN owners o ON p.owner_id=o.owner_id
INNER JOIN veterinarians v ON a.vet_id=v.vet_id ORDER BY t.treatment_date DESC, t.treatment_id DESC""",
}
pages = {
    'index': ('ภาพรวมคลินิก','layout-dashboard',''),
    'pets': ('สัตว์เลี้ยง','paw-print','เพิ่มสัตว์เลี้ยง'),
    'owners': ('เจ้าของสัตว์เลี้ยง','users','เพิ่มเจ้าของ'),
    'veterinarians': ('สัตวแพทย์','stethoscope','เพิ่มสัตวแพทย์'),
    'appointments': ('การนัดหมาย','calendar-days','สร้างนัดหมาย'),
    'treatments': ('ประวัติการรักษา','clipboard-plus','บันทึกการรักษา')
}
labels = {"owner_id":"รหัสเจ้าของ","full_name":"ชื่อ-นามสกุล","phone":"เบอร์โทรศัพท์","email":"อีเมล","address":"ที่อยู่","pet_id":"รหัสสัตว์เลี้ยง","pet_name":"ชื่อสัตว์เลี้ยง","species":"ประเภท","breed":"สายพันธุ์","gender":"เพศ","birth_date":"วันเกิด","weight":"น้ำหนัก(กก.)","vet_id":"รหัสสัตวแพทย์","specialization":"ความเชี่ยวชาญ","appointment_id":"รหัสนัดหมาย","appointment_date":"วันที่นัด","appointment_time":"เวลา","reason":"เหตุผล","status":"สถานะ","treatment_id":"รหัสการรักษา","diagnosis":"ผลวินิจฉัย","treatment_detail":"รายละเอียดการรักษา","medication":"ยาที่ได้รับ","treatment_cost":"ค่ารักษา(บาท)","treatment_date":"วันที่รักษา","owner":"เจ้าของ","vet":"สัตวแพทย์","age":"อายุ","visits":"นัดหมาย","pet_count":"สัตว์เลี้ยง"}
statuses = dict(Pending='รอยืนยัน', Confirmed='ยืนยันแล้ว', Completed='เสร็จสิ้น', Cancelled='ยกเลิก')
months = 'ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.'.split()


def db():
    if 'db' not in g:
        g.db = connect(app.config['DATABASE'])
    return g.db


@app.teardown_appcontext
def close(error):
    if 'db' in g:
        g.db.close()


def rows(sql, args=()):
    return [dict(r) for r in db().execute(sql, args)]


def scalar(sql, args=()):
    return db().execute(sql, args).fetchone()[0]


def fields(table):
    if table not in queries:
        abort(404)
    return [r['name'] for r in rows(f'PRAGMA table_info({table})')]


def summary(moment):
    today = moment.date()
    dates = [today.replace(day=1)]
    for _ in range(5):
        dates.insert(0, (dates[0]-timedelta(days=1)).replace(day=1))
    income = dict(db().execute('SELECT substr(treatment_date,1,7),SUM(treatment_cost) FROM treatments GROUP BY 1 ORDER BY 1'))
    values = [round(income.get(d.isoformat()[:7],0),2) for d in dates]
    counts = [scalar(f'SELECT COUNT(*) FROM {t}') for t in ('pets','owners','veterinarians')]
    counts.append(scalar("SELECT COUNT(*) FROM appointments WHERE appointment_date=? AND status!='Cancelled'",(today.isoformat(),)))
    counts.append(f'฿{values[-1]:,.2f}'.removesuffix('.00'))
    return dict(counts=counts, monthly=values, months=[months[d.month-1] for d in dates],
                species=dict(db().execute('SELECT species,COUNT(*) FROM pets GROUP BY species ORDER BY 2 DESC')))


@app.get('/')
@app.get('/<page>')
def view(page='index'):
    if page not in pages:
        abort(404)
    moment = now()
    today = moment.date()
    data = rows(queries['appointments' if page=='index' else page])
    history = {}
    if page=='pets':
        for r in data:
            r['age'] = '—'
            if r['birth_date']:
                d = date.fromisoformat(r['birth_date'])
                m = (today.year-d.year)*12+today.month-d.month-(today.day<d.day)
                r['age'] = f'{m//12} ปี {m%12} เดือน' if m>=12 else f'{max(0,m)} เดือน'
        for t in rows(queries['treatments']):
            history.setdefault(t['pet_id'],[]).append(t)
    if page=='owners':
        for p in rows('SELECT owner_id,pet_name,species FROM pets'):
            history.setdefault(p['owner_id'],[]).append(p)
    opts = dict(status=statuses, gender={'ผู้':'ผู้','เมีย':'เมีย','ไม่ทราบ':'ไม่ทราบ'})
    if page in ('index','pets'):
        opts['owner_id'] = dict(db().execute("SELECT owner_id,full_name||' · '||phone FROM owners ORDER BY full_name"))
    if page in ('index','appointments'):
        opts['pet_id'] = {p['pet_id']: f"#{p['pet_id']} {p['pet_name']} · {p['owner']}" for p in rows(queries['pets'])}
        opts['vet_id'] = dict(db().execute('SELECT vet_id,full_name FROM veterinarians ORDER BY full_name'))
    if page=='treatments':
        opts['appointment_id'] = {a['appointment_id']: f"#{a['appointment_id']} {a['appointment_date']} {a['appointment_time']} · {a['pet_name']} · {a['owner']} · {a['vet']}" for a in rows(queries['appointments']) if a['status']!='Cancelled'}
    stats = summary(moment) if page=='index' else {}
    upcoming = sorted([a for a in data if a['status'] in ('Pending','Confirmed') and
                       (a['appointment_date'],a['appointment_time']) >= (today.isoformat(),moment.strftime('%H:%M'))],
                      key=lambda a:(a['appointment_date'],a['appointment_time']))[:4] if stats else []
    forms = {t:fields(t) for t in (['pets','appointments'] if stats else [page])}
    return render_template(page+'.html', pages=pages, page=page, labels=labels, today=today.isoformat(),
                           data=data[:5] if stats else data, upcoming=upcoming, opts=opts, history=history,
                           forms=forms, stats=stats, statuses=statuses)


def validate(name, raw):
    if not isinstance(raw,str):
        raise ValueError('ข้อมูลไม่ถูกต้อง')
    v = raw.strip()
    if not v and name in ('email','address','birth_date','weight','breed','medication'):
        return None
    valid = 0<len(v)<=1000
    if name.endswith('_id'):
        valid = bool(re.fullmatch('[1-9][0-9]{0,17}',v))
    elif name=='phone':
        valid = bool(re.fullmatch(r'0[0-9]{8,9}',v))
    elif name=='email':
        valid = bool(re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',v))
    elif name.endswith('_date'):
        try:
            d = date.fromisoformat(v)
            valid = d.isoformat()==v and (name=='appointment_date' or d<=now().date())
        except ValueError:
            valid = False
    elif name=='appointment_time':
        valid = bool(re.fullmatch('([01][0-9]|2[0-3]):[0-5][0-9]',v))
    elif name in ('weight','treatment_cost'):
        valid = bool(re.fullmatch(r'[0-9]{1,10}(\.[0-9]{1,2})?',v)) and (name!='weight' or float(v)>0)
    elif name=='status':
        valid = v in statuses
    elif name=='gender':
        valid = v in ('ผู้','เมีย','ไม่ทราบ')
    if not valid:
        raise ValueError('กรุณาตรวจสอบ'+labels[name])
    return v


@app.post('/api/<table>')
@app.route('/api/<table>/<int:key>',methods=['PUT','DELETE'])
def save(table,key=None):
    pk,*cols = fields(table)
    if key is not None and key>9223372036854775807:
        abort(404)
    if not request.is_json:
        abort(415)
    payload = request.get_json()
    if not isinstance(payload,dict):
        abort(400)
    try:
        with db():
            db().execute('BEGIN IMMEDIATE')
            if request.method=='DELETE':
                cur = db().execute(f'DELETE FROM {table} WHERE {pk}=?',(key,))
            else:
                record = {c:validate(c,payload.get(c,'Pending' if c=='status' else '')) for c in cols}
                if table=='treatments' and not scalar("SELECT COUNT(*) FROM appointments WHERE appointment_id=? AND status!='Cancelled'",(record['appointment_id'],)):
                    raise ValueError('กรุณาเลือกนัดที่ยังไม่ยกเลิก')
                if table=='appointments' and key and scalar('SELECT COUNT(*) FROM treatments WHERE appointment_id=?',(key,)):
                    if record['status']=='Cancelled' or not scalar('SELECT COUNT(*) FROM appointments WHERE appointment_id=? AND pet_id=? AND vet_id=?',(key,record['pet_id'],record['vet_id'])):
                        raise ValueError('มีประวัติการรักษาแล้ว ไม่สามารถยกเลิกหรือเปลี่ยนสัตว์และแพทย์')
                if key is None:
                    cur = db().execute(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' for c in cols)})",tuple(record.values()))
                else:
                    assignments = ','.join(c+'=?' for c in cols)
                    cur = db().execute(f'UPDATE {table} SET {assignments} WHERE {pk}=?',(*record.values(),key))
            if not cur.rowcount:
                return jsonify(error='ไม่พบข้อมูล'),404
            return jsonify(id=key if key is not None else cur.lastrowid)
    except ValueError as e:
        return jsonify(error=str(e)),400
    except sqlite3.IntegrityError as e:
        msg = 'ข้อมูลไม่ถูกต้องหรือไม่มีรายการที่อ้างถึง'
        if 'email' in str(e):
            msg = 'อีเมลนี้ถูกใช้แล้ว'
        elif 'appointments.vet_id' in str(e):
            msg = 'สัตวแพทย์มีนัดในวันและเวลานี้แล้ว'
        elif request.method=='DELETE':
            msg = 'ลบไม่ได้ เนื่องจากมีข้อมูลอื่นอ้างอิงอยู่'
        return jsonify(error=msg),409


@app.get('/treatments/<int:key>/print')
def report(key):
    sql = queries['treatments'].split(' ORDER BY')[0]
    result = rows(sql+' WHERE t.treatment_id=?',(str(key),))
    if not result:
        abort(404)
    return render_template('treatment_print.html',r=result[0],labels=labels)


if __name__=='__main__':
    app.run()


