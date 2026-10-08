import json, os, subprocess, sys, time
from datetime import datetime, timezone
from urllib.request import urlopen
from .core import ROOT, DATA, heartbeat, health
from .worker import logger
from .host import metrics
def main():
    DATA.mkdir(exist_ok=True,parents=True)
    # Lifetime exclusive file lock prevents a second supervisor/worker.
    import msvcrt
    lock=open(DATA/'supervisor.lock','a+b');lock.write(b'0');lock.flush();lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:return
    children={};attempts={'worker':[],'server':[],'mobile':[]};last_backup=0;last_cloud_check=0;last_report=0;log=logger('watchdog');boot_observed=False;started=time.time()
    from .cloud_config import bridge_environment
    cloud_env=None;cloud_warning=[]
    try:cloud_env=bridge_environment(ROOT/'config/cloud.local.json')
    except (ValueError,KeyError,OSError):cloud_warning=['cloud configuration rejected'];log.warning('Cloud settings rejected; local services remain enabled')
    if cloud_env:attempts['bridge']=[]
    try:
        while True:
            degraded=list(cloud_warning)
            for name in attempts:
                child=children.get(name)
                if child is None or child.poll() is not None:
                    attempts[name]=[t for t in attempts[name] if time.time()-t<600]
                    if len(attempts[name])>=3:degraded.append(name+' restart limit');continue
                    children[name]=subprocess.Popen([sys.executable,'-m','bakai.'+name],cwd=ROOT,env={**os.environ,**cloud_env} if name=='bridge' else None,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                    attempts[name].append(time.time());log.info('Started %s',name)
            w=health('worker')
            if w and (datetime.now(timezone.utc)-datetime.fromisoformat(w['timestamp'])).total_seconds()>60:degraded.append('worker heartbeat stale')
            try:
                with urlopen('http://127.0.0.1:8765/api/health',timeout=3) as response:
                    if response.status!=200:degraded.append('host health failed')
            except Exception:degraded.append('host unavailable')
            disks=metrics()['disks']
            for name,d in disks.items():
                if d.get('unavailable') or d.get('free_gb',0)<2:degraded.append(name+' disk unavailable/low')
            if time.time()-last_backup>3600:
                backup=health('backup')
                stale=last_backup==0 or not backup or (datetime.now(timezone.utc)-datetime.fromisoformat(backup['timestamp'])).total_seconds()>86400
                if stale:
                    try:
                        from .backup import create_backup,verify_restore,offsite_source_copy
                        r=create_backup();restore=verify_restore(r['path']);offsite=None
                        config=ROOT/'config/local.json'
                        if config.exists():
                            destination=json.loads(config.read_text(encoding='utf-8-sig')).get('onedrive_backup')
                            if destination:offsite=offsite_source_copy(r['path'],destination)
                        heartbeat('backup',{**r,'restore_test':restore,'offsite':offsite});heartbeat('backup_error',{'active':False})
                    except Exception as e:
                        degraded.append('backup failed');log.error('backup %s',type(e).__name__)
                        heartbeat('backup_error',{'active':True,'error_type':type(e).__name__})
                last_backup=time.time()
            backup=health('backup')
            failure=health('backup_error')
            if failure and failure.get('active'):degraded.append('last backup validation failed')
            if not backup or (datetime.now(timezone.utc)-datetime.fromisoformat(backup['timestamp'])).total_seconds()>90000:degraded.append('backup stale')
            if time.time()-last_cloud_check>3600:
                last_cloud_check=time.time()
                try:
                    from .cloud_backup import load_config,backup_due,run_backup
                    if load_config() and backup_due(health('cloud_backup')):
                        run_backup();log.info('Cloud backup and isolated restore validated')
                except Exception as e:
                    log.error('Cloud backup failed: %s',type(e).__name__)
            from .cloud_backup import public_status
            if public_status()['status']!='OK':degraded.append('cloud backup '+public_status()['status'].lower())
            heartbeat('watchdog',{'status':'DEGRADED' if degraded else 'ONLINE','warnings':degraded,'pid':os.getpid(),'children':{n:p.pid for n,p in children.items()}})
            heartbeat('scheduler',{'status':'ONLINE','owner':'watchdog','backup_check_seconds':3600,'local_backup_max_age_seconds':86400,'cloud_backup_requires_user_credential':True})
            if not boot_observed and time.time()-started>15:
                try:
                    from .boot_observation import record
                    record();boot_observed=True
                except Exception as e:log.warning('Boot observation %s',type(e).__name__)
            if time.time()-last_report>86400:
                from .host import status
                snapshot=status();(DATA/'host-latest.json').write_text(json.dumps(snapshot),encoding='utf-8')
                logger('daily-health').info(json.dumps(snapshot));last_report=time.time()
            time.sleep(10)
    finally:
        for p in children.values():
            if p.poll() is None:p.terminate()
        lock.close()
if __name__=='__main__':main()
