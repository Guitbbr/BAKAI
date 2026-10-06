import json,tempfile,unittest
from pathlib import Path
from bakai.cloud_config import bridge_environment

class CloudConfigTests(unittest.TestCase):
    def test_missing_and_disabled_never_start_bridge(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'cloud.json';self.assertIsNone(bridge_environment(path))
            path.write_text('{"enabled":false}');self.assertIsNone(bridge_environment(path))
    def test_https_scoped_settings_and_reject_provider_secret_or_dev(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'cloud.json'
            settings={'enabled':True,'url':'https://worker.example.com','token':'a'*64,'worker_id':'w','poll_seconds':15}
            path.write_text(json.dumps(settings));env=bridge_environment(path)
            self.assertEqual(env['BAKAI_BRIDGE_DEV'],'0');self.assertEqual(env['BAKAI_POLL_SECONDS'],'15')
            for change in ({'url':'http://127.0.0.1:1'},{'SUPABASE_SERVICE_KEY':'secret'},{'token':'SET_TOKEN'},{'poll_seconds':0}):
                path.write_text(json.dumps({**settings,**change}))
                with self.assertRaises(ValueError):bridge_environment(path)
