"""Outbound worker transport. Disabled unless explicitly configured; durable outbox."""
import base64,json,os,re,time,urllib.request,urllib.parse,uuid
from pathlib import Path
from .control import validate_job
class HTTPTransport:
    def __init__(self,url,token,dev=False):
        p=urllib.parse.urlsplit(url)
        if p.username or p.password or p.query or p.fragment:raise ValueError('Invalid endpoint')
        if p.scheme!='https' and not (dev and p.scheme=='http' and p.hostname=='127.0.0.1'):raise ValueError('HTTPS required outside loopback DEV')
        self.url=url.rstrip('/');self.token=token
    def call(self,path,payload):
        r=urllib.request.Request(self.url+path,json.dumps(payload).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+self.token,'User-Agent':'BAKAI-Worker/5.1'})
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self,*args,**kwargs):raise ValueError('Redirect rejected')
        with urllib.request.build_opener(NoRedirect).open(r,timeout=10) as response:
            raw=response.read(2_800_001)
            if len(raw)>2_800_000:raise ValueError('Response too large')
            return json.loads(raw)
class Bridge:
    def __init__(self,transport,outbox,worker_id):
        self.transport=transport;self.outbox=Path(outbox);self.outbox.mkdir(parents=True,exist_ok=True);self.worker_id=worker_id;self.failures=0;self.state='ONLINE'
    def step(self):
        try:
            for file in self.outbox.glob('*.json'):
                self.transport.call('/finish',json.loads(file.read_text()));file.rename(file.with_suffix('.sent'))
            from .host import metrics
            from . import __version__
            import socket
            m=metrics(0.02)
            hb={'worker_id':self.worker_id,'hostname':socket.gethostname(),'version':__version__,'capabilities':['DATA_CHECK','HEALTH_REPORT','BACKUP_VERIFY'],'status':'ONLINE','cpu':m['cpu_percent'],'cpu_scope':'host_total','ram':m['ram_percent'],'disk_free':m['disks'],'current_job':None}
            hb['worker_type']='HOME_WORKER';hb['domain']=['STUDIO_DEMO']
            # These describe local fabric only; cloud claim still accepts the original fixed types.
            from .fabric import HOME_CAPS
            hb['local_fabric_capabilities']=HOME_CAPS
            from .cloud_backup import public_status
            hb['cloud_backup']=public_status()
            self.transport.call('/heartbeat',hb)
            claim=self.transport.call('/claim',{'worker_id':self.worker_id})
            if claim:
                if not re.fullmatch('[a-f0-9]{32}',claim.get('id','')) or not re.fullmatch('[a-f0-9]{48}',claim.get('lease','')):raise ValueError('Invalid claim identity')
                self.transport.call('/heartbeat',{**hb,'status':'BUSY','current_job':claim['id']})
                from datetime import datetime,timezone
                started_at=datetime.now(timezone.utc).isoformat();begin=time.monotonic()
                try:result=self.execute(validate_job(claim['job']));error=False
                except Exception as e:result={'error':type(e).__name__};error=True
                if len(json.dumps(result))>250_000:result={'error':'Report exceeds bounded cloud result size'};error=True
                result['_execution']={'started_at':started_at,'duration_ms':round((time.monotonic()-begin)*1000,3)}
                result_payload={'ident':claim['id'],'worker':self.worker_id,'lease':claim['lease'],'result':result,'error':error}
                file=self.outbox/(claim['id']+'.json');pending=file.with_suffix('.partial');pending.write_text(json.dumps(result_payload));pending.replace(file)
                self.transport.call('/finish',result_payload);file.rename(file.with_suffix('.sent'))
            self.failures=0;self.state='ONLINE';return 5
        except (OSError,ValueError) as e:
            from .worker import logger
            logger('bridge').warning('Outbound bridge unavailable: %s; retry with backoff',type(e).__name__)
            self.failures+=1;self.state='DEGRADED';return min(60,5*2**min(self.failures,4))
    def execute(self,job):
        if job['type']=='DATA_CHECK':
            from .templates import inspect_template
            p=job['payload'];return inspect_template(base64.b64decode(p['content'],validate=True),p.get('template',{}))
        if job['type']=='HEALTH_REPORT':
            from .host import metrics
            return {**metrics(0.02),'worker_id':self.worker_id}
        if job['type']=='BACKUP_VERIFY':
            from .backup import verify_restore
            from .core import health
            b=health('backup')
            if not b:raise ValueError('No configured backup')
            return verify_restore(b['path'])
        raise ValueError('Rejected type')
def main():
    from .core import DATA
    t=HTTPTransport(os.environ['BAKAI_CONTROL_URL'],os.environ['BAKAI_BRIDGE_TOKEN'],os.environ.get('BAKAI_BRIDGE_DEV')=='1')
    worker=os.environ.get('BAKAI_CLOUD_WORKER_ID','BAKAI-WORKER-01')
    if not worker or len(worker)>80:raise ValueError('Invalid worker identity')
    b=Bridge(t,DATA/'bridge-outbox',worker)
    interval=int(os.environ.get('BAKAI_POLL_SECONDS','15'))
    if not 10<=interval<=60:raise ValueError('Invalid polling interval')
    from .core import heartbeat
    while True:
        delay=b.step();heartbeat('bridge',{'status':b.state,'worker_id':worker,'consecutive_failures':b.failures})
        time.sleep(max(interval,delay))
if __name__=='__main__':main()
