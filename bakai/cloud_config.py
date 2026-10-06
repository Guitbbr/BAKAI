"""Optional persistent bridge settings. This file never contains provider admin keys."""
import json,re
from .bridge import HTTPTransport

def bridge_environment(path):
    if not path.exists():return None
    p=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(p,dict) or set(p)-{'enabled','url','worker_id','token','poll_seconds'}:
        raise ValueError('Unsupported cloud setting')
    if p.get('enabled') is not True:return None
    token=p.get('token');worker=p.get('worker_id');interval=p.get('poll_seconds',15)
    if not isinstance(token,str) or not re.fullmatch('[a-f0-9]{64}',token):raise ValueError('Scoped worker token required')
    if not isinstance(worker,str) or not re.fullmatch('[A-Za-z0-9_-]{1,80}',worker):raise ValueError('Worker identity required')
    if not isinstance(p.get('url'),str):raise ValueError('HTTPS endpoint required')
    if type(interval) is not int or not 10<=interval<=60:raise ValueError('Bounded polling interval required')
    HTTPTransport(p['url'],token)
    return {'BAKAI_CONTROL_URL':p['url'],'BAKAI_BRIDGE_TOKEN':token,'BAKAI_CLOUD_WORKER_ID':worker,'BAKAI_POLL_SECONDS':str(interval),'BAKAI_BRIDGE_DEV':'0'}
