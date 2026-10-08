"""Read-only checks run by the independent runtime after login."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bakai.core import connect,DATA,ROOT
b=json.loads((DATA/'reboot-baseline.json').read_text(encoding='utf-8-sig'))
with connect() as db:
    integrity=db.execute('PRAGMA integrity_check').fetchone()[0]
    ids={r[0] for r in db.execute('SELECT id FROM jobs')}
    fabric_ids={r[0] for r in db.execute('SELECT id FROM fabric_jobs')}
missing=sorted(set(b['job_ids'])-ids)
private_ok=all((ROOT/p).is_file() and hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in b.get('private_hashes',{}).items())
print(json.dumps({'sqlite_ok':integrity=='ok','history_ok':not missing and set(b.get('fabric_job_ids',[])).issubset(fabric_ids),'missing_jobs':missing,'runtime':sys.executable,'independent_runtime':str(Path(sys.executable).resolve()).lower().startswith('c:\\bakai\\runtime\\'),'private_inputs_preserved':private_ok and all((ROOT/p).is_file() for p in b.get('private_files',[]))}))
