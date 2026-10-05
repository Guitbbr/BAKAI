import base64, json, re, secrets
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from .core import ROOT, DATA, jobs, LocalStorage, SQLiteQueue, LoopbackAuth, heartbeat, validate_config
from .host import status
TOKEN=secrets.token_urlsafe(24)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,value,code=200,kind='application/json'):
        data=value.encode() if isinstance(value,str) else json.dumps(value,ensure_ascii=False).encode()
        self.send_response(code);self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.end_headers();self.wfile.write(data)
    def valid_host(self):return self.headers.get('Host') in ('127.0.0.1:8765','localhost:8765')
    def do_GET(self):
        try:return self.route_GET()
        except __import__('sqlite3').OperationalError:return self.reply({'error':'Database temporarily unavailable'},503)
    def route_GET(self):
        if not self.valid_host():return self.reply({'error':'Invalid host'},403)
        if self.path=='/':return self.reply((ROOT/'apps/web/index.html').read_text(encoding='utf-8').replace('__TOKEN__',TOKEN),kind='text/html')
        if self.path=='/api/health':return self.reply(status())
        if self.path=='/api/jobs':return self.reply(jobs())
        if self.path=='/api/value':
            from .value import SQLiteMetricsRepository
            return self.reply(SQLiteMetricsRepository().summary())
        if self.path=='/api/pilots':
            from .pilot_engine import PilotEngine,QUESTIONS
            return self.reply({'pilots':PilotEngine().list(),'questions':QUESTIONS})
        if self.path=='/api/admin':
            from .pilot_engine import PilotEngine
            p=PilotEngine().list()
            return self.reply({'clients':sorted(set(x['client'] for x in p if not x['demo'])), 'pilots':len([x for x in p if not x['demo'] and x['status'] not in ('DISCOVERY','REJECTED')]),'validated_automations':len([x for x in p if not x['demo'] and x['status']=='VALIDATED']),'estimated_client_savings_brl':round(sum(x.get('value',{}).get('net_value',0) for x in p if not x['demo'] and x['status']=='VALIDATED'),2),'mrr_brl':0,'revenue_brl':0,'paying_customers':0,'cloud_deployed':False})
        if re.fullmatch('/api/report/[a-f0-9]{32}',self.path):
            file=DATA/'results'/(self.path.rsplit('/',1)[1]+'.json')
            if file.exists():return self.reply(json.loads(file.read_text(encoding='utf-8')))
        return self.reply({'error':'Not found'},404)
    def do_POST(self):
        if not LoopbackAuth().allow(self.headers.get('Origin',''),self.headers.get('Host','')) or self.headers.get('X-BAKAI-CSRF')!=TOKEN:
            return self.reply({'error':'Local origin/token required'},403)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<2_800_000:raise ValueError('Request too large')
            data=json.loads(self.rfile.read(length))
            if self.path.startswith('/api/pilot/'):
                from .pilot_engine import PilotEngine,pricing
                e=PilotEngine();action=self.path.rsplit('/',1)[1]
                if action=='discovery':r=e.discover(data)
                elif action=='analyze':r=e.analyze(data['id'],data)
                elif action=='review':r=e.review(data['id'],data)
                elif action=='case':r={'draft':e.case(data['id'])}
                elif action=='pricing':r=pricing(data)
                else:raise ValueError('Unknown action')
                return self.reply(r,201)
            if self.path=='/api/jobs':
                if data.get('test_data') is not True:raise ValueError('Only test data authorized')
                if not str(data.get('filename','')).lower().endswith('.csv'):raise ValueError('CSV required')
                content=base64.b64decode(data['content'],validate=True)
                if len(content)>2_000_000:raise ValueError('File too large')
                schema=data.get('schema',{})
                if not isinstance(schema,dict) or any(v not in ('string','number','integer','date') for v in schema.values()):raise ValueError('Invalid schema')
                baseline=data.get('value_baseline')
                if baseline is not None:
                    from .value import validate_baseline
                    baseline=validate_baseline(baseline)
                key=LocalStorage().put(content)
                ident=SQLiteQueue().enqueue({'file':key,'schema':schema,'id_column':data.get('id_column'),'test_data':True,'value_baseline':baseline})
                return self.reply({'id':ident},201)
            if self.path=='/api/backup':
                from .backup import create_backup
                return self.reply(create_backup())
            return self.reply({'error':'Not found'},404)
        except Exception as e:return self.reply({'error':'Request rejected: '+type(e).__name__},400)
def main():
    # Local prototype only; do not expose this server through a tunnel or LAN.
    config=ROOT/'config/local.json'
    if config.exists():validate_config(json.loads(config.read_text(encoding='utf-8-sig')))
    heartbeat('host',{'status':'online'})
    server=ThreadingHTTPServer(('127.0.0.1',8765),Handler);server.daemon_threads=True;server.serve_forever()
if __name__=='__main__':main()
