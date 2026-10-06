import base64,json,tempfile,threading,time,unittest
from pathlib import Path
from unittest.mock import patch
from bakai import core
from bakai.control import StateStore,payload_hash,validate_job,DevAuthProvider
from bakai.control_server import make_server
from bakai.bridge import Bridge,HTTPTransport
from bakai.templates import inspect_template
from bakai.pilot_engine import PilotEngine,pricing
BASE={'estimated_manual_minutes':20,'human_review_minutes':3,'automation_supervision_minutes':1,'estimated_hourly_cost':50,'execution_cost':.1,'AI_cost':0,'evidence':'ESTIMATED','demo':True}
def job():return {'type':'DATA_CHECK','payload':{'content':base64.b64encode(b'id;value\n1;2\n1;3\n').decode(),'demo':True,'template':{'unique_columns':['id']}}}
class Work3Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=core.DATA;core.DATA=Path(self.tmp.name)/'worker';self.store=StateStore(Path(self.tmp.name)/'controller/state.sqlite')
 def tearDown(self):core.DATA=self.old;self.tmp.cleanup()
 def test_entities_portable(self):
  for kind in ('User','Client','Project','Automation','Run','Metric'):self.store.put_entity(kind,'demo',{'demo':True});self.assertEqual(self.store.entities(kind)[0]['id'],'demo')
 def test_allowlist(self):
  for bad in ({'type':'SHELL','payload':{}},{'type':'HEALTH_REPORT','payload':{'path':'C:/'}},{**job(),'command':'whoami'},{'type':'DATA_CHECK','payload':{'content':'AA==','demo':False}}):
   with self.assertRaises(ValueError):validate_job(bad)
 def test_lease_and_idempotent_finish(self):
  ident=self.store.enqueue(job());claim=self.store.claim('w');self.assertIsNone(self.store.claim('w2'))
  with self.assertRaises(PermissionError):self.store.finish(ident,'w2',claim['lease'],{})
  self.store.finish(ident,'w',claim['lease'],{'ok':True});self.store.finish(ident,'w',claim['lease'],{'ok':True});self.assertEqual(self.store.jobs()[0]['status'],'SUCCEEDED')
 def test_lease_expiry(self):
  self.store.enqueue(job());self.store.claim('w')
  with self.store.db() as d:d.execute('UPDATE cloud_jobs SET expires=0')
  self.assertIsNone(self.store.claim('other'));self.assertEqual(self.store.jobs()[0]['status'],'FAILED')
 def test_approval_bound_and_sensitive_never_automatic(self):
  j={**job(),'risk':'SENSITIVE'};ident=self.store.enqueue(j);self.assertIsNone(self.store.claim('w'))
  with self.assertRaises(ValueError):self.store.approve(ident,'bad')
  self.store.approve(ident,payload_hash(validate_job(j)));self.assertEqual(self.store.claim('w')['id'],ident)
 def test_heartbeat_expiry(self):
  self.store.heartbeat({'worker_id':'w','status':'BUSY','current_job':'j'});self.assertEqual(self.store.workers()[0]['status'],'BUSY')
  with patch('bakai.control.time.time',return_value=time.time()+31):self.assertEqual(self.store.workers()[0]['status'],'OFFLINE')
 def test_auth_and_https(self):
  with self.assertRaises(PermissionError):DevAuthProvider('good').verify('bad')
  with self.assertRaises(ValueError):HTTPTransport('http://example.com','x')
  with self.assertRaises(ValueError):HTTPTransport('https://u:p@example.com','x')
 def test_outbound_http_roundtrip(self):
  server=make_server(self.store,'dev-token',0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   ident=self.store.enqueue(job());transport=HTTPTransport(f'http://127.0.0.1:{server.server_port}','dev-token',True)
   b=Bridge(transport,Path(self.tmp.name)/'outbox','w');self.assertEqual(b.step(),5);self.assertEqual(self.store.jobs()[0]['status'],'SUCCEEDED');report=self.store.entities('Run')[0]['result'];self.assertEqual(report['finding_counts']['duplicate_unique'],1)
   self.assertGreaterEqual(report['_execution']['duration_ms'],0);self.assertIn('T',report['_execution']['started_at'])
  finally:server.shutdown();server.server_close();thread.join()
 def test_offline_reconnect_and_outbox(self):
  class Transport:
   calls=[];fail=True
   def call(self,path,p):
    if self.fail:raise OSError('offline')
    self.calls.append(path);return None
  t=Transport();b=Bridge(t,Path(self.tmp.name)/'outbox','w');self.assertEqual(b.step(),10);self.assertEqual(b.state,'DEGRADED')
  (b.outbox/'demo.json').write_text(json.dumps({'ident':'x','worker':'w','lease':'x','result':{}}));t.fail=False;self.assertEqual(b.step(),5);self.assertIn('/finish',t.calls);self.assertTrue((b.outbox/'demo.sent').exists())
 def test_template(self):
  r=inspect_template(b'id;status\n1;ok\n1;bad\n',{'required_columns':['id'],'unique_columns':['id'],'allowed_values':{'status':['ok']}})
  self.assertEqual(r['finding_counts']['duplicate_unique'],1);self.assertEqual(r['finding_counts']['disallowed_value'],1)
  with self.assertRaises(ValueError):inspect_template(b'id\n1\n',{'rules':['exec']})
 def discovery(self,demo=True):return PilotEngine().discover({'client':'DEMO','process_name':'csv test','answers':['synthetic']*10,'demo':demo})
 def test_discovery_not_validated(self):
  p=self.discovery();self.assertEqual(p['status'],'DISCOVERY')
  with self.assertRaises(ValueError):PilotEngine().case(p['id'])
 def test_pilot_calculation_review_case_guard(self):
  e=PilotEngine();p=self.discovery();data={'authorized_anonymized':True,'filename':'demo.csv','content':job()['payload']['content'],'template':{'unique_columns':['id']},'baseline':BASE}
  p=e.analyze(p['id'],data);self.assertEqual(p['status'],'REVIEW');self.assertEqual(p['value']['time_saved_minutes'],16)
  p=e.review(p['id'],{'false_positives':0,'confirmed_findings':p['problems_found'],'human_confirmed':True,'accepted':True,'notes':'synthetic human reference'})
  with self.assertRaises(ValueError):e.case(p['id'])
 def test_real_case_only_after_review(self):
  e=PilotEngine();p=self.discovery(False)
  with self.assertRaises(ValueError):e.analyze(p['id'],{'authorized_anonymized':False})
  p=e.analyze(p['id'],{'authorized_anonymized':True,'filename':'synthetic.csv','content':job()['payload']['content'],'baseline':BASE})
  e.review(p['id'],{'false_positives':0,'confirmed_findings':p['problems_found'],'human_confirmed':True,'accepted':True,'notes':'unit test only, temporary DB'})
  self.assertIn('rascunho privado',e.case(p['id']))
 def test_pricing_floor_not_sale(self):
  p=pricing(dict(implementation_hours=4,hourly_delivery_cost=50,risk_reserve=50,recurring_cost=10,support_hours=1,client_monthly_value=300));self.assertEqual(p['implementation_cost_floor'],250);self.assertTrue(p['internal_only'])
  with self.assertRaises(ValueError):pricing({})
if __name__=='__main__':unittest.main()
