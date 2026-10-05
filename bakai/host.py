import ctypes, shutil, socket, time
from .core import health, WORKER_ID
from . import __version__
class MEMORY(ctypes.Structure):
    _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ('total','avail','page_total','page_avail','virtual_total','virtual_avail','extended')]
def sample():
    m=MEMORY();m.length=ctypes.sizeof(m);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    idle,kernel,user=(ctypes.c_ulonglong() for _ in range(3))
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle),ctypes.byref(kernel),ctypes.byref(user))
    return idle.value,kernel.value+user.value,m
def metrics(interval=0.1):
    ctypes.windll.kernel32.GetTickCount64.restype=ctypes.c_ulonglong
    a=sample();time.sleep(interval);b=sample();delta=b[1]-a[1]
    cpu=round(100*(1-(b[0]-a[0])/delta),1) if delta else 0
    disks={}
    for drive in ('C:/','D:/'):
        try:
            d=shutil.disk_usage(drive);disks[drive]={'free_gb':round(d.free/1e9,2),'used_percent':round(d.used/d.total*100,1)}
        except OSError:disks[drive]={'unavailable':True}
    return {'worker_id':WORKER_ID,'hostname':socket.gethostname(),'uptime_seconds':int(ctypes.windll.kernel32.GetTickCount64()/1000),
            'cpu_percent':cpu,'ram_percent':b[2].load,'ram_available_gb':round(b[2].avail/1e9,2),'disks':disks,'application_version':__version__}
def status():
    from datetime import datetime,timezone
    result=metrics();w=health('worker');result['last_heartbeat']=w
    result['worker_status']='OFFLINE'
    if w and (datetime.now(timezone.utc)-datetime.fromisoformat(w['timestamp'])).total_seconds()<20:result['worker_status']=w.get('status','ONLINE')
    result['backup']=health('backup');result['backup_error']=health('backup_error');result['watchdog']=health('watchdog');return result
