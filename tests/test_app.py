import tempfile
import unittest
from pathlib import Path
from app import app, queries, summary, now
from init_db import initialize, connect


class Clinic(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name)/'test.db'
        initialize(path)
        old = app.config['DATABASE']
        self.addCleanup(app.config.update, DATABASE=old, TESTING=False)
        app.config.update(DATABASE=str(path), TESTING=True)
        self.client = app.test_client()
        self.db = connect(path)
        self.addCleanup(self.db.close)

    def test_pages(self):
        self.assertEqual(5, self.db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchone()[0])
        self.assertEqual(1,self.db.execute('PRAGMA foreign_keys').fetchone()[0])
        self.assertFalse(self.db.execute('PRAGMA foreign_key_check').fetchall())
        for t in queries:
            self.assertGreaterEqual(self.db.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0],10)
        for p in ['',*queries,'treatments/1/print']:
            self.assertEqual(200,self.client.get('/'+p).status_code)

    def test_crud_and_join(self):
        owner=dict(full_name='ทดสอบ',phone='0812345678',email='test@example.com')
        pet=dict(pet_name='บ๊อบ',species='แมว',gender='ผู้',weight='4')
        vet=dict(full_name='คุณหมอ',phone='021234567',specialization='ทั่วไป')
        visit=dict(appointment_date='2026-01-01',appointment_time='07:00',reason='ตรวจ')
        treatment=dict(diagnosis='ปกติ',treatment_detail='ตรวจแล้ว',treatment_cost='555',treatment_date=now().date().isoformat())
        records=[]
        def add(t,row,col,value):
            url='/api/'+t
            key=self.client.post(url,json=row).json['id']
            url+='/'+str(key)
            row[col]=value
            self.assertEqual(200,self.client.put(url,json=row).status_code)
            self.assertIn(value,self.client.get('/'+t).get_data(as_text=True))
            pk=self.db.execute(f'PRAGMA table_info({t})').fetchone()['name']
            self.assertEqual(value,self.db.execute(f'SELECT {col} FROM {t} WHERE {pk}=?',(key,)).fetchone()[0])
            records.append((url,t,pk,key))
            return str(key)
        pet['owner_id']=add('owners',owner,'full_name','เจ้าของใหม่')
        self.assertEqual(409,self.client.post('/api/owners',json=owner).status_code)
        visit['pet_id']=add('pets',pet,'pet_name','มูมู่')
        visit['vet_id']=add('veterinarians',vet,'full_name','หมอดี')
        treatment['appointment_id']=add('appointments',visit,'reason','ตรวจซ้ำ')
        self.assertEqual(409,self.client.post('/api/appointments',json=visit).status_code)
        cancelled=self.client.post('/api/appointments',json=dict(visit,status='Cancelled')).json['id']
        self.assertEqual(400,self.client.post('/api/treatments',json=dict(treatment,appointment_id=str(cancelled))).status_code)
        self.assertEqual(409,self.client.put('/api/appointments/'+str(cancelled),json=visit).status_code)
        self.client.delete('/api/appointments/'+str(cancelled),json={})
        with app.app_context():
            before=summary(now())
            key=add('treatments',treatment,'diagnosis','เรียบร้อย')
            self.assertEqual(555,summary(now())['monthly'][-1]-before['monthly'][-1])
        printed=self.client.get('/treatments/'+key+'/print').get_data(as_text=True)
        for name in ['มูมู่','เจ้าของใหม่','หมอดี','เรียบร้อย']:
            self.assertIn(name,printed)
        for url,*_ in records[:-1]:
            self.assertIn('อ้างอิง',self.client.delete(url,json={}).json['error'])
        for url,t,pk,k in reversed(records):
            self.assertEqual(200,self.client.delete(url,json={}).status_code)
            self.assertIsNone(self.db.execute(f'SELECT * FROM {t} WHERE {pk}=?',(k,)).fetchone())

    def test_invalid(self):
        for t in queries:
            r=dict(self.db.execute(f'SELECT * FROM {t} LIMIT 1').fetchone())
            r={k:str(v or '') for k,v in r.items()}
            for k,v in dict(owners=('phone','abc'),pets=('weight','0'),appointments=('status','X'),
                            veterinarians=('email','bad'),treatments=('treatment_cost','-1')).values():
                if k in r:
                    self.assertEqual(400,self.client.post('/api/'+t,json={**r,k:v}).status_code)
            if t=='pets':
                self.assertEqual(409,self.client.post('/api/pets',json=dict(r,owner_id='9999')).status_code)
            if t=='appointments':
                self.assertEqual(400,self.client.post('/api/appointments',json=dict(r,appointment_date='2026-02-30')).status_code)
