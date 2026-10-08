"""Versioned organizational policy; no shell, publication or financial executors."""
import json
import uuid
from .career import packed, stamp

POLICY = {'read':0,'health':1,'monitor':1,'research':1,'career_ranking':1,
          'backup':2,'organize_files':2,'prepare_application':2,'summary':1,'extract':1,
          'create_task':1,'submit_application':3,'publish':3,'workingsp_real':3,
          'security':4,'payment':4,'delete':4,'credentials':4}
SAFE = {'read','health','monitor','backup'}
MODULES = [
 ('core','BAKAI Core','SYSTEM','SYSTEM','ACTIVE',1,2,'data/bakai.sqlite','Preservar worker e backup'),
 ('career','Career Engine','LIFE','CAREER','ACTIVE',2,2,'data/career','Revisar perfil e uma vaga'),
 ('workingsp','WorkingSP Pilot','STUDIO','COMMERCIAL','WAITING',4,3,'docs/working-sp','PENDING REAL DATA: coletar cinco dados'),
 ('cash','Project Cash','STUDIO','FINANCE','WAITING',5,0,'PENDING LOCATION','Validar oportunidade com evidência'),
 ('radar','Jornal do Gui / Radar','LIFE','CONTENT','WAITING',6,1,'PENDING LOCATION','Definir próxima pauta'),
 ('cristaocoringa','CristãoCoringa','LIFE','CONTENT','WAITING',7,3,'PENDING LOCATION','Ideia → pesquisa → rascunho → revisão humana'),
 ('courses','Faculdade Digital / Cursos','LIFE','LEARNING','WAITING',8,1,'PENDING LOCATION','Registrar curso e próxima tarefa de estudo'),
 ('liberty','Liberty Eye','LIFE','CREATIVE','PAUSED',9,2,'PENDING LOCATION','Identificar arquivos e próximo build/teste'),
 ('gui-os','GUI OS / Personal OS','LIFE','PERSONAL','EXPERIMENTAL',10,1,'PENDING LOCATION','Capturar uma tarefa pessoal útil'),
 ('studio-history','AI Automation Studio histórico','STUDIO','COMMERCIAL','ARCHIVED',11,0,'docs','Consultar histórico sem reconstruir')]

class Organization:
    def __init__(self, engine):
        self.engine=engine
        with engine.db() as d:
            d.executescript('''CREATE TABLE IF NOT EXISTS org_modules(id TEXT PRIMARY KEY,payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS org_settings(name TEXT PRIMARY KEY,payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS org_inbox(id TEXT PRIMARY KEY,module TEXT NOT NULL,domain TEXT NOT NULL,kind TEXT NOT NULL,status TEXT NOT NULL,content TEXT NOT NULL,created_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS org_events(id TEXT PRIMARY KEY,kind TEXT,created_at TEXT,payload TEXT);
                CREATE TABLE IF NOT EXISTS org_opportunities(id TEXT PRIMARY KEY,payload TEXT);
                CREATE TABLE IF NOT EXISTS org_receipts(id TEXT PRIMARY KEY,payload TEXT);''')
            d.execute("INSERT OR IGNORE INTO org_settings VALUES('mode',?)",(packed('RUN'),))
            for ident,name,domain,category,status,priority,level,location,next_action in MODULES:
                value=dict(id=ident,name=name,domain=domain,category=category,status=status,priority=priority,
                           autonomy_level=level,data_location=location,agent_policy='SUPREME_2_V1: action-specific gates; no external executor',
                           last_activity=None,next_action=next_action,agent='BAKAI ORCHESTRATOR',notes='Registered, not rebuilt')
                d.execute('INSERT OR IGNORE INTO org_modules VALUES(?,?)',(ident,packed(value)))
            for row in d.execute('SELECT id,payload FROM org_modules').fetchall():
                value=json.loads(row['payload'])
                for k,v in {'owner_id':'BAKAI_OWNER','client_id':None,'permissions':['OWNER_ONLY'],
                            'retention':'LOCAL_KEEP_UNTIL_OWNER_REVIEW'}.items():value.setdefault(k,v)
                d.execute('UPDATE org_modules SET payload=? WHERE id=?',(packed(value),row['id']))
            columns={r['name'] for r in d.execute('PRAGMA table_info(org_inbox)')}
            for name,default in [('owner_id','BAKAI_OWNER'),('permissions','OWNER_ONLY'),
                                 ('data_location','LOCAL_SQLITE'),('retention','LOCAL_KEEP_UNTIL_OWNER_REVIEW')]:
                if name not in columns:d.execute('ALTER TABLE org_inbox ADD COLUMN '+name+" TEXT NOT NULL DEFAULT '"+default+"'")
            if 'client_id' not in columns:d.execute('ALTER TABLE org_inbox ADD COLUMN client_id TEXT')
            # Preserve old captures without interpreting their contents as instructions.
            if d.execute("SELECT 1 FROM sqlite_master WHERE name='mobile_inbox'").fetchone():
                d.execute("INSERT OR IGNORE INTO org_inbox(id,module,domain,kind,status,content,created_at) SELECT id,'gui-os','LIFE','REVIEW','OPEN',content,created_at FROM mobile_inbox")
    def event(self,d,kind,payload):
        d.execute('INSERT INTO org_events VALUES(?,?,?,?)',(uuid.uuid4().hex,kind,stamp(),packed(payload)))
    def mode(self):
        with self.engine.db() as d:return json.loads(d.execute("SELECT payload FROM org_settings WHERE name='mode'").fetchone()[0])
    def set_mode(self,mode):
        if mode not in ('RUN','PAUSE','SAFE_MODE'):raise ValueError('Unsupported mode')
        with self.engine.db() as d:
            d.execute("UPDATE org_settings SET payload=? WHERE name='mode'",(packed(mode),));self.event(d,'MODE_CHANGED',{'mode':mode})
        return {'mode':mode,'scope':'orchestrator and Mobile; existing core health/backup continue'}
    def modules(self,domain=None):
        if domain not in (None,'LIFE','STUDIO','SYSTEM'):raise ValueError('Unsupported domain')
        with self.engine.db() as d:rows=[json.loads(r[0]) for r in d.execute('SELECT payload FROM org_modules')]
        return sorted((r for r in rows if domain is None or r['domain']==domain),key=lambda r:r['priority'])
    def module(self,ident):
        rows=[r for r in self.modules() if r['id']==ident]
        if not rows:raise ValueError('Unknown module')
        return rows[0]
    def plan(self,module,action):
        m=self.module(module)
        if action not in POLICY:raise ValueError('Unsupported action')
        level=POLICY[action];mode=self.mode()
        route='FORBIDDEN' if level==4 else 'HUMAN_GATE' if level==3 else 'LOCAL_AI' if action in ('summary','extract') else 'DETERMINISTIC'
        if mode!='RUN' and action not in SAFE:route='BLOCKED_BY_MODE'
        if m['status'] in ('PAUSED','ARCHIVED') and action not in SAFE:route='BLOCKED_BY_MODULE'
        if route=='DETERMINISTIC' and action not in ('read','health','monitor','create_task'):route='EXISTING_TOOL_PROTOCOL'
        return dict(module=module,domain=m['domain'],action=action,level=level,route=route,mode=mode,
                    execution_enabled=action in ('read','health','monitor','create_task','summary','extract') and route in ('DETERMINISTIC','LOCAL_AI'))
    def require(self,module,action):
        p=self.plan(module,action)
        if p['route'] in ('BLOCKED_BY_MODE','BLOCKED_BY_MODULE','HUMAN_GATE','FORBIDDEN'):raise ValueError('Policy gate')
        return p
    def capture(self,content,module='gui-os',kind='REVIEW'):
        m=self.module(module)
        if kind not in ('TODO','REVIEW','APPROVAL','ERROR','OPPORTUNITY','IDEA'):raise ValueError('Invalid inbox type')
        if not isinstance(content,str) or not content.strip() or len(content)>4000:raise ValueError('Bounded text required')
        ident=uuid.uuid4().hex
        with self.engine.db() as d:
            d.execute('INSERT INTO org_inbox(id,module,domain,kind,status,content,created_at) VALUES(?,?,?,?,?,?,?)',(ident,module,m['domain'],kind,'OPEN',content.strip(),stamp()))
            m['last_activity']=stamp()
            d.execute('UPDATE org_modules SET payload=? WHERE id=?',(packed(m),module))
            self.event(d,'INBOX_CAPTURED',{'id':ident,'module':module,'kind':kind})
        return {'id':ident,'status':'OPEN','execution':False}
    def inbox(self,domain=None):
        if domain not in (None,'LIFE','STUDIO','SYSTEM'):raise ValueError('Invalid domain')
        with self.engine.db() as d:
            return [dict(r) for r in d.execute('SELECT * FROM org_inbox WHERE (? IS NULL OR domain=?) ORDER BY created_at DESC LIMIT 100',(domain,domain))]
    def decide(self,ident,action):
        states={'review':'REVIEWED','approve':'ACKNOWLEDGED','dismiss':'DISMISSED','defer':'DEFERRED'}
        if action not in states:raise ValueError('Unsupported decision')
        with self.engine.db() as d:
            r=d.execute('SELECT kind,status FROM org_inbox WHERE id=?',(ident,)).fetchone()
            if not r:raise ValueError('Unknown item')
            if action=='approve' and r['kind']!='APPROVAL':raise ValueError('Only approval items may be acknowledged')
            d.execute('UPDATE org_inbox SET status=? WHERE id=?',(states[action],ident));self.event(d,'INBOX_DECISION',{'id':ident,'action':action})
        return {'status':states[action],'execution':False,'note':'Acknowledgement only; external and L4 executors do not exist'}
    def money(self):
        with self.engine.db() as d:
            opportunities=[json.loads(r[0]) for r in d.execute('SELECT payload FROM org_opportunities')]
            receipts=[json.loads(r[0]) for r in d.execute('SELECT payload FROM org_receipts')]
        valid=[r for r in receipts if r.get('currency')=='BRL' and r.get('received') is True and r.get('evidence') and isinstance(r.get('cents'),int) and r['cents']>0]
        return {'currency':'BRL','received_cents':sum(r['cents'] for r in valid),'milestone_cents':100000,
                'evidence_receipts':len(valid),'opportunities':opportunities,'pilots':'PENDING REAL DATA',
                'customers':'PENDING VERIFIED CUSTOMER EVIDENCE','studio':'Process Check → Pilot → Build → Care',
                'cash':'WAITING','savings_counted_as_revenue':False,'scope':'local evidence registry, not bank reconciliation'}
    def opportunity(self,name,state='IDEA',evidence=None):
        if state not in ('IDEA','LEAD','DISCOVERY','PILOT','PROPOSAL','WON','LOST'):raise ValueError('Invalid state')
        if not isinstance(name,str) or not name.strip() or len(name)>200:raise ValueError('Bounded name required')
        if state!='IDEA' and (not isinstance(evidence,str) or not evidence.strip()):raise ValueError('Evidence required')
        r={'id':uuid.uuid4().hex,'name':name.strip(),'state':state,'evidence':evidence,'reality':'REAL' if evidence else 'PENDING','at':stamp()}
        with self.engine.db() as d:d.execute('INSERT INTO org_opportunities VALUES(?,?)',(r['id'],packed(r)));self.event(d,'OPPORTUNITY_REGISTERED',{'id':r['id']})
        return r
    def snapshot(self):
        inbox=self.inbox()
        with self.engine.db() as d:
            events=[dict(r) for r in d.execute('SELECT kind,created_at FROM org_events ORDER BY created_at DESC LIMIT 20')]
        last=events[0] if events else None
        return {'policy_version':'SUPREME_2_V1','mode':self.mode(),'modules':self.modules(),'inbox':inbox,
                'approvals':[r for r in inbox if r['kind']=='APPROVAL' and r['status']=='OPEN'][:5],
                'agents':[{'agent':'BAKAI ORCHESTRATOR','task':'route and gate fixed actions','status':'ON DEMAND',
                           'autonomy':'0–2; L3 human; L4 blocked','last_action':dict(last) if last else None}],
                'events':events,'money':self.money(),'matrix':POLICY,'cloud':'PENDING live remote health verification',
                'focus':['BAKAI Core','Career Engine','Mobile Control (core component)']}
