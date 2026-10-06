from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from bakai.cloud_backup import (TABLES, backup_due, public_status, validate_snapshot,
                                restore_sql, prepare_recovery_sql, read_archive, selected_offsite, sha256)
from bakai.bridge import Bridge


def fixture():
    return {'tables': {table: {'rows': [], 'count': 0,
            'content_md5': hashlib.md5(b'[]').hexdigest(), 'columns': []} for table in TABLES}}


class CloudBackupTests(unittest.TestCase):
    def test_stale_clock_and_failed_attempt_keep_previous_success(self):
        now = datetime(2026, 10, 6, tzinfo=timezone.utc)
        recent = {'last_success_at': (now-timedelta(hours=2)).isoformat(), 'last_attempt_status': 'PASS'}
        self.assertFalse(backup_due(recent, now))
        self.assertEqual(public_status(recent, now)['status'], 'OK')
        stale = {**recent, 'last_success_at': (now-timedelta(hours=36)).isoformat()}
        self.assertTrue(backup_due(stale, now))
        self.assertEqual(public_status(stale, now)['status'], 'STALE')
        failed = public_status({**recent, 'last_attempt_status': 'FAILED'}, now)
        self.assertEqual(failed['status'], 'FAILED')
        self.assertEqual(failed['last_success_at'], recent['last_success_at'])

    def test_partial_counts_worker_leases_and_secret_fields_rejected(self):
        for mutation in ('missing', 'count', 'lease', 'secret'):
            snapshot = fixture()
            if mutation == 'missing':
                del snapshot['tables']['bakai_runs']
            else:
                jobs = snapshot['tables']['bakai_jobs']
                jobs['rows'] = [{'id': 'demo'}]
                jobs['count'] = 1
                if mutation == 'count': jobs['count'] = 2
                if mutation == 'lease': jobs['rows'][0]['lease'] = 'private'
                if mutation == 'secret': jobs['rows'][0]['payload'] = {'access_token': 'private'}
            with self.assertRaises(ValueError): validate_snapshot(snapshot)

    def test_restore_redirects_schema_preserves_public_role_and_rolls_back(self):
        migrations = [(Path(__file__).resolve().parents[1]/'cloud/migrations'/name).read_text(encoding='utf-8-sig')
                      for name in ('001_control_plane.sql', '002_pilots.sql', '003_run_lifecycle.sql')]
        sql = restore_sql(fixture(), migrations, 'bakai_restore_'+'a'*24)
        self.assertTrue(sql.startswith('BEGIN;'))
        self.assertTrue(sql.endswith('ROLLBACK;'))
        self.assertNotIn('public.bakai_', sql)
        self.assertIn('from public,anon,authenticated', sql)
        self.assertIn('Restore verification failed: bakai_pilots', sql)
        with self.assertRaises(ValueError): restore_sql(fixture(), migrations, 'public')

    def test_checksum_corruption_is_rejected_before_restore_queries(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'backup.zip'
            payload = json.dumps(fixture()).encode()
            metadata = json.dumps({'project_ref': 'a'*20}).encode()
            content = {'application.json': payload, 'metadata.json': metadata,
                       'migrations/001_a.sql': b'', 'migrations/002_b.sql': b'', 'migrations/003_c.sql': b''}
            with zipfile.ZipFile(path, 'w') as archive:
                for name, raw in content.items(): archive.writestr(name, raw)
                archive.writestr('manifest.json', json.dumps({n:sha256(raw) for n,raw in content.items()}))
            path.with_suffix('.sha256').write_text(sha256(path.read_bytes())+'  backup.zip', encoding='utf-8')
            self.assertEqual(len(read_archive(path)[1]), 3)
            with path.open('ab') as output: output.write(b'corruption')
            with self.assertRaises(ValueError): read_archive(path)

    def test_recovery_requires_fresh_schema_and_remaps_only_admin(self):
        snapshot=fixture()
        snapshot['tables']['bakai_users'].update(rows=[{'id':'old','role':'ADMIN'}],count=1)
        sql=prepare_recovery_sql(snapshot, [], '00000000-0000-4000-8000-000000000001')
        self.assertIn('NEW EMPTY application schema',sql)
        self.assertIn('Create recovered ADMIN first',sql)
        self.assertNotIn('"id":"old"',sql)
        self.assertIn('worker lost during recovery; operator review required',sql)
        self.assertTrue(sql.endswith('COMMIT;'))
        snapshot['tables']['bakai_users'].update(rows=[],count=0)
        with self.assertRaises(ValueError): prepare_recovery_sql(snapshot,[], '00000000-0000-4000-8000-000000000001')

    def test_replacement_worker_reports_its_cloud_identity(self):
        with tempfile.TemporaryDirectory() as directory, patch('bakai.host.metrics', return_value={'worker_id':'BAKAI-WORKER-01'}):
            result = Bridge(None, directory, 'BAKAI-WORKER-02').execute({'type':'HEALTH_REPORT'})
            self.assertEqual(result['worker_id'], 'BAKAI-WORKER-02')

    def test_real_application_rows_never_enter_selected_offsite_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'config').mkdir()
            (root/'config/local.json').write_text(json.dumps({'onedrive_backup':str(root/'offsite')}),encoding='utf-8')
            archive=root/'primary.zip'
            with zipfile.ZipFile(archive,'w') as output:
                output.writestr('application.json','private application row')
                output.writestr('migrations/001_a.sql','safe schema')
                output.writestr('safe-config.json','{}')
            snapshot=fixture();snapshot['storage_object_count']=0
            snapshot['tables']['bakai_clients'].update(rows=[{'id':'private'}],count=1)
            with patch('bakai.cloud_backup.ROOT',root):copied=selected_offsite(snapshot,archive)
            self.assertFalse(copied['application_data_included'])
            self.assertFalse(copied['cloud_upload_verified'])
            with zipfile.ZipFile(copied['path']) as check:
                self.assertNotIn('application.json',check.namelist())
                self.assertIn('migrations/001_a.sql',check.namelist())
