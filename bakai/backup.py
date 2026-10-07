import hashlib, json, shutil, sqlite3, subprocess, tempfile, zipfile, sys
from datetime import datetime,timezone
from pathlib import Path
from .core import ROOT, DATA, connect, heartbeat

DEST=Path('D:/Servidor/Backups/BAKAI')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def source_files():
    # Deployed manifest is generated during development; runtime never needs Git or PATH.
    names=json.loads((ROOT/'config/source-files.json').read_text(encoding='utf-8-sig'))['files']
    for name in names:
        p=Path(name)
        # Allowlisted source/documentation only; never include working tree private extras.
        if p.suffix.lower() not in ('.py','.js','.mjs','.md','.html','.css','.svg','.webmanifest','.ps1','.cmd','.json','.toml','.csv','.sql','.txt','.yml','.yaml') and name!='.gitignore' and p.name!='.env.example':continue
        if any(v.lower() in ('data','logs','node_modules','.git','.secrets','venv','cache') for v in p.parts):continue
        if name in ('config/local.json','config/build.json'):continue
        if p.name!='.env.example' and any(v in name.lower() for v in ('.env','credential','token','password','secret')):continue
        candidate=(ROOT/p)
        if candidate.is_file() and not candidate.is_symlink() and candidate.resolve().is_relative_to(ROOT.resolve()):yield p,candidate
def create_backup(destination=None):
    if destination is None and (ROOT/'config/local.json').exists():
        destination=json.loads((ROOT/'config/local.json').read_text(encoding='utf-8-sig')).get('backup_destination')
    dest=Path(destination) if destination else DEST
    if not dest.is_absolute():raise ValueError('Absolute backup destination required')
    dest.mkdir(parents=True,exist_ok=True)
    name='BAKAI_backup_'+datetime.now().strftime('%Y-%m-%d_%H%M%S_%f')+'.zip'
    with tempfile.TemporaryDirectory(prefix='bakai-backup-') as temp:
        stage=Path(temp)
        for relative,source in source_files():
            target=stage/'source'/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        with connect() as db:
            db_target=sqlite3.connect(stage/'bakai.sqlite');db.backup(db_target);db_target.close()
        # Database includes private discovery/metrics and sample references; source-only offsite excludes it.
        metadata={'created_at':datetime.now(timezone.utc).isoformat(),'format':1,'safe_mode':True,'retention_deletion':False,
                  'commit':json.loads((ROOT/'config/build.json').read_text(encoding='utf-8-sig')).get('commit') if (ROOT/'config/build.json').exists() else 'UNSTAMPED',
                  'excluded':'raw inputs/results/secrets/logs/git objects; offsite copy contains source/docs only'}
        (stage/'metadata.json').write_text(json.dumps(metadata),encoding='utf-8')
        files={str(p.relative_to(stage)).replace('\\','/'):digest(p) for p in stage.rglob('*') if p.is_file()}
        (stage/'manifest.json').write_text(json.dumps(files),encoding='utf-8')
        pending=dest/(name+'.partial');target=dest/name
        with zipfile.ZipFile(pending,'w',zipfile.ZIP_DEFLATED) as z:
            for p in stage.rglob('*'):
                if p.is_file():z.write(p,str(p.relative_to(stage)))
        pending.replace(target)
    result={'path':str(target),'sha256':digest(target),'size_bytes':target.stat().st_size,'safe_mode':True}
    heartbeat('backup',result);return result
def verify_restore(archive):
    with tempfile.TemporaryDirectory(prefix='bakai-restore-') as temp:
        folder=Path(temp)
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                p=Path(name)
                if p.is_absolute() or '..' in p.parts or ':' in name:raise ValueError('Unsafe archive path')
            z.extractall(folder)
        manifest=json.loads((folder/'manifest.json').read_text())
        for name,expected in manifest.items():
            target=(folder/name).resolve()
            if not target.is_relative_to(folder.resolve()) or digest(target)!=expected:raise ValueError('Integrity mismatch')
        db=sqlite3.connect(folder/'bakai.sqlite')
        integrity=db.execute('PRAGMA integrity_check').fetchone()[0];count=db.execute('SELECT count(*) FROM jobs').fetchone()[0];db.close()
        if integrity!='ok':raise ValueError('Invalid database')
        subprocess.run([sys.executable,'-c',"import sys;from pathlib import Path;sys.path.insert(0,str(Path.cwd()));from bakai.inspector import FileInspector;assert Path(__import__('bakai').__file__).is_relative_to(Path.cwd());r=FileInspector().inspect(b'id;value\\n1;2\\n',schema={'value':'integer'});assert r['rows']==1"],cwd=folder/'source',check=True,capture_output=True)
        return {'integrity':integrity,'files_verified':len(manifest),'jobs_restored':count,'smoke_test':'passed','temporary_restore':True}
def offsite_source_copy(archive,folder):
    # Separate sanitized artifact: no SQLite, uploads or result payloads in synced storage.
    destination=Path(folder);destination.mkdir(parents=True,exist_ok=True)
    target=destination/(Path(archive).stem+'_source_only.zip')
    with zipfile.ZipFile(archive) as src,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
        manifest={}
        for name in src.namelist():
            if name.startswith('source/') or name=='metadata.json':
                data=src.read(name);out.writestr(name,data);manifest[name]=hashlib.sha256(data).hexdigest()
        out.writestr('source-manifest.json',json.dumps(manifest))
    with zipfile.ZipFile(target) as check:
        if check.testzip() is not None:raise ValueError('Offsite archive CRC error')
    return {'path':str(target),'sha256':digest(target),'cloud_upload_verified':False,'database_included':False}
if __name__=='__main__':
    r=create_backup();print(json.dumps({'backup':r,'restore':verify_restore(r['path'])}))
