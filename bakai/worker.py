import json, logging, logging.handlers, time
from .core import DATA, SQLiteQueue, LocalStorage, heartbeat, jobs
from .inspector import FileInspector
from .value import calculate, SQLiteMetricsRepository
from .repositories import SQLiteWorkerRegistry
def logger(name):
    DATA.mkdir(exist_ok=True,parents=True);folder=DATA/'logs';folder.mkdir(exist_ok=True)
    log=logging.getLogger(name);log.setLevel(logging.INFO)
    if not log.handlers:
        handler=logging.handlers.RotatingFileHandler(folder/(name+'.log'),maxBytes=500000,backupCount=3,encoding='utf-8')
        log.addHandler(handler)
    return log
def execute(job,queue):
    begin=time.monotonic()
    try:
        if job['type']!='file.inspect':raise ValueError('Unsupported job type')
        config=json.loads(job['input'])
        report=FileInspector().inspect(LocalStorage().get(config['file']),schema=config.get('schema'),id_column=config.get('id_column'))
        elapsed=time.monotonic()-begin
        if config.get('value_baseline') is not None:
            value=calculate(config['value_baseline'],elapsed);report['value_meter']=value
            SQLiteMetricsRepository().put(job['id'],value)
        folder=DATA/'results';folder.mkdir(exist_ok=True);key=job['id']+'.json'
        (folder/key).write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8')
        queue.finish(job['id'],{'report':key,'duration_seconds':round(time.monotonic()-begin,4)})
        logger('worker').info('job %s succeeded',job['id'])
    except Exception as e:
        # No payload/file content in error logs.
        queue.finish(job['id'],error='Validation/processing error: '+type(e).__name__)
        logger('worker').error('job %s failed %s',job['id'],type(e).__name__)
def main():
    queue=SQLiteQueue();queue.recover();history=jobs();last=history[0]['id'] if history else None
    from .career import CareerEngine
    from .fabric import Fabric
    fabric=Fabric(CareerEngine())
    fabrics=[fabric]
    if (DATA/'career/mobile-demo.sqlite').exists():
        fabrics.append(Fabric(CareerEngine(DATA/'career/mobile-demo.sqlite',DATA/'career/mobile-demo'),demo=True))
    for f in fabrics:f.recover()
    needs_recovery=False
    while True:
        try:
            if needs_recovery:queue.recover();needs_recovery=False
            publish('ONLINE',last)
            for f in fabrics:
                f.publish_home()
                safe_job=f.claim()
                if safe_job:
                    import threading
                    stop=threading.Event()
                    def pulse():
                        while not stop.wait(10):
                            try:publish('BUSY',last,safe_job['id']);f.publish_home('BUSY',safe_job['id'])
                            except Exception:pass
                    publish('BUSY',last,safe_job['id']);f.publish_home('BUSY',safe_job['id'])
                    thread=threading.Thread(target=pulse,daemon=True);thread.start()
                    try:f.execute(safe_job)
                    finally:stop.set();thread.join(timeout=2)
                    last=safe_job['id']
            job=queue.claim()
            if job:
                publish('BUSY',last,job['id']);execute(job,queue);last=job['id']
            else:time.sleep(2)
        except __import__('sqlite3').OperationalError:
            needs_recovery=True;logger('worker').warning('SQLite temporarily unavailable; retrying in 5s');time.sleep(5)
def publish(state,last,current=None):
    import socket,os
    from .host import metrics
    from . import __version__
    snapshot=metrics(0.02)
    SQLiteWorkerRegistry().publish({'worker_id':__import__('bakai.core',fromlist=['WORKER_ID']).WORKER_ID,'version':__version__,
        'hostname':socket.gethostname(),'status':state,'pid':os.getpid(),'cpu':snapshot['cpu_percent'],'cpu_scope':'host_total','ram':snapshot['ram_percent'],
        'disk':snapshot['disks'],'current_job':current,'last_job':last,'last_seen':__import__('bakai.core',fromlist=['now']).now()})
if __name__=='__main__':main()
