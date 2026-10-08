"""Local execution fabric: bounded intents, durable jobs, verified proofs. No shell."""
import json
import re
import unicodedata
import uuid
from .career import packed, stamp, checksum
from .organization import Organization

INTENTS={'STATUS':('read','health'),'HEALTH_CHECK':('health','health'),
 'CREATE_NOTE':('create_task','personal_automation'),'CREATE_TASK':('create_task','personal_automation'),
 'UPDATE_PROJECT':('organize_files','projects'),'SUMMARIZE':('summary','small_ai'),
 'CLASSIFY':('read','classify'),'RESEARCH':('research','research'),
 'CAREER_RESEARCH':('research','career_research'),'DATA_CHECK_DEMO':('read','data_check')}
HOME_CAPS=['health','backup','files','data_check','small_ai','career','personal_automation','projects','classify']
OWNER='BAKAI_OWNER'

def route_capability(capability,workers,cloud_provider_authorized=False):
    """Architecture routing only; no enrollment, credentials or cloud execution."""
    for w in workers:
        if w.get('status') in ('ONLINE','BUSY') and capability in w.get('capabilities',[]):
            return {'worker':w['worker_id'],'status':'QUEUED','capability':capability}
    heavy={'coding','large_ai','gpu','large_analysis','build','media'}
    state='CLOUD_FALLBACK_AVAILABLE' if capability in heavy and cloud_provider_authorized else 'WAITING_FOR_HEAVY_WORKER' if capability in heavy else 'WAITING_FOR_WORKER'
    return {'worker':None,'status':state,'capability':capability,'automatic_fallback':False}

def normalized(value):
    return ''.join(c for c in unicodedata.normalize('NFD',value.lower()) if unicodedata.category(c)!='Mn').strip()

def parse(text,module='gui-os'):
    if not isinstance(text,str) or not text.strip() or len(text)>4000:raise ValueError('Bounded request required')
    n=normalized(text);n=re.sub(r'^bakai\s*[,,:]?\s*','',n)
    mapping={'status':'STATUS','/status':'STATUS','saude':'HEALTH_CHECK','health_check':'HEALTH_CHECK',
             'verifique a saude':'HEALTH_CHECK','verificar saude':'HEALTH_CHECK','data_check_demo':'DATA_CHECK_DEMO',
             'teste dados demo':'DATA_CHECK_DEMO'}
    if n in mapping:return {'intent':mapping[n],'module':'core','payload':{},'request':text}
    for prefixes,intent,key in [(['crie nota:','criar nota:','nota:'],'CREATE_NOTE','content'),
                               (['crie tarefa:','criar tarefa:','tarefa:'],'CREATE_TASK','content'),
                               (['resuma:','resumir:'],'SUMMARIZE','content'),
                               (['atualize projeto:','atualizar projeto:'],'UPDATE_PROJECT','next_action'),
                               (['classifique:','classificar:'],'CLASSIFY','content')]:
        for prefix in prefixes:
            if n.startswith(prefix):
                content=text.split(':',1)[1].strip()
                if not content:raise ValueError('Content required')
                return {'intent':intent,'module':module,'payload':{key:content},'request':text}
    if n.startswith(('encontre','pesquise vagas','buscar vagas')) and 'vaga' in n:
        return {'intent':'CAREER_RESEARCH','module':'career','payload':{'query':text},'request':text}
    if n.startswith(('pesquise:','pesquisar:')):
        return {'intent':'RESEARCH','module':module,'payload':{'query':text.split(':',1)[1].strip()},'request':text}
    raise ValueError('Intent unclear: choose a supported action; free text is never shell')

class Fabric:
    def __init__(self,engine,demo=False):
        self.engine=engine;self.org=Organization(engine);self.demo=demo
        with engine.db() as d:
            d.executescript('''CREATE TABLE IF NOT EXISTS fabric_jobs(
              id TEXT PRIMARY KEY,request TEXT NOT NULL,intent TEXT NOT NULL,module TEXT NOT NULL,
              domain TEXT NOT NULL,owner_id TEXT NOT NULL,client_id TEXT,permissions TEXT NOT NULL,
              data_location TEXT NOT NULL,retention TEXT NOT NULL,risk TEXT NOT NULL,capability TEXT NOT NULL,
              payload TEXT NOT NULL,status TEXT NOT NULL,worker_id TEXT,created_at TEXT NOT NULL,
              started_at TEXT,finished_at TEXT,result TEXT,verification TEXT,evidence TEXT,error TEXT);
              CREATE INDEX IF NOT EXISTS fabric_queue ON fabric_jobs(status,created_at);
              CREATE TABLE IF NOT EXISTS fabric_workers(id TEXT PRIMARY KEY,payload TEXT NOT NULL);''')
    def publish_home(self,state='ONLINE',current_job=None):
        from . import __version__
        r={'worker_id':'BAKAI-WORKER-01','type':'HOME_WORKER','domain':['LIFE','STUDIO','SYSTEM'],
           'capabilities':HOME_CAPS,'credential':'LOCAL OS ACL; outbound cloud credential remains scoped separately',
           'last_seen':stamp(),'version':__version__,'status':state,'current_job':current_job}
        with self.engine.db() as d:d.execute('INSERT OR REPLACE INTO fabric_workers VALUES(?,?)',(r['worker_id'],packed(r)))
    def workers(self):
        from datetime import datetime,timezone
        with self.engine.db() as d:r=d.execute("SELECT payload FROM fabric_workers WHERE id='BAKAI-WORKER-01'").fetchone()
        home=json.loads(r[0]) if r else {'worker_id':'BAKAI-WORKER-01','type':'HOME_WORKER','capabilities':HOME_CAPS,'last_seen':None,'status':'OFFLINE','current_job':None}
        if home['last_seen'] and (datetime.now(timezone.utc)-datetime.fromisoformat(home['last_seen'])).total_seconds()>30:home['status']='OFFLINE'
        return [home,{'worker_id':'BAKAI-CLOUD-CONTROL','type':'CLOUD_WORKER','status':'EXTERNAL CONTROL PLANE; local execution not enabled',
                'capabilities':['control','API','lightweight coordination'],'last_seen':None,'current_job':None,'credential':'separate cloud service bindings'},
               {'worker_id':'BAKAI-WORKER-HEAVY-01','type':'HEAVY_WORKER','status':'NOT ENROLLED',
                'capabilities':['coding','large_ai','gpu','large_analysis','build','media'],'last_seen':None,'current_job':None,'credential':'PENDING individual enrollment; no shared home token'}]
    def validate(self,intent,payload):
        if intent not in INTENTS or not isinstance(payload,dict):raise ValueError('Unsupported intent/payload')
        keys={'CREATE_NOTE':{'content'},'CREATE_TASK':{'content'},'SUMMARIZE':{'content'},'CLASSIFY':{'content'},
              'UPDATE_PROJECT':{'next_action'},'RESEARCH':{'query'},'CAREER_RESEARCH':{'query'}}.get(intent,set())
        if set(payload)!=keys:raise ValueError('Unknown or missing payload fields')
        for value in payload.values():
            if not isinstance(value,str) or not value.strip() or len(value)>4000:raise ValueError('Bounded text required')
        return payload
    def enqueue(self,intent,module,payload,request=None):
        self.validate(intent,payload);m=self.org.module(module)
        action,cap=INTENTS[intent];self.org.require(module,action)
        if intent=='UPDATE_PROJECT' and m['status'] in ('PAUSED','ARCHIVED'):raise ValueError('Inactive module')
        if request is None:request=intent
        if not isinstance(request,str) or len(request)>4000:raise ValueError('Bounded request required')
        # Live research needs a reviewed provider; never fabricate fetched sources.
        state='WAITING_FOR_CAPABILITY' if cap not in HOME_CAPS else 'QUEUED'
        ident=uuid.uuid4().hex
        with self.engine.db() as d:
            d.execute('INSERT INTO fabric_jobs(id,request,intent,module,domain,owner_id,permissions,data_location,retention,risk,capability,payload,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (ident,request,intent,module,m['domain'],OWNER,packed(['OWNER_ONLY']),str(self.engine.database),
                 'LOCAL_KEEP_UNTIL_OWNER_REVIEW',f'LEVEL_{self.org.plan(module,action)["level"]}',cap,packed(payload),state,stamp()))
            self.org.event(d,'FABRIC_JOB_QUEUED',{'id':ident,'intent':intent,'status':state})
        return self.get(ident)
    def ask(self,text,module='gui-os'):return self.enqueue(**parse(text,module))
    def get(self,ident):
        with self.engine.db() as d:r=d.execute('SELECT * FROM fabric_jobs WHERE id=?',(ident,)).fetchone()
        if not r:raise ValueError('Unknown job')
        v=dict(r)
        for key in ('payload','result','verification','evidence','permissions'):
            if v[key] is not None:v[key]=json.loads(v[key])
        return v
    def jobs(self):
        with self.engine.db() as d:ids=[r[0] for r in d.execute('SELECT id FROM fabric_jobs ORDER BY created_at DESC LIMIT 30')]
        online=self.workers()[0]['status'] in ('ONLINE','BUSY')
        rows=[self.get(i) for i in ids]
        for r in rows:r['scheduling_state']='WAITING_FOR_WORKER' if r['status']=='QUEUED' and not online else r['status']
        return rows
    def claim(self):
        with self.engine.db() as d:
            d.execute('BEGIN IMMEDIATE')
            rows=d.execute("SELECT * FROM fabric_jobs WHERE status IN ('QUEUED','WAITING_FOR_POLICY') ORDER BY created_at LIMIT 100").fetchall()
            for r in rows:
                if r['intent'] not in INTENTS:
                    d.execute("UPDATE fabric_jobs SET status='FAILED',finished_at=?,error='DATA: invalid stored intent' WHERE id=?",(stamp(),r['id']));continue
                action,_=INTENTS[r['intent']]
                try:self.org.require(r['module'],action)
                except ValueError:
                    d.execute("UPDATE fabric_jobs SET status='WAITING_FOR_POLICY' WHERE id=?",(r['id'],));continue
                if r['owner_id']!=OWNER or r['client_id'] is not None:continue
                started=stamp()
                d.execute("UPDATE fabric_jobs SET status='RUNNING',started_at=?,worker_id='BAKAI-WORKER-01' WHERE id=?",(started,r['id']))
                return {**dict(r),'started_at':started,'payload':json.loads(r['payload'])}
        return None
    def recover(self):
        with self.engine.db() as d:
            d.execute("UPDATE fabric_jobs SET status='FAILED',finished_at=?,error='WORKER_INTERRUPTED: review proof before resubmitting' WHERE status='RUNNING'",(stamp(),))
    def execute(self,job):
        ident=job['id'];intent=job['intent'];p=job['payload']
        try:
            self.validate(intent,p);self.org.require(job['module'],INTENTS[intent][0])
            if job['owner_id']!=OWNER or job['client_id'] is not None:raise ValueError('Owner boundary')
            result,verification=self.run(intent,p,job)
            if verification.get('passed') is not True:raise ValueError('Result verification failed')
            proof={'job_id':ident,'request_hash':checksum({'request':job['request'],'payload':p}),
                   'result_hash':checksum(result),'route':'HOME_WORKER / '+job['capability'],
                   'demo':self.demo or intent=='DATA_CHECK_DEMO','data_boundary':'local only; not sent to cloud','rollback':result.get('rollback','not applicable: read-only')}
            with self.engine.db() as d:
                d.execute("UPDATE fabric_jobs SET status='DONE',finished_at=?,result=?,verification=?,evidence=? WHERE id=? AND status='RUNNING'",
                    (stamp(),packed(result),packed(verification),packed(proof),ident))
                self.org.event(d,'FABRIC_JOB_VERIFIED',{'id':ident,'intent':intent})
        except Exception as e:
            with self.engine.db() as d:
                d.execute("UPDATE fabric_jobs SET status='FAILED',finished_at=?,error=? WHERE id=? AND status='RUNNING'",(stamp(),'CODE_OR_TOOL: '+type(e).__name__,ident))
                self.org.event(d,'FABRIC_JOB_FAILED',{'id':ident,'cause':type(e).__name__})
        return self.get(ident)
    def run(self,intent,p,job):
        if intent in ('CREATE_NOTE','CREATE_TASK'):
            item=self.org.capture(p['content'],job['module'],'REVIEW' if intent=='CREATE_NOTE' else 'TODO')
            with self.engine.db() as d:stored=d.execute('SELECT content,domain FROM org_inbox WHERE id=?',(item['id'],)).fetchone()
            return {'item_id':item['id'],'message':'Entrada guardada localmente','rollback':'dismiss inbox item; no destructive deletion'},{'passed':stored['content']==p['content'].strip() and stored['domain']==job['domain'],'method':'read-back persisted content and domain'}
        if intent=='UPDATE_PROJECT':
            with self.engine.db() as d:
                m=json.loads(d.execute('SELECT payload FROM org_modules WHERE id=?',(job['module'],)).fetchone()[0]);old=m['next_action']
                m['next_action']=p['next_action'].strip();m['last_activity']=stamp()
                d.execute('UPDATE org_modules SET payload=? WHERE id=?',(packed(m),job['module']))
            return {'module':m['id'],'next_action':m['next_action'],'rollback':{'field':'next_action','previous':old}},{'passed':self.org.module(m['id'])['next_action']==m['next_action'],'method':'database read-back'}
        if intent in ('STATUS','HEALTH_CHECK'):
            from .core import health
            worker=health('worker');watchdog=health('watchdog');backup=health('backup')
            result={'worker':worker.get('status') if worker else 'PENDING','watchdog':watchdog.get('status') if watchdog else 'PENDING',
                    'worker_observed_at':worker.get('timestamp') if worker else None,'backup_at':backup.get('timestamp') if backup else None,
                    'mode':self.org.mode(),'modules':len(self.org.modules()),'cloud':'separate control plane; remote live check not made by this job'}
            return result,{'passed':len(self.org.modules())==10,'method':'read local persisted heartbeat and registry; DONE means report produced, not all systems healthy'}
        if intent=='CLASSIFY':
            n=normalized(p['content']);kind='IDEA' if 'ideia' in n else 'TODO' if any(w in n for w in ('fazer','tarefa','estudar')) else 'REVIEW'
            return {'kind':kind,'method':'deterministic keyword suggestion','human_review_required':True}, {'passed':kind in ('IDEA','TODO','REVIEW'),'method':'allowlisted classification; not factual verification'}
        if intent=='SUMMARIZE':
            from .ai_provider import provider
            result=provider().assist(p['content'],'summary')
            return result,{'passed':isinstance(result.get('result',{}).get('summary'),str) and result.get('external_transmission') is False,
                           'method':'schema and local transport; AI facts remain unverified draft'}
        if intent=='DATA_CHECK_DEMO':
            from .inspector import FileInspector
            r=FileInspector().inspect(b'id;value\n1;2\n2;3\n',schema={'value':'integer'})
            return {'demo':True,'report':r}, {'passed':r.get('rows')==2,'method':'fixed synthetic fixture: expected 2 rows; no customer data'}
        raise ValueError('Capability unavailable; no cloud fallback authorized')
