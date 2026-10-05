import concurrent.futures, json, os, sqlite3, tempfile, unittest, zipfile
from pathlib import Path
from bakai import core
from bakai.inspector import FileInspector
from bakai.worker import execute
from bakai.backup import create_backup, verify_restore, offsite_source_copy
class SystemTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.old=core.DATA;core.DATA=Path(self.temp.name)
        import bakai.worker,bakai.backup
        bakai.worker.DATA=core.DATA;bakai.backup.DATA=core.DATA
    def tearDown(self):
        import logging
        for name in ('worker','watchdog'):
            log=logging.getLogger(name)
            for h in log.handlers[:]:h.close();log.removeHandler(h)
        core.DATA=self.old;self.temp.cleanup()
    def enqueue(self,data=b'id;value\n1;5\n'):
        return core.SQLiteQueue().enqueue({'file':core.LocalStorage().put(data),'schema':{'value':'integer'}})
    def test_atomic_claim(self):
        self.enqueue()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:claims=list(pool.map(lambda _:core.SQLiteQueue().claim(),range(4)))
        self.assertEqual(sum(c is not None for c in claims),1)
    def test_success_and_persistence(self):
        ident=self.enqueue();q=core.SQLiteQueue();execute(q.claim(),q)
        self.assertEqual(core.jobs()[0]['status'],'SUCCEEDED');self.assertEqual(core.jobs()[0]['id'],ident)
    def test_failure_and_crash_recovery(self):
        self.enqueue(b'\x00');q=core.SQLiteQueue();execute(q.claim(),q)
        self.assertEqual(core.jobs()[0]['status'],'FAILED')
        self.enqueue();q.claim();q.recover();self.assertFalse(any(j['status']=='RUNNING' for j in core.jobs()))
    def test_invalid_job_config(self):
        with self.assertRaises(ValueError):core.SQLiteQueue().enqueue({})
        with self.assertRaises(ValueError):core.LocalStorage().get('../private.csv')
    def test_csv_anomalies(self):
        data=b'id;value;date\n1;2,5;2026-10-05\n1;2,5;2026-10-05\n2;;2026-02-30\n;;;\n'
        r=FileInspector().inspect(data,schema={'id':'integer','value':'number','date':'date'},id_column='id')
        kinds={a['kind'] for a in r['anomalies']}
        self.assertTrue({'duplicate_row','duplicate_id','missing_value','invalid_date','empty_row'}<=kinds)
        self.assertEqual(r['statistics']['value']['mean'],2.5)
    def test_csv_encoding_and_errors(self):
        r=FileInspector().inspect('id;nome\n1;João\n'.encode('cp1252'));self.assertEqual(r['encoding'],'cp1252')
        for data in (b'',b'a;a\n1;2',b'\x00'):
            with self.assertRaises(ValueError):FileInspector().inspect(data)
        with self.assertRaises(ValueError):FileInspector().inspect(b'id\n1',schema={'id':'magic'})
    def test_backup_restore_and_offsite_exclusions(self):
        self.enqueue();backup=create_backup(core.DATA/'backups');result=verify_restore(backup['path'])
        self.assertEqual(result['jobs_restored'],1)
        off=offsite_source_copy(backup['path'],core.DATA/'offsite')
        with zipfile.ZipFile(off['path']) as z:self.assertNotIn('bakai.sqlite',z.namelist())
        with zipfile.ZipFile(backup['path']) as z:self.assertFalse(any('inputs/' in n or ('.env' in n and Path(n).name!='.env.example') or '.secrets' in n for n in z.namelist()))
    def test_malicious_restore_path(self):
        p=core.DATA/'evil.zip'
        with zipfile.ZipFile(p,'w') as z:z.writestr('../escape','bad')
        with self.assertRaises(ValueError):verify_restore(p)
    def test_loopback_auth(self):
        auth=core.LoopbackAuth();self.assertTrue(auth.allow('http://127.0.0.1:8765','127.0.0.1:8765'))
        self.assertFalse(auth.allow('https://evil.example','127.0.0.1:8765'))
    def test_mock_provider(self):self.assertEqual(core.MockProvider().generate('test')['estimated_cost'],0)
    def test_config_rejects_remote_exposure(self):
        self.assertEqual(core.validate_config({'bind':'127.0.0.1','port':8765})['port'],8765)
        for config in ({'bind':'0.0.0.0'},{'test_data_only':False},{'port':80}):
            with self.assertRaises(ValueError):core.validate_config(config)
if __name__=='__main__':unittest.main()
