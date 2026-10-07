import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from bakai.career import CareerEngine, canonical_url, checksum
from bakai import core, backup

def profile():
    return {'name':'Test Person','headline':{'pt':'Operações','en':'Operations'},'summary':{'pt':'Perfil fictício','en':'Fictional profile'},'skills':[{'name':'Excel','level':'intermediate','evidence':'KNOWN','source':'test fixture'},{'name':'SQL','level':'basic','evidence':'LEARNING','source':'test fixture'}],'experiences':[{'pt':'Experiência fictícia de teste','en':'Fictional test experience','source':'fixture'}],'education':[],'projects':[],'languages':[]}

def job():
    return {'company':'Fixture company','title':'Operations Analyst Jr','country':'BR','location':'São Paulo','source':'TEST_FIXTURE','official_url':'https://example.com/jobs/123','requirements':['Excel'],'requirements_complete':True,'seniority':'JUNIOR','work_mode':'HYBRID','language':'Portuguese','demo':True}

class CareerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.e=CareerEngine(self.root/'bakai.sqlite',self.root/'career');self.e.save_profile(profile(),'fixture',True)
    def tearDown(self): self.temp.cleanup()
    def open_job(self):
        j=self.e.add_job(job());self.e.verify(j['id'],'VERIFIED_OPEN',j['official_url'],'Fixture page has apply control','test_fixture');return j['id']
    def packet(self):
        ident=self.open_job();self.e.enqueue(ident,'APPLY_FIRST');self.e.prepare(ident,'PT_BR');return ident
    def test_01_add_job(self): self.assertEqual(self.e.add_job(job())['status'],'DISCOVERED')
    def test_02_duplicates_url_and_identity(self):
        self.e.add_job(job());x=job();x['official_url']+='?utm_source=linkedin';self.assertEqual(self.e.add_job(x)['status'],'DUPLICATE')
        x['official_url']='https://example.org/new';self.assertEqual(self.e.add_job(x)['status'],'DUPLICATE')
    def test_03_closed_removed(self):
        ident=self.open_job();self.e.enqueue(ident,'APPLY_FIRST');j=self.e.get_job(ident);self.e.verify(ident,'CLOSED',j['official_url'],'Closed fixture','test_fixture');self.assertEqual(self.e.get_job(ident)['queue'],'REJECTED')
    def test_04_classification(self):
        ident=self.open_job();self.assertEqual(self.e.classify(ident)['category'],'APLICAR_AGORA')
    def test_05_verified_queue_only(self):
        j=self.e.add_job(job())
        with self.assertRaises(ValueError): self.e.enqueue(j['id'],'APPLY_FIRST')
        self.e.verify(j['id'],'VERIFIED_OPEN',j['official_url'],'Fixture page open','test_fixture')
        self.assertEqual(self.e.enqueue(j['id'],'APPLY_FIRST')['queue'],'APPLY_FIRST')
    def test_06_packet(self):
        a=self.e.application(self.packet());self.assertFalse(a['approved']);self.assertIn('do_not_claim',a['packet']);self.assertIn('SQL',a['packet']['do_not_claim'])
    def test_07_record_application_approval_and_duplicate(self):
        ident=self.packet()
        with self.assertRaises(ValueError):self.e.track(ident,'Applied',True,'test')
        self.e.approve(ident,True,'human fixture approval');self.assertEqual(self.e.track(ident,'Applied',True,'manual fixture submit')['status'],'Applied')
        with self.assertRaises(ValueError):self.e.track(ident,'Applied',True,'duplicate')
    def test_08_follow_up(self):
        ident=self.packet();self.e.approve(ident,True,'test');self.e.track(ident,'Applied',True,'manual fixture','2026-10-15');self.assertEqual(self.e.application(ident)['follow_up_date'],'2026-10-15')
    def test_09_pt(self):self.assertIn('Experiência fictícia',self.e.cv('PT_BR'))
    def test_10_en_nl(self):self.assertIn('Fictional test experience',self.e.cv('EN_NL'))
    def test_11_invented_skill_and_learning(self):
        with self.assertRaises(ValueError):self.e.cv('PT_BR',selected_skills=['Rust'])
        with self.assertRaises(ValueError):self.e.cv('EN_NL',required_claims=['SQL'])
    def test_12_existing_backup_restore(self):
        ident=self.packet();content=b'fixture docx bytes';import hashlib
        sha=hashlib.sha256(content).hexdigest();self.e.register_import({'sha256':sha,'name':'fixture'},content)
        with patch.object(core,'DATA',self.root),patch.object(backup,'DATA',self.root):
            b=backup.create_backup(self.root/'backups');self.assertEqual(backup.verify_restore(b['path'])['integrity'],'ok')
        import zipfile
        with zipfile.ZipFile(b['path']) as z:z.extract('bakai.sqlite',self.root/'restore')
        recovered=CareerEngine(self.root/'restore/bakai.sqlite',self.root/'recovered');self.assertEqual(recovered.profile()['name'],'Test Person');self.assertEqual(recovered.application(ident)['status'],'PREPARED');recovered.restore_import(sha,self.root/'recovered.docx');self.assertEqual((self.root/'recovered.docx').read_bytes(),content)
    def test_profile_change_invalidates_approval(self):
        ident=self.packet();self.e.approve(ident,True,'test');p=profile();p['summary']['pt']='Changed';self.e.save_profile(p,'change',True)
        with self.assertRaises(ValueError):self.e.track(ident,'Applied',True,'test')
    def test_unreviewed_profile(self):
        self.e.save_profile(profile(),'draft');ident=self.packet()
        with self.assertRaises(ValueError):self.e.approve(ident,True,'test')
    def test_stale_verification(self):
        ident=self.open_job();j=self.e.get_job(ident);j['verified_at']=(datetime.now(timezone.utc)-timedelta(days=8)).isoformat();self.e.save_job(j)
        with self.assertRaises(ValueError):self.e.enqueue(ident,'APPLY_FIRST')
    def test_closed_invalidates_approval(self):
        ident=self.packet();self.e.approve(ident,True,'test');j=self.e.get_job(ident);self.e.verify(ident,'CLOSED',j['official_url'],'closed','test_fixture')
        with self.assertRaises(ValueError):self.e.track(ident,'Applied',True,'test')
    def test_senior_not_apply_first(self):
        j=job();j['seniority']='HEAD';j['title']='Head of Operations';a=self.e.add_job(j);self.e.verify(a['id'],'VERIFIED_OPEN',j['official_url'],'fixture','test_fixture')
        with self.assertRaises(ValueError):self.e.enqueue(a['id'],'APPLY_FIRST')
    def test_unknown_requirements_not_apply_now(self):
        j=job();j['requirements_complete']=False;ident=self.e.add_job(j)['id'];self.assertEqual(self.e.classify(ident)['category'],'STRETCH_CONTROLADA')
    def test_url_safety(self):
        for url in ['http://example.com/job','https://localhost/job','https://127.0.0.1/job','https://user:pass@example.com/job','javascript:alert(1)']:
            with self.assertRaises(ValueError):canonical_url(url)
    def test_html_escaping(self):
        j=job();j['company']='<script>alert(1)</script>';self.e.add_job(j);self.e.dashboard();text=(self.e.output/'dashboard.html').read_text();self.assertNotIn('<script>',text);self.assertIn('&lt;script&gt;',text)
    def test_fixture_cannot_verify_real_job(self):
        j=job();j['demo']=False;ident=self.e.add_job(j)['id']
        with self.assertRaises(ValueError):self.e.verify(ident,'VERIFIED_OPEN',j['official_url'],'fixture','test_fixture')
    def test_brief_excludes_demo(self):
        self.open_job();self.assertEqual(self.e.brief()['verified_open'],0)

    def test_tampered_packet_rejected(self):
        ident=self.packet();(self.e.output/'applications'/ident/'CV.txt').write_text('Invented Rust skill',encoding='utf-8')
        with self.assertRaises(ValueError):self.e.approve(ident,True,'review')

    def test_ranking_filters_uncertain(self):
        j=self.e.add_job(job());self.assertEqual(self.e.ranked(),[]);self.e.verify(j['id'],'VERIFIED_OPEN',j['official_url'],'fixture','test_fixture');self.e.classify(j['id']);self.assertEqual(len(self.e.ranked()),1)

if __name__=='__main__':unittest.main()
