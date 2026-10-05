"""Read-only checks run by the independent runtime after login."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bakai.core import connect,DATA,ROOT
b=json.loads((DATA/'reboot-baseline.json').read_text(encoding='utf-8-sig'))
with connect() as db:
    integrity=db.execute('PRAGMA integrity_check').fetchone()[0]
    ids={r[0] for r in db.execute('SELECT id FROM jobs')}
missing=sorted(set(b['job_ids'])-ids)
print(json.dumps({'sqlite_ok':integrity=='ok','history_ok':not missing,'missing_jobs':missing,'runtime':sys.executable,'independent_runtime':str(Path(sys.executable).resolve()).lower().startswith('c:\\bakai\\runtime\\'),'private_inputs_preserved':all((ROOT/p).is_file() for p in b.get('private_files',[]))}))
