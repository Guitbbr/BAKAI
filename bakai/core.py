import json, os, sqlite3, uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Protocol

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get('BAKAI_DATA', ROOT / 'data')).resolve()
WORKER_ID = 'BAKAI-WORKER-01'
def now(): return datetime.now(timezone.utc).isoformat()
def validate_config(config):
    if config.get('bind','127.0.0.1')!='127.0.0.1' or config.get('port',8765)!=8765:
        raise ValueError('Local prototype requires loopback port 8765')
    if config.get('test_data_only',True) is not True:raise ValueError('Only test data supported')
    return config
class ManagedConnection(sqlite3.Connection):
    def __exit__(self,*args):
        try:return super().__exit__(*args)
        finally:self.close()
def connect():
    DATA.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATA / 'bakai.sqlite', timeout=2,factory=ManagedConnection)
    try:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA journal_mode=WAL')
        db.executescript('''CREATE TABLE IF NOT EXISTS jobs (
      id TEXT PRIMARY KEY,type TEXT,created_at TEXT,status TEXT,input TEXT,output TEXT,
      started_at TEXT,finished_at TEXT,error TEXT,worker_id TEXT);
      CREATE TABLE IF NOT EXISTS health (name TEXT PRIMARY KEY,payload TEXT);
      CREATE TABLE IF NOT EXISTS metrics (job_id TEXT PRIMARY KEY,payload TEXT);
      CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status,created_at);''')
    except Exception:
        db.close();raise
    return db
class Queue(Protocol):
    def enqueue(self, payload: dict) -> str: ...
    def claim(self): ...
class FileStorage(Protocol):
    def put(self, data: bytes) -> str: ...
    def get(self, key: str) -> bytes: ...
class LocalStorage:
    def put(self, data):
        import shutil
        if len(data)>2_000_000:raise ValueError('Max file size 2 MB')
        DATA.mkdir(parents=True,exist_ok=True)
        if shutil.disk_usage(DATA).free<2_000_000_000:raise OSError('Insufficient disk space')
        key=uuid.uuid4().hex+'.csv'; folder=DATA/'inputs'; folder.mkdir(exist_ok=True)
        stored=sum(p.stat().st_size for p in folder.iterdir() if p.is_file())
        if stored+len(data)>200_000_000:raise OSError('Input storage budget exceeded; review files manually')
        (folder/key).write_bytes(data); return key
    def get(self,key):
        if Path(key).name != key or not key.endswith('.csv'): raise ValueError('Invalid storage key')
        return (DATA/'inputs'/key).read_bytes()
class SQLiteQueue:
    def enqueue(self,payload):
        if not isinstance(payload,dict) or not isinstance(payload.get('file'),str): raise ValueError('Missing file')
        LocalStorage().get(payload['file'])
        if payload.get('value_baseline') is not None:
            from .value import validate_baseline
            payload['value_baseline']=validate_baseline(payload['value_baseline'])
        ident=uuid.uuid4().hex
        with connect() as db:
            db.execute('INSERT INTO jobs(id,type,created_at,status,input) VALUES(?,?,?,?,?)',
                       (ident,'file.inspect',now(),'QUEUED',json.dumps(payload)))
        return ident
    def claim(self):
        with connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute("SELECT * FROM jobs WHERE status='QUEUED' ORDER BY created_at LIMIT 1").fetchone()
            if not row:return None
            db.execute("UPDATE jobs SET status='RUNNING',started_at=?,worker_id=? WHERE id=?",(now(),WORKER_ID,row['id']))
            return dict(db.execute('SELECT * FROM jobs WHERE id=?',(row['id'],)).fetchone())
    def finish(self,ident,output=None,error=None):
        with connect() as db:
            db.execute("UPDATE jobs SET status=?,output=?,error=?,finished_at=? WHERE id=? AND status='RUNNING'",
                       ('FAILED' if error else 'SUCCEEDED',json.dumps(output) if output else None,error,now(),ident))
    def recover(self):
        # Only deterministic read-only jobs; a crashed run is explicitly failed, never silently retried.
        with connect() as db:
            db.execute("UPDATE jobs SET status='FAILED',error='Worker interrupted; submit again',finished_at=? WHERE status='RUNNING'",(now(),))
def jobs():
    with connect() as db:return [dict(r) for r in db.execute('SELECT * FROM jobs ORDER BY created_at DESC LIMIT 100')]
def heartbeat(name,payload):
    payload={**payload,'timestamp':now()}
    with connect() as db:db.execute('INSERT OR REPLACE INTO health VALUES(?,?)',(name,json.dumps(payload)))
def health(name):
    with connect() as db:r=db.execute('SELECT payload FROM health WHERE name=?',(name,)).fetchone()
    return json.loads(r[0]) if r else None
class AIProvider(Protocol):
    def generate(self,text: str): ...
    def classify(self,text: str): ...
    def extract(self,text: str): ...
class MockProvider:
    def generate(self,text):return {'provider':'mock','model':'deterministic-test','result':text,'estimated_cost':0}
    def classify(self,text):return {'label':'test','provider':'mock','estimated_cost':0}
    def extract(self,text):return {'text':text,'provider':'mock','estimated_cost':0}
class Database(Protocol):
    def connect(self): ...
class SQLiteDatabase:
    def connect(self):return connect()
class Auth(Protocol):
    def allow(self,origin: str,host: str) -> bool: ...
class LoopbackAuth:
    def allow(self,origin,host):return host in ('127.0.0.1:8765','localhost:8765') and origin in ('http://127.0.0.1:8765','http://localhost:8765')
