"""Portable DEV control plane. No network exposure or arbitrary code execution."""
import hashlib,json,secrets,sqlite3,time,uuid
from pathlib import Path
TYPES={'DATA_CHECK','HEALTH_REPORT','BACKUP_VERIFY'}
ENTITIES={'User','Client','Project','Automation','Job','Run','Worker','Approval','Metric'}
def payload_hash(payload):return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def validate_job(job):
    if not isinstance(job,dict) or set(job)-{'type','payload','risk'}:raise ValueError('Invalid job envelope')
    if job.get('type') not in TYPES or job.get('risk','SAFE') not in ('SAFE','REVIEW','SENSITIVE'):raise ValueError('Job type/risk rejected')
    p=job.get('payload',{})
    if not isinstance(p,dict):raise ValueError('Invalid payload')
    allowed={'content','template','demo'} if job['type']=='DATA_CHECK' else set()
    if set(p)-allowed:raise ValueError('Unexpected payload field')
    if job['type']=='DATA_CHECK' and (not isinstance(p.get('content'),str) or len(p['content'])>2_700_000):raise ValueError('Bounded content required')
    if job['type']=='DATA_CHECK' and p.get('demo') is not True and job.get('risk','SAFE')=='SAFE':raise ValueError('Real data requires review')
    return {'type':job['type'],'payload':p,'risk':job.get('risk','SAFE')}
class DevAuthProvider:
    def __init__(self,token):self.token=token
    def verify(self,token):
        if not token or not secrets.compare_digest(token,self.token):raise PermissionError('Authentication required')
        return {'role':'DEV_ADMIN','production_ready':False}
class StateStore:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.db() as d:d.executescript('CREATE TABLE IF NOT EXISTS entities(kind TEXT,id TEXT,payload TEXT,PRIMARY KEY(kind,id)); CREATE TABLE IF NOT EXISTS cloud_jobs(id TEXT PRIMARY KEY,payload TEXT,status TEXT,worker TEXT,lease TEXT,expires REAL,result TEXT);')
    def db(self):
        from .core import ManagedConnection
        d=sqlite3.connect(self.path,timeout=2,factory=ManagedConnection);d.row_factory=sqlite3.Row;return d
    def put_entity(self,kind,ident,payload):
        if kind not in ENTITIES:raise ValueError('Unknown entity')
        with self.db() as d:d.execute('INSERT OR REPLACE INTO entities VALUES(?,?,?)',(kind,ident,json.dumps(payload)))
    def entities(self,kind):
        with self.db() as d:return [dict(id=r['id'],**json.loads(r['payload'])) for r in d.execute('SELECT * FROM entities WHERE kind=?',(kind,))]
    def enqueue(self,job):
        job=validate_job(job);ident=uuid.uuid4().hex;state='QUEUED' if job['risk']=='SAFE' else 'WAITING_APPROVAL'
        with self.db() as d:d.execute('INSERT INTO cloud_jobs(id,payload,status) VALUES(?,?,?)',(ident,json.dumps(job),state))
        if state=='WAITING_APPROVAL':self.put_entity('Approval',ident,{'job_id':ident,'payload_hash':payload_hash(job),'status':'PENDING','expires':time.time()+86400})
        return ident
    def approve(self,ident,digest):
        # DEV admin operation; approval is bound to immutable payload and expires.
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE');a=d.execute("SELECT payload FROM entities WHERE kind='Approval' AND id=?",(ident,)).fetchone();j=d.execute('SELECT * FROM cloud_jobs WHERE id=?',(ident,)).fetchone()
            if not a or not j:raise ValueError('Approval missing')
            a=json.loads(a[0])
            if a['status']!='PENDING' or a['expires']<time.time() or digest!=a['payload_hash'] or digest!=payload_hash(json.loads(j['payload'])):raise ValueError('Approval expired or mismatch')
            a['status']='APPROVED';d.execute("UPDATE entities SET payload=? WHERE kind='Approval' AND id=?",(json.dumps(a),ident));d.execute("UPDATE cloud_jobs SET status='QUEUED' WHERE id=? AND status='WAITING_APPROVAL'",(ident,))
    def claim(self,worker):
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            # Expired leases fail visibly; never blindly rerun potentially reviewed work.
            d.execute("UPDATE cloud_jobs SET status='FAILED',result=? WHERE status='RUNNING' AND expires<?",(json.dumps({'error':'Lease expired; review and resubmit'}),time.time()))
            r=d.execute("SELECT * FROM cloud_jobs WHERE status='QUEUED' ORDER BY rowid LIMIT 1").fetchone()
            if not r:return None
            lease=secrets.token_hex(24);d.execute("UPDATE cloud_jobs SET status='RUNNING',worker=?,lease=?,expires=? WHERE id=?",(worker,lease,time.time()+120,r['id']))
            return {'id':r['id'],'job':json.loads(r['payload']),'lease':lease}
    def finish(self,ident,worker,lease,result,error=False):
        if len(json.dumps(result))>300_000:raise ValueError('Result too large')
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE');r=d.execute('SELECT * FROM cloud_jobs WHERE id=?',(ident,)).fetchone()
            if not r or r['worker']!=worker or r['lease']!=lease:raise PermissionError('Wrong lease owner')
            if r['status'] in ('SUCCEEDED','FAILED'):return # acknowledgement retry is idempotent
            if r['status']!='RUNNING' or r['expires']<time.time():raise ValueError('Lease expired')
            d.execute('UPDATE cloud_jobs SET status=?,result=? WHERE id=?',('FAILED' if error else 'SUCCEEDED',json.dumps(result),ident))
            d.execute('INSERT OR REPLACE INTO entities VALUES(?,?,?)',('Run',ident,json.dumps({'job_id':ident,'worker_id':worker,'status':'FAILED' if error else 'SUCCEEDED','result':result})))
    def heartbeat(self,p):
        if p.get('status') not in ('ONLINE','BUSY','DEGRADED'):raise ValueError('Invalid worker state')
        self.put_entity('Worker',p['worker_id'],{**p,'last_seen':time.time()})
    def workers(self):return [{**w,'status':'OFFLINE' if time.time()-w['last_seen']>30 else w['status']} for w in self.entities('Worker')]
    def jobs(self):
        with self.db() as d:return [{'id':r['id'],'status':r['status'],'type':json.loads(r['payload'])['type'],'worker_id':r['worker']} for r in d.execute('SELECT * FROM cloud_jobs ORDER BY rowid DESC LIMIT 100')]
    def snapshot(self):return {'mode':'DEV','workers':self.workers(),'jobs':self.jobs(),'clients':self.entities('Client'),'automations':self.entities('Automation'),'runs':self.entities('Run')}
class StateRunRepository:
    def __init__(self,store):self.store=store
    def put(self,ident,payload):self.store.put_entity('Run',ident,payload)
    def get(self,ident):return next((x for x in self.store.entities('Run') if x['id']==ident),None)
class StateApprovalRepository:
    def __init__(self,store):self.store=store
    def request(self,job_id,payload):
        with self.store.db() as d:r=d.execute('SELECT payload FROM cloud_jobs WHERE id=?',(job_id,)).fetchone()
        if not r or payload_hash(json.loads(r[0]))!=payload_hash(payload):raise ValueError('Approval payload mismatch')
        self.store.put_entity('Approval',job_id,{'job_id':job_id,'payload_hash':payload_hash(payload),'status':'PENDING','expires':time.time()+86400})
    def approve(self,ident,payload_hash):self.store.approve(ident,payload_hash)
