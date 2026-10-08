"""Read-only unattended account probe; no credential material is exported."""
import json
import os
from urllib.request import Request,build_opener,ProxyHandler
from .core import DATA,ROOT,connect

def main():
    result={'account':os.environ.get('USERNAME'),'pid':os.getpid(),'sqlite':False,'cloud_https':False,
            'bridge_config':False,'cloud_backup_user_credential':False,'errors':[]}
    try:
        with connect() as d:result['sqlite']=d.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    except Exception as e:result['errors'].append('SQLite '+type(e).__name__)
    try:
        from .cloud_config import bridge_environment
        config=bridge_environment(ROOT/'config/cloud.local.json');result['bridge_config']=bool(config)
        if config:
            req=Request(config['BAKAI_CONTROL_URL']+'/api/config',headers={'User-Agent':'BAKAI-Worker/5.1'})
            with build_opener(ProxyHandler({})).open(req,timeout=15) as response:result['cloud_https']=response.status==200
    except Exception as e:result['errors'].append('Cloud '+type(e).__name__)
    try:
        from .cloud_backup import cli_credential
        result['cloud_backup_user_credential']=bool(cli_credential())
    except Exception as e:result['errors'].append('User credential '+type(e).__name__)
    target=DATA/'boot';target.mkdir(exist_ok=True)
    (target/'probe.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if __name__=='__main__':main()
