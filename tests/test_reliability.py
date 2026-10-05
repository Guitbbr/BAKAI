import json, sqlite3, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from bakai import core
from bakai.datacheck import DataCheck
from bakai.value import calculate,validate_baseline,SQLiteMetricsRepository
from bakai.worker import execute
from bakai.backup import create_backup,verify_restore
from bakai.pilot import run
BASE={'estimated_manual_minutes':20,'human_review_minutes':3,'automation_supervision_minutes':1,'estimated_hourly_cost':50,'execution_cost':0.1,'AI_cost':0,'evidence':'ESTIMATED','demo':True}
class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.old=core.DATA;core.DATA=Path(self.temp.name)
        import bakai.worker,bakai.backup
        bakai.worker.DATA=core.DATA;bakai.backup.DATA=core.DATA
    def tearDown(self):
        import logging,bakai.worker,bakai.backup
        log=logging.getLogger('worker')
        for h in log.handlers[:]:h.close();log.removeHandler(h)
        core.DATA=self.old;bakai.worker.DATA=self.old;bakai.backup.DATA=self.old;self.temp.cleanup()
    def test_value_formula_and_negative_gain(self):
        v=calculate(BASE,0.25);self.assertEqual(v['time_saved_minutes'],16);self.assertAlmostEqual(v['net_value'],13.2333,4)
        loss=calculate({**BASE,'estimated_manual_minutes':1},0.3);self.assertLess(loss['net_value'],0)
    def test_invalid_value_is_rejected(self):
        for change in ({'AI_cost':-1},{'estimated_hourly_cost':float('nan')},{'evidence':'GUARANTEED'},{'execution_cost':True}):
            with self.assertRaises(ValueError):validate_baseline({**BASE,**change})
    def test_demo_metrics_not_real_revenue(self):
        q=core.SQLiteQueue();ident=q.enqueue({'file':core.LocalStorage().put(b'id;value\n1;2\n'),'value_baseline':BASE})
        execute(q.claim(),q);r=SQLiteMetricsRepository().summary()
        self.assertEqual(r['demo']['runs'],1);self.assertEqual(r['real']['runs'],0);self.assertEqual(r['business']['revenue_brl'],0)
    def test_huge_file_rejected_before_storage(self):
        data=b'x'*2_000_001
        with self.assertRaises(ValueError):DataCheck().inspect(data)
        with self.assertRaises(ValueError):core.LocalStorage().put(data)
        self.assertFalse((core.DATA/'inputs').exists())
    def test_low_disk_is_mocked_and_rejected(self):
        from collections import namedtuple
        Usage=namedtuple('Usage','total used free')
        with patch('shutil.disk_usage',return_value=Usage(10,9,1)):
            with self.assertRaises(OSError):core.LocalStorage().put(b'id\n1')
    def test_sqlite_lock_bounded_and_recovers(self):
        with core.connect() as db:db.execute('SELECT 1')
        blocker=sqlite3.connect(core.DATA/'bakai.sqlite');blocker.execute('BEGIN IMMEDIATE')
        try:
            with self.assertRaises(sqlite3.OperationalError):core.heartbeat('worker',{'status':'ONLINE'})
        finally:blocker.rollback();blocker.close()
        core.heartbeat('worker',{'status':'ONLINE'});self.assertEqual(core.health('worker')['status'],'ONLINE')
    def test_invalid_job_type_fails_safely(self):
        q=core.SQLiteQueue();q.enqueue({'file':core.LocalStorage().put(b'id\n1')})
        with core.connect() as db:db.execute("UPDATE jobs SET type='shell.execute'")
        execute(q.claim(),q);self.assertEqual(core.jobs()[0]['status'],'FAILED')
    def test_backup_failure_does_not_destroy_existing_versions(self):
        dest=core.DATA/'backup';dest.mkdir();previous=dest/'existing.zip';previous.write_bytes(b'previous')
        with patch('bakai.backup.shutil.copy2',side_effect=PermissionError('simulated')):
            with self.assertRaises(PermissionError):create_backup(dest)
        self.assertEqual(previous.read_bytes(),b'previous');self.assertIsNone(core.health('backup'))
    def test_strict_dates_and_finding_count(self):
        report=DataCheck().inspect(b'id;date\n1;2026-1-1\n1;2026-1-1\n',schema={'date':'date'},id_column='id')
        self.assertEqual(report['finding_counts']['invalid_date'],2);self.assertEqual(report['findings_total'],4)
    def test_unsupported_xlsx_extension(self):
        with self.assertRaises(ValueError):DataCheck().inspect(b'fake',suffix='.xlsx')
    def test_pilot_needs_authorization_and_keeps_demo_label(self):
        sample=core.DATA/'demo.csv';sample.write_bytes(b'id;value\n1;2\n')
        config={'types':{'value':'integer'}};compare={'manually_found':0,'false_positives':0,'confirmed_problems':0}
        with self.assertRaises(ValueError):run(sample,'test',BASE,config,compare,core.DATA/'PILOT_RESULT.md')
        run(sample,'test',BASE,config,compare,core.DATA/'PILOT_RESULT.md',True)
        self.assertIn('NÃO É CASE REAL',(core.DATA/'PILOT_RESULT.md').read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()
