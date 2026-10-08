"""Small private control surface. No shell execution, external messages or submission."""
import argparse
import hmac
import json
import secrets
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .career import CareerEngine, checksum, packed, stamp
from . import core

ROOT = core.ROOT / 'apps/mobile'

def seed_demo(engine):
    """Recreate synthetic data after recovery; never touch the production engine."""
    try:engine.profile()
    except ValueError:
        engine.save_profile({'name':'FICTIONAL DEMO ONLY','headline':{'pt':'Operações fictícias','en':'Fictional operations'},
            'summary':{'pt':'Dados sintéticos, nenhum envio real','en':'Synthetic data, no real submission'},
            'skills':[{'name':'Excel','level':'intermediate','evidence':'KNOWN','source':'synthetic fixture'}],
            'experiences':[],'education':[],'projects':[],'languages':[]},'Synthetic fixture; not real user approval')
    if not engine.jobs():
        j=engine.add_job({'company':'FICTIONAL DEMO','title':'Operations Analyst Jr','country':'BR','location':'Test location',
            'source':'TEST_FIXTURE','official_url':'https://example.com/jobs/mobile-demo','requirements':['Excel','SQL'],
            'requirements_complete':True,'seniority':'JUNIOR','work_mode':'HYBRID','demo':True})
        engine.verify(j['id'],'VERIFIED_OPEN',j['official_url'],'Synthetic fixture, not internet verification','test_fixture')
        engine.enqueue(j['id'],'APPLY_FIRST')
    return engine

class MobileStore:
    def __init__(self, engine):
        self.engine = engine
        self.lock = threading.RLock()
        with engine.db() as d:
            d.executescript('''CREATE TABLE IF NOT EXISTS mobile_settings(name TEXT PRIMARY KEY,payload TEXT);
                CREATE TABLE IF NOT EXISTS mobile_inbox(id TEXT PRIMARY KEY,content TEXT,created_at TEXT);
                CREATE TABLE IF NOT EXISTS mobile_decisions(id TEXT PRIMARY KEY,payload TEXT);
                CREATE TABLE IF NOT EXISTS mobile_events(id TEXT PRIMARY KEY,kind TEXT,created_at TEXT,payload TEXT);
                CREATE TABLE IF NOT EXISTS mobile_projects(id TEXT PRIMARY KEY,payload TEXT);
                CREATE TABLE IF NOT EXISTS mobile_proofs(id TEXT PRIMARY KEY,payload TEXT);''')
        from .organization import Organization
        self.organization=Organization(engine)
        from .fabric import Fabric
        self.fabric=Fabric(engine,demo=engine.database.name=='mobile-demo.sqlite')
    def event(self, kind, payload):
        with self.engine.db() as d:
            d.execute('INSERT INTO mobile_events VALUES(?,?,?,?)',(uuid.uuid4().hex,kind,stamp(),packed(payload)))
    def paused(self):
        with self.engine.db() as d: r=d.execute("SELECT payload FROM mobile_settings WHERE name='pause'").fetchone()
        return bool(json.loads(r[0])) if r else False
    def pause(self, value):
        if not isinstance(value,bool): raise ValueError('Boolean required')
        with self.lock:
            with self.engine.db() as d: d.execute("INSERT OR REPLACE INTO mobile_settings VALUES('pause',?)",(packed(value),))
            self.event('AUTOMATIONS_PAUSED' if value else 'AUTOMATIONS_RESUMED',{})
        return value
    def rows(self, table):
        if table not in ('mobile_decisions','mobile_projects','mobile_proofs'): raise ValueError('Invalid table')
        with self.engine.db() as d: return [json.loads(r[0]) for r in d.execute('SELECT payload FROM '+table)]
    def snapshot(self):
        jobs=self.engine.jobs(); profile=self.engine.profile()
        approvals=[]
        for j in jobs:
            try: self.engine.require_open(j); eligible=True
            except ValueError: eligible=False
            approvals.append({'id':j['id'],'company':j['company'],'title':j['title'],
                'status':j['status'],'category':j.get('category'),'gaps':j.get('gaps',[]),
                'analysis':j.get('analysis',{}),'official_url':j['official_url'],
                'eligible':eligible,'demo':bool(j.get('demo')),'queue':j.get('queue'),
                'snapshot':checksum({'job':j,'profile':profile})})
        with self.engine.db() as d:
            inbox=[dict(r) for r in d.execute('SELECT * FROM mobile_inbox ORDER BY created_at DESC LIMIT 20')]
            events=[dict(r) for r in d.execute('SELECT kind,created_at FROM mobile_events ORDER BY created_at DESC LIMIT 20')]
        from .local_ai import status as ai_status
        brief=self.engine.brief()
        if jobs and all(j.get('demo') for j in jobs):
            brief.update(verified_open=sum(j['eligible'] for j in approvals),apply_first=sum(j['eligible'] and j['queue']=='APPLY_FIRST' for j in approvals))
        return {'at':stamp(),'paused':self.paused(),'career':brief,'jobs':approvals,
            'profile_reviewed':profile.get('reviewed',False),'profile_version':profile['version'],
            'decisions':self.rows('mobile_decisions'),'inbox':inbox,'events':events,
            'projects':self.rows('mobile_projects'),'proofs':self.rows('mobile_proofs'),
            'local_ai':ai_status(),
            'priorities':['BAKAI CORE: preservar saúde e backup','CAREER ENGINE: revisar perfil e uma vaga','MOBILE CONTROL: executar um pedido útil'],
            'organization':self.organization.snapshot(),'execution_jobs':self.fabric.jobs(),'workers':self.fabric.workers(),'aster_question':'NONE'}
    def decide(self, ident, action, expected, language='PT_BR'):
        if action not in ('APPROVE','REJECT','LATER'): raise ValueError('Unsupported action')
        if language not in ('PT_BR','EN_NL'): raise ValueError('Unsupported language')
        with self.lock:
            j=self.engine.get_job(ident); p=self.engine.profile()
            current=checksum({'job':j,'profile':p})
            if not hmac.compare_digest(str(expected),current): raise ValueError('State changed; refresh and review')
            key=checksum({'job':ident,'state':current,'action':action,'language':language})
            with self.engine.db() as d: old=d.execute('SELECT payload FROM mobile_decisions WHERE id=?',(key,)).fetchone()
            if old: return json.loads(old[0])
            if action=='APPROVE':
                self.organization.require('career','prepare_application')
                if self.paused(): raise ValueError('Automations paused')
                self.engine.require_open(j)
                if j.get('queue') not in ('APPLY_FIRST','APPLY_LATER','RESERVE'):
                    raise ValueError('Choose eligible queue in Career menu first')
                packet=self.engine.prepare(ident,language)
                result='PREPARATION_AUTHORIZED — packet DRAFT; no submission approval'
            else: result='REJECTED_PREPARATION' if action=='REJECT' else 'DEFERRED_PREPARATION'
            decision={'id':key,'job_id':ident,'action':action,'result':result,'at':stamp(),'demo':bool(j.get('demo'))}
            with self.engine.db() as d: d.execute('INSERT INTO mobile_decisions VALUES(?,?)',(key,packed(decision)))
            self.event('APPLICATION_PREPARED' if action=='APPROVE' else 'PREPARATION_DECISION',{'job_id':ident,'action':action})
            return decision
    def capture(self, content):
        if not isinstance(content,str) or not content.strip() or len(content)>4000: raise ValueError('Text 1–4000 characters required')
        ident=uuid.uuid4().hex
        with self.engine.db() as d: d.execute('INSERT INTO mobile_inbox VALUES(?,?,?)',(ident,content.strip(),stamp()))
        self.event('INBOX_CAPTURED',{'id':ident})
        return {'id':ident,'status':'WAITING HUMAN REVIEW; content is data, never a command'}

def make_server(stores, port=8792, dns='', login=''):
    csrf=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def authorized(self):
            host=self.headers.get('Host','')
            local=host in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
            remote=bool(dns and login) and host==dns and hmac.compare_digest(self.headers.get('Tailscale-User-Login',''),login)
            return local or remote
        def reply(self, value, code=200, kind='application/json'):
            data=value if isinstance(value,bytes) else value.encode() if isinstance(value,str) else packed(value).encode()
            self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            self.send_header('Referrer-Policy','no-referrer'); self.end_headers(); self.wfile.write(data)
        def engine(self): return stores['demo' if self.headers.get('X-BAKAI-Demo')=='true' else 'real']
        def do_GET(self):
            if not self.authorized(): return self.reply({'error':'Private authorized device required'},403)
            try:
                if self.path=='/api/state':
                    state=self.engine().snapshot()
                    if self.engine() is stores['real']:
                        from .host import status
                        h=status();state['health']={k:h.get(k) for k in ('worker_status','watchdog','backup_error','backup')}
                        state['tasks_running']=sum(j.get('status')=='RUNNING' for j in core.jobs())
                    else: state['health']={'worker_status':'DEMO — fictional isolated data'};state['tasks_running']=0
                    state['csrf']=csrf;return self.reply(state)
                if self.path.startswith('/api/cv/'):
                    language=self.path.rsplit('/',1)[1]
                    return self.reply(self.engine().engine.cv(language),kind='text/plain; charset=utf-8')
                files={'/':'index.html','/app.js':'app.js','/style.css':'style.css','/manifest.webmanifest':'manifest.webmanifest','/sw.js':'sw.js','/offline.html':'offline.html','/icon.svg':'icon.svg'}
                if self.path in files:
                    mime={'html':'text/html; charset=utf-8','js':'text/javascript','css':'text/css','webmanifest':'application/manifest+json','svg':'image/svg+xml'}
                    file=ROOT/files[self.path];return self.reply(file.read_bytes(),kind=mime[file.suffix[1:]])
                return self.reply({'error':'Not found'},404)
            except (ValueError,KeyError,OSError): return self.reply({'error':'State unavailable'},409)
        def do_POST(self):
            if not self.authorized():return self.reply({'error':'Unauthorized'},403)
            host=self.headers.get('Host','');origin=self.headers.get('Origin','')
            scheme='https' if host==dns else 'http'
            if origin!=f'{scheme}://{host}' or not hmac.compare_digest(self.headers.get('X-BAKAI-CSRF',''),csrf):
                return self.reply({'error':'Origin/session required'},403)
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=12000: raise ValueError('Request bounded')
                value=json.loads(self.rfile.read(n));store=self.engine()
                if self.path=='/api/decision':result=store.decide(value['id'],value['action'],value['snapshot'],value.get('language','PT_BR'))
                elif self.path=='/api/pause':result={'paused':store.pause(value['paused'])}
                elif self.path=='/api/inbox':result=store.organization.capture(value['content'],value.get('module','gui-os'),value.get('kind','REVIEW'))
                elif self.path=='/api/inbox/decision':result=store.organization.decide(value['id'],value['action'])
                elif self.path=='/api/mode':result=store.organization.set_mode(value['mode'])
                elif self.path=='/api/task':
                    store.organization.require(value['module'],'create_task')
                    result=store.organization.capture(value['content'],value['module'],'TODO')
                elif self.path=='/api/execute':result=store.fabric.ask(value['content'],value.get('module','gui-os'))
                elif self.path=='/api/execute/structured':
                    if set(value)!={'intent','module','payload'}:raise ValueError('Fixed payload required')
                    result=store.fabric.enqueue(value['intent'],value['module'],value['payload'])
                elif self.path=='/api/assist':
                    if store.paused():raise ValueError('Paused')
                    store.organization.require('gui-os',value.get('task','summary'))
                    from .ai_provider import provider
                    result=provider().assist(value['content'],value.get('task','summary'))
                    store.event('LOCAL_AI_DRAFT',{'task':value.get('task','summary')})
                else:return self.reply({'error':'Unsupported action'},404)
                return self.reply(result)
            except (ValueError,KeyError,OSError):return self.reply({'error':'Action rejected; refresh, check eligibility and pause. No submission occurred.'},409)
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler);server.daemon_threads=True;return server

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8792);a=p.parse_args()
    real=MobileStore(CareerEngine());demo=MobileStore(seed_demo(CareerEngine(core.DATA/'career/mobile-demo.sqlite',core.DATA/'career/mobile-demo')))
    config=core.DATA/'mobile/access.json'
    with real.engine.db() as d:
        saved=d.execute("SELECT payload FROM mobile_settings WHERE name='access'").fetchone()
        settings=json.loads(config.read_text(encoding='utf-8-sig')) if config.exists() else json.loads(saved[0]) if saved else {}
        if settings and (set(settings)!={'dns','login'} or not isinstance(settings['dns'],str) or not settings['dns'].endswith('.ts.net:8443') or '/' in settings['dns'] or not isinstance(settings['login'],str) or not settings['login']):
            raise ValueError('Private access configuration rejected')
        if settings:d.execute("INSERT OR REPLACE INTO mobile_settings VALUES('access',?)",(packed(settings),))
    make_server({'real':real,'demo':demo},a.port,**settings).serve_forever()

if __name__=='__main__':main()
