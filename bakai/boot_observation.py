"""Persist startup service evidence. A manual restart is never a boot-test PASS."""
import ctypes
import json
from urllib.request import Request,build_opener,ProxyHandler
from .core import DATA,health,now

def record():
    from .host import metrics
    from .core import ROOT
    session=ctypes.c_ulong()
    ctypes.windll.kernel32.ProcessIdToSessionId(__import__('os').getpid(),ctypes.byref(session))
    components={name:health(name) for name in ('worker','watchdog','bridge','scheduler','backup')}
    result={'timestamp':now(),'session_id':session.value,'uptime_seconds':metrics(0.02)['uptime_seconds'],
            'components':{k:{'status':v.get('status','RECORDED'),'timestamp':v.get('timestamp')} if v else None for k,v in components.items()},
            'mobile_local_http':False,'cloud_http':False,'before_login_boot_test':'PENDING',
            'note':'Service availability evidence; not proof of physical power recovery or absence of interactive login'}
    opener=build_opener(ProxyHandler({}))
    try:
        with opener.open('http://127.0.0.1:8792/api/state',timeout=5) as r:result['mobile_local_http']=r.status==200
    except OSError:pass
    try:
        from .cloud_config import bridge_environment
        c=bridge_environment(ROOT/'config/cloud.local.json')
        if c:
            with opener.open(Request(c['BAKAI_CONTROL_URL']+'/api/config',headers={'User-Agent':'BAKAI-Worker/5.1'}),timeout=10) as r:result['cloud_http']=r.status==200
    except (OSError,ValueError):pass
    if session.value==0 and result['uptime_seconds']<300:
        result['before_login_boot_test']='PARTIAL: session 0 near boot; correlate AtStartup receipt and login timestamps'
    target=DATA/'boot';target.mkdir(exist_ok=True)
    (target/'service-observation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result
