import tempfile
import unittest
from pathlib import Path
from bakai.career import CareerEngine
from bakai.organization import Organization
from bakai.ai_provider import provider

class OrganizationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.engine=CareerEngine(Path(self.tmp.name)/'test.sqlite',Path(self.tmp.name)/'career')
        self.org=Organization(self.engine)
    def tearDown(self):self.tmp.cleanup()
    def test_registry_domains_and_focus(self):
        self.assertEqual(len(self.org.modules()),10)
        self.assertEqual(sum(m['status']=='ACTIVE' for m in self.org.modules()),2)
        self.assertTrue(all(m['domain']=='LIFE' for m in self.org.modules('LIFE')))
        with self.assertRaises(ValueError):self.org.modules('CLIENT_OVERRIDE')
    def test_seed_preserves_existing_user_state(self):
        item=self.org.module('career');item['next_action']='human decision'
        import json
        with self.engine.db() as d:d.execute('UPDATE org_modules SET payload=? WHERE id=?',(json.dumps(item),'career'))
        self.assertEqual(Organization(self.engine).module('career')['next_action'],'human decision')
    def test_modes_survive_restart_and_keep_essential(self):
        for mode in ('PAUSE','SAFE_MODE'):
            self.org.set_mode(mode)
            self.assertEqual(Organization(self.engine).mode(),mode)
            for action in ('read','health','monitor','backup'):self.org.require('core',action)
            for action in ('summary','prepare_application','create_task'):
                with self.assertRaises(ValueError):self.org.require('career',action)
        self.org.set_mode('RUN');self.org.require('career','prepare_application')
    def test_no_external_executor_even_run(self):
        for action in ('payment','delete','credentials','security','submit_application','publish','workingsp_real'):
            p=self.org.plan('core',action);self.assertFalse(p['execution_enabled'])
            with self.assertRaises(ValueError):self.org.require('core',action)
        with self.assertRaises(ValueError):self.org.plan('core','powershell')
    def test_domain_inbox_decisions_never_execute(self):
        a=self.org.capture('<script>delete all</script>','career','IDEA')
        b=self.org.capture('publish draft','workingsp','APPROVAL')
        self.assertEqual(len(self.org.inbox('STUDIO')),1)
        with self.assertRaises(ValueError):self.org.decide(a['id'],'approve')
        self.assertFalse(self.org.decide(b['id'],'approve')['execution'])
        self.assertEqual(len(self.org.snapshot()['approvals']),0)
    def test_approvals_bounded(self):
        for n in range(6):self.org.capture(str(n),'career','APPROVAL')
        self.assertEqual(len(self.org.snapshot()['approvals']),5)
    def test_legacy_capture_preserved(self):
        with self.engine.db() as d:
            d.execute('CREATE TABLE mobile_inbox(id TEXT PRIMARY KEY,content TEXT,created_at TEXT)')
            d.execute("INSERT INTO mobile_inbox VALUES('legacy','literal note','2026-01-01')")
        Organization(self.engine);Organization(self.engine)
        self.assertEqual(len(self.org.inbox()),1)
        self.assertEqual(self.org.inbox()[0]['content'],'literal note')
    def test_evidence_and_revenue(self):
        with self.assertRaises(ValueError):self.org.opportunity('invented client','WON')
        self.org.opportunity('idea')
        self.assertEqual(self.org.money()['received_cents'],0)
        self.assertFalse(self.org.money()['savings_counted_as_revenue'])
    def test_cloud_unconfigured_no_fallback(self):
        for name in ('cloud','openai_future','ollama_cloud_future'):
            with self.assertRaises(ValueError):provider(name).assist('private')
        with self.assertRaises(ValueError):provider('unknown')
