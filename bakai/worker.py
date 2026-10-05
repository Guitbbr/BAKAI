import json, logging, logging.handlers, time
from .core import DATA, SQLiteQueue, LocalStorage, heartbeat, jobs
from .inspector import FileInspector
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
    while True:
        heartbeat('worker',{'status':'idle','pid':__import__('os').getpid(),'last_job':last})
        job=queue.claim()
        if job:
            heartbeat('worker',{'status':'running','pid':__import__('os').getpid(),'last_job':job['id']})
            execute(job,queue);last=job['id']
        else:time.sleep(2)
if __name__=='__main__':main()
