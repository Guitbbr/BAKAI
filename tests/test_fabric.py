import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bakai.career import CareerEngine
from bakai.fabric import Fabric,route_capability

class FabricTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();root=Path(self.tmp.name)
        self.engine=CareerEngine(root/'fixture.sqlite',root/'career');self.f=Fabric(self.engine,demo=True)
    def tearDown(self):self.tmp.cleanup()
    def test_note_to_verified_job_and_readback(self):
        r=self.f.ask('BAKAI, crie nota: <script>never execute</script>','career')
        self.assertEqual(r['status'],'QUEUED');r=self.f.execute(self.f.claim())
        self.assertEqual(r['status'],'DONE');self.assertTrue(r['verification']['passed'])
        self.assertEqual(r['domain'],'LIFE');self.assertTrue(r['evidence']['demo'])
        self.assertTrue(r['started_at']);self.assertTrue(r['finished_at']);self.assertFalse(r['client_id'])
        self.assertEqual(self.f.org.inbox()[0]['content'],'<script>never execute</script>')
    def test_restart_proof_preserved(self):
        self.f.ask('teste dados demo');r=self.f.execute(self.f.claim())
        self.assertEqual(Fabric(self.engine).get(r['id'])['evidence']['result_hash'],r['evidence']['result_hash'])
    def test_unknown_text_never_shell(self):
        for text in ('powershell remove-item C:/','BAKAI, pague R$100','envie candidatura','publique agora'):
            with self.assertRaises(ValueError):self.f.ask(text)
    def test_payload_and_boundary(self):
        for p in ({'path':'C:/'},{'code':'print(1)'},{'url':'http://127.0.0.1'},{'content':'note','owner_id':'client'}):
            with self.assertRaises(ValueError):self.f.enqueue('CREATE_NOTE','career',p)
        with self.assertRaises(ValueError):self.f.enqueue('SHELL','core',{})
    def test_safe_mode_blocks_queued_mutation_but_health_claimed(self):
        a=self.f.ask('crie tarefa: later');self.f.org.set_mode('SAFE_MODE')
        h=self.f.ask('status');job=self.f.claim();self.assertEqual(job['id'],h['id'])
        self.assertEqual(self.f.get(a['id'])['status'],'WAITING_FOR_POLICY')
        self.f.org.set_mode('RUN');self.assertEqual(self.f.claim()['id'],a['id'])
    def test_policy_rechecked_before_execution(self):
        self.f.ask('crie nota: later');job=self.f.claim();self.f.org.set_mode('PAUSE')
        r=self.f.execute(job);self.assertEqual(r['status'],'FAILED');self.assertEqual(self.f.org.inbox(),[])
    def test_done_requires_verification(self):
        self.f.ask('status');job=self.f.claim()
        with patch.object(self.f,'run',return_value=({'fake':True},{'passed':False})):r=self.f.execute(job)
        self.assertEqual(r['status'],'FAILED');self.assertIsNone(r['evidence'])
    def test_interrupted_job_not_auto_retried(self):
        r=self.f.ask('crie tarefa: one');self.f.claim();self.f.recover()
        self.assertEqual(self.f.get(r['id'])['status'],'FAILED');self.assertIsNone(self.f.claim())
    def test_research_is_honest_waiting_not_fake_done(self):
        r=self.f.ask('Encontre três vagas boas para mim.')
        self.assertEqual(r['intent'],'CAREER_RESEARCH');self.assertEqual(r['module'],'career')
        self.assertEqual(r['status'],'WAITING_FOR_CAPABILITY');self.assertIsNone(self.f.claim())
    def test_project_update_audited_rollback(self):
        before=self.f.org.module('career')['next_action']
        self.f.enqueue('UPDATE_PROJECT','career',{'next_action':'Review one source'})
        r=self.f.execute(self.f.claim());self.assertEqual(r['status'],'DONE')
        self.assertEqual(r['result']['rollback']['previous'],before)
    def test_client_impersonation_cannot_claim(self):
        r=self.f.ask('crie nota: own')
        with self.engine.db() as d:d.execute("UPDATE fabric_jobs SET client_id='another' WHERE id=?",(r['id'],))
        self.assertIsNone(self.f.claim())
    def test_heavy_unenrolled_no_shared_secret(self):
        workers=self.f.workers();self.assertEqual(workers[2]['status'],'NOT ENROLLED')
        self.assertEqual(workers[0]['status'],'OFFLINE')
    def test_heavy_waiting_and_cloud_fallback_not_automatic(self):
        p=route_capability('coding',self.f.workers())
        self.assertEqual(p['status'],'WAITING_FOR_HEAVY_WORKER')
        p=route_capability('coding',self.f.workers(),True)
        self.assertEqual(p['status'],'CLOUD_FALLBACK_AVAILABLE');self.assertFalse(p['automatic_fallback'])
    def test_worker_offline_queue_is_visible(self):
        self.f.ask('crie nota: wait')
        self.assertEqual(self.f.jobs()[0]['scheduling_state'],'WAITING_FOR_WORKER')
        self.f.publish_home();self.assertEqual(self.f.jobs()[0]['scheduling_state'],'QUEUED')
    def test_project_intent_uses_selected_module(self):
        r=self.f.ask('BAKAI, atualize projeto: testar build','career')
        self.assertEqual(r['intent'],'UPDATE_PROJECT');self.assertEqual(r['payload'],{'next_action':'testar build'})
