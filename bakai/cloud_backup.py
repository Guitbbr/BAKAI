"""Bounded application-data recovery via Supabase's official Management API.

No Auth passwords, signing keys, service keys or worker leases are exported.
Restore validation uses a disposable PostgreSQL schema in a rolled-back transaction.
"""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import urllib.error
import urllib.request
import uuid
import zipfile
from datetime import datetime, timezone
from .core import ROOT, heartbeat, health

TABLES = ('bakai_users', 'bakai_clients', 'bakai_projects', 'bakai_automations',
          'bakai_workers', 'bakai_jobs', 'bakai_runs', 'bakai_approvals',
          'bakai_metrics', 'bakai_pilots')
MAX_BYTES = 16_000_000
DEFAULT_DESTINATION = Path('D:/Servidor/Backups/BAKAI/cloud')


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def load_config():
    path = ROOT / 'config/cloud-backup.json'
    if not path.exists():
        return None
    config = json.loads(path.read_text(encoding='utf-8-sig'))
    if config.get('enabled') is not True:
        return None
    if not re.fullmatch('[a-z]{20}', config.get('project_ref', '')):
        raise ValueError('Invalid backup project')
    if set(config) - {'enabled', 'project_ref', 'destination'}:
        raise ValueError('Unexpected backup configuration')
    destination = Path(config.get('destination', DEFAULT_DESTINATION))
    if not destination.is_absolute():
        raise ValueError('Absolute backup destination required')
    return {**config, 'destination': destination}


def cli_credential():
    # Only the explicitly authorized Supabase CLI profile; no credential inventory.
    if os.name != 'nt':
        raise OSError('Supabase CLI Windows credential required')
    from ctypes import wintypes as w

    class Credential(ctypes.Structure):
        _fields_ = [('Flags', w.DWORD), ('Type', w.DWORD), ('TargetName', w.LPWSTR),
                    ('Comment', w.LPWSTR), ('LastWritten', w.FILETIME),
                    ('CredentialBlobSize', w.DWORD),
                    ('CredentialBlob', ctypes.POINTER(ctypes.c_byte)),
                    ('Persist', w.DWORD), ('AttributeCount', w.DWORD),
                    ('Attributes', ctypes.c_void_p), ('TargetAlias', w.LPWSTR),
                    ('UserName', w.LPWSTR)]
    handle = ctypes.POINTER(Credential)()
    native = ctypes.windll.advapi32
    native.CredReadW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD,
                                ctypes.POINTER(ctypes.POINTER(Credential))]
    native.CredFree.argtypes = [ctypes.c_void_p]
    if not native.CredReadW('Supabase CLI:supabase', 1, 0, ctypes.byref(handle)):
        raise OSError('Authorized Supabase CLI credential unavailable')
    try:
        return ctypes.string_at(handle.contents.CredentialBlob,
                                handle.contents.CredentialBlobSize).decode('utf-8')
    finally:
        native.CredFree(handle)


def query(project_ref, sql, read_only=False):
    request = urllib.request.Request(
        'https://api.supabase.com/v1/projects/' + project_ref + '/database/query',
        data=json.dumps({'query': sql, 'read_only': read_only}).encode('utf-8'),
        headers={'Authorization': 'Bearer ' + cli_credential(),
                 'Content-Type': 'application/json', 'User-Agent': 'BAKAI-Backup/6.0'},
        method='POST')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            raise ValueError('Backup redirect rejected')
    with urllib.request.build_opener(NoRedirect).open(request, timeout=60) as response:
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError('Backup budget exceeded; use reviewed pg_dump procedure')
        return json.loads(raw)


def row_expression(table, schema='public'):
    key = 'worker_id' if table == 'bakai_workers' else 'job_id' if table == 'bakai_metrics' else 'id'
    value = "to_jsonb(t)-'lease'" if table == 'bakai_jobs' else 'to_jsonb(t)'
    return ("coalesce((select jsonb_agg(" + value + ' order by t.' + key + ') from '
            + schema + '.' + table + " t),'[]'::jsonb)")


def columns_expression(schema, table):
    return ("(select jsonb_agg(jsonb_build_object('name',column_name,'type',data_type,"
            "'nullable',is_nullable) order by ordinal_position) from information_schema.columns "
            "where table_schema='" + schema + "' and table_name='" + table + "')")


def export_snapshot(project_ref, execute=query):
    # One SELECT: table data, counts, hashes and columns share one MVCC snapshot.
    expressions = []
    for table in TABLES:
        rows = row_expression(table)
        expressions.extend(["'" + table + "'", "jsonb_build_object('rows'," + rows +
                            ",'count',jsonb_array_length(" + rows + "),'content_md5',md5((" +
                            rows + ")::text),'columns'," + columns_expression('public', table) + ')'])
    sql = ("select jsonb_build_object('tables',jsonb_build_object(" + ','.join(expressions) +
           "),'schema_tables',(select jsonb_agg(tablename order by tablename) from pg_tables "
           "where schemaname='public' and tablename like 'bakai_%'),"
           "'auth_user_count',(select count(*) from auth.users),"
           "'storage_object_count',(select count(*) from storage.objects)) as snapshot")
    snapshot = execute(project_ref, sql, read_only=True)[0]['snapshot']
    if set(snapshot['schema_tables']) != set(TABLES):
        raise ValueError('Application tables changed; review backup coverage')
    validate_snapshot(snapshot)
    return snapshot


def validate_snapshot(snapshot):
    if set(snapshot.get('tables', {})) != set(TABLES):
        raise ValueError('Incomplete application backup')
    for table, block in snapshot['tables'].items():
        if not isinstance(block.get('rows'), list) or len(block['rows']) != block.get('count'):
            raise ValueError('Backup counts differ')
        if not re.fullmatch('[a-f0-9]{32}', block.get('content_md5', '')):
            raise ValueError('Missing content fingerprint')
        if table == 'bakai_jobs' and any('lease' in row for row in block['rows']):
            raise ValueError('Worker leases must not be backed up')
    forbidden = {'access_token', 'refresh_token', 'service_role', 'service_key',
                 'worker_token', 'encrypted_password', 'password', 'oauth_token'}
    def inspect(value):
        if isinstance(value, dict):
            if any(str(key).lower() in forbidden for key in value):
                raise ValueError('Credential-like field rejected from application backup')
            for item in value.values():
                inspect(item)
        elif isinstance(value, list):
            for item in value:
                inspect(item)
        elif isinstance(value, str) and re.search(
                r'sbp_(?:oauth_|v0_)?[a-f0-9]{40}|sb_secret_[A-Za-z0-9_-]{20,}|'
                r'eyJ[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{20,}', value):
            raise ValueError('Credential-like value rejected from application backup')
    inspect(snapshot)


def literal(value):
    return "'" + json.dumps(value, ensure_ascii=True, separators=(',', ':')).replace("'", "''") + "'::jsonb"


def restore_sql(snapshot, migrations, schema):
    validate_snapshot(snapshot)
    if not re.fullmatch('bakai_restore_[a-f0-9]{24}', schema):
        raise ValueError('Disposable restore schema required')
    parts = ['BEGIN;', "SET LOCAL statement_timeout='45s';",
             'SET LOCAL standard_conforming_strings=on;', 'CREATE SCHEMA ' + schema + ';',
             'SET LOCAL search_path=' + schema + ',public,extensions;']
    for source in migrations:
        # Reviewed BAKAI migrations only; redirect public-qualified tables and
        # SECURITY DEFINER search_path into the disposable namespace.
        redirected = re.sub(r'\bpublic\.', schema + '.', source)
        redirected = re.sub(r'\bsearch_path\s*=\s*public\b', 'search_path=' + schema, redirected)
        # PUBLIC in GRANT/REVOKE is a role, not the production schema.
        parts.append(redirected)
    for table in TABLES:
        block = snapshot['tables'][table]
        parts.append('INSERT INTO ' + schema + '.' + table + ' SELECT * FROM jsonb_populate_recordset(NULL::'
                     + schema + '.' + table + ',' + literal(block['rows']) + ');')
        parts.append('DO $check$ BEGIN IF (SELECT count(*) FROM ' + schema + '.' + table + ') <> '
                     + str(block['count']) + " OR md5((" + row_expression(table, schema) +
                     ")::text) <> '" + block['content_md5'] + "' OR " + columns_expression(schema, table) +
                     ' IS DISTINCT FROM ' + literal(block['columns']) +
                     " THEN RAISE EXCEPTION 'Restore verification failed: " + table + "'; END IF; END $check$;")
    parts.append("DO $check$ BEGIN IF (SELECT count(*) FROM pg_tables WHERE schemaname='" + schema +
                 "' AND rowsecurity) <> 10 THEN RAISE EXCEPTION 'Restore RLS mismatch'; END IF; END $check$;")
    # The final statement guarantees no persistent destination or production writes.
    parts.append('ROLLBACK;')
    return '\n'.join(parts)


def restore_test(snapshot, migrations, project_ref, execute=query):
    schema = 'bakai_restore_' + uuid.uuid4().hex[:24]
    execute(project_ref, restore_sql(snapshot, migrations, schema), read_only=False)
    leftover = execute(project_ref, "select count(*) as count from pg_namespace where nspname='" + schema + "'",
                       read_only=True)[0]['count']
    if leftover:
        raise ValueError('Disposable schema unexpectedly persisted')
    return {'status': 'PASS', 'destination': 'isolated PostgreSQL schema; transaction rolled back',
            'counts': {t: snapshot['tables'][t]['count'] for t in TABLES},
            'columns_compared': True, 'content_hashes_compared': True, 'rls_tables': 10,
            'persistent_test_schema': False, 'production_overwritten': False,
            'auth_passwords_restored': False}


def prepare_recovery_sql(snapshot, migrations, admin_id):
    """Generate, never execute, a transaction for a NEW EMPTY project only."""
    validate_snapshot(snapshot)
    admin_id = str(uuid.UUID(admin_id))
    users = snapshot['tables']['bakai_users']['rows']
    if len(users) != 1 or users[0].get('role') != 'ADMIN':
        raise ValueError('Review Auth identity mapping for anything beyond one ADMIN')
    parts = ['BEGIN;', "SET LOCAL standard_conforming_strings=on; SET LOCAL search_path=public,extensions;",
        "DO $guard$ BEGIN IF EXISTS(SELECT 1 FROM pg_tables WHERE schemaname='public' AND tablename LIKE 'bakai_%') "
        "THEN RAISE EXCEPTION 'Recovery requires a NEW EMPTY application schema'; END IF; "
        "IF NOT EXISTS(SELECT 1 FROM auth.users WHERE id='"+admin_id+"') THEN RAISE EXCEPTION 'Create recovered ADMIN first'; "
        "END IF; END $guard$;"]
    parts.extend(migrations)
    for table in TABLES:
        rows = [{'id': admin_id, 'role': 'ADMIN'}] if table == 'bakai_users' else snapshot['tables'][table]['rows']
        parts.append('INSERT INTO public.'+table+' SELECT * FROM jsonb_populate_recordset(NULL::public.'+
                     table+','+literal(rows)+');')
        parts.append('DO $count$ BEGIN IF (SELECT count(*) FROM public.'+table+') <> '+
                     str(snapshot['tables'][table]['count'])+" THEN RAISE EXCEPTION 'Recovery count mismatch: "+
                     table+"'; END IF; END $count$;")
    parts.extend(["UPDATE public.bakai_jobs SET status='FAILED',completed_at=now(),"
                  "result='{\"error\":\"worker lost during recovery; operator review required\"}'::jsonb "
                  "WHERE status='RUNNING';",
                  "INSERT INTO public.bakai_runs(id,worker_id,status,result,finished_at) "
                  "SELECT id,worker_id,status,result,completed_at FROM public.bakai_jobs "
                  "WHERE result->>'error'='worker lost during recovery; operator review required' "
                  "ON CONFLICT(id) DO NOTHING;", 'COMMIT;'])
    return '\n'.join(parts)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def read_archive(path):
    path = Path(path)
    sidecar = path.with_suffix('.sha256')
    if not sidecar.exists() or sidecar.read_text(encoding='utf-8').split()[0] != sha256(path.read_bytes()):
        raise ValueError('Archive SHA-256 mismatch or missing sidecar')
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or any(Path(n).is_absolute() or '..' in Path(n).parts for n in names):
            raise ValueError('Unsafe backup archive')
        if sum(i.file_size for i in archive.infolist()) > MAX_BYTES:
            raise ValueError('Archive exceeds restore budget')
        manifest = json.loads(archive.read('manifest.json'))
        if set(names) != set(manifest) | {'manifest.json'}:
            raise ValueError('Unexpected archive entry')
        for name, expected in manifest.items():
            if sha256(archive.read(name)) != expected:
                raise ValueError('Backup checksum mismatch')
        snapshot = json.loads(archive.read('application.json'))
        validate_snapshot(snapshot)
        migrations = [archive.read(n).decode('utf-8-sig') for n in sorted(names)
                      if re.fullmatch(r'migrations/[0-9]+_[a-z_]+\.sql', n)]
        if len(migrations) != 3:
            raise ValueError('Review migration coverage before restore')
        metadata = json.loads(archive.read('metadata.json'))
        return snapshot, migrations, metadata


def create_archive(snapshot, config):
    destination = config['destination']
    destination.mkdir(parents=True, exist_ok=True)
    content = {'application.json': json.dumps(snapshot, ensure_ascii=True).encode('utf-8'),
               'metadata.json': json.dumps({'format': 1, 'created_at': utcnow(),
                   'project_ref': config['project_ref'], 'scope': 'application rows + migrations',
                   'excluded': 'Auth passwords/tokens/signing keys, API secrets, worker leases, file objects',
                   'auth_recovery': 'recreate ADMIN; map old application user id separately',
                   'retention_deletion': False}).encode('utf-8'),
               'safe-config.json': json.dumps({'project_ref': config['project_ref'],
                   'worker_id': 'BAKAI-WORKER-01', 'poll_seconds': 15,
                   'secrets': 'separately managed; rotate after disaster'}).encode('utf-8')}
    for path in sorted((ROOT / 'cloud/migrations').glob('*.sql')):
        content['migrations/' + path.name] = path.read_bytes()
    for name in ('CLOUD_RECOVERY.md', 'NEW_WORKER_RECOVERY.md'):
        path = ROOT / 'docs' / name
        if path.exists():
            content['docs/' + name] = path.read_bytes()
    content['manifest.json'] = json.dumps({n: sha256(raw) for n, raw in content.items()}).encode('utf-8')
    name = 'BAKAI_cloud_' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ') + '.zip'
    path = destination / name
    pending = path.with_suffix('.partial')
    with zipfile.ZipFile(pending, 'w', zipfile.ZIP_DEFLATED) as archive:
        for member, raw in content.items():
            archive.writestr(member, raw)
    pending.replace(path)
    digest = sha256(path.read_bytes())
    path.with_suffix('.sha256').write_text(digest + '  ' + path.name + '\n', encoding='utf-8')
    return path, digest


def backup_due(previous, now=None):
    now = now or datetime.now(timezone.utc)
    if not previous or not previous.get('last_success_at'):
        return True
    return (now - datetime.fromisoformat(previous['last_success_at'])).total_seconds() >= 86400


def selected_offsite(snapshot, archive):
    """Selected existing OneDrive destination; never upload real pilot/client rows."""
    settings = ROOT / 'config/local.json'
    target = json.loads(settings.read_text(encoding='utf-8-sig')).get('onedrive_backup') if settings.exists() else None
    if not target:
        return {'status': 'PENDING USER', 'cloud_upload_verified': False}
    folder = Path(target) / 'cloud'
    folder.mkdir(parents=True, exist_ok=True)
    tables = snapshot['tables']
    demo_only = (all(tables[t]['count'] == 0 for t in ('bakai_clients', 'bakai_projects',
                 'bakai_automations', 'bakai_pilots', 'bakai_approvals', 'bakai_metrics')) and
                 all(row.get('demo') is True for row in tables['bakai_jobs']['rows']) and
                 snapshot['storage_object_count'] == 0)
    name = archive.stem + ('_DEMO_only.zip' if demo_only else '_source_only.zip')
    copied = folder / name
    pending = copied.with_suffix('.partial')
    if demo_only:
        shutil.copyfile(archive, pending)
    else:
        with zipfile.ZipFile(archive) as source, zipfile.ZipFile(pending, 'w', zipfile.ZIP_DEFLATED) as dest:
            content = {n: source.read(n) for n in source.namelist()
                       if n.startswith(('migrations/', 'docs/')) or n == 'safe-config.json'}
            content['metadata.json'] = json.dumps({'application_data_included': False,
                'reason': 'Real/private data requires a separately authorized offsite policy'}).encode('utf-8')
            content['manifest.json'] = json.dumps({n:sha256(v) for n,v in content.items()}).encode('utf-8')
            for member, raw in content.items():
                dest.writestr(member, raw)
    pending.replace(copied)
    digest = sha256(copied.read_bytes())
    if demo_only and digest != sha256(archive.read_bytes()):
        raise ValueError('Offsite copy checksum mismatch')
    with zipfile.ZipFile(copied) as check:
        if check.testzip() is not None:
            raise ValueError('Offsite copy damaged')
    copied.with_suffix('.sha256').write_text(digest + '  ' + copied.name, encoding='utf-8')
    return {'status': 'LOCAL COPY VERIFIED', 'path': str(copied), 'sha256': digest,
            'application_data_included': demo_only, 'demo_only': demo_only,
            'cloud_upload_verified': False,
            'real_data_offsite': 'PENDING POLICY' if not demo_only else 'NOT PRESENT'}


def public_status(previous=None, now=None):
    previous = previous if previous is not None else health('cloud_backup')
    now = now or datetime.now(timezone.utc)
    if not previous:
        return {'status': 'STALE', 'last_success_at': None}
    last = previous.get('last_success_at')
    age = max(0, (now - datetime.fromisoformat(last)).total_seconds()) if last else None
    state = 'FAILED' if previous.get('last_attempt_status') == 'FAILED' else 'OK' if age is not None and age < 129600 else 'STALE'
    return {'status': state, 'last_success_at': last, 'age_seconds': age,
            'counts': previous.get('counts', {}), 'sha256': previous.get('sha256'),
            'last_attempt_at': previous.get('last_attempt_at'),
            'last_attempt_status': previous.get('last_attempt_status')}


def run_backup():
    config = load_config()
    if not config:
        raise ValueError('Cloud backup disabled')
    previous = health('cloud_backup') or {}
    attempted = utcnow()
    try:
        snapshot = export_snapshot(config['project_ref'])
        path, digest = create_archive(snapshot, config)
        exported, migrations, metadata = read_archive(path)
        restored = restore_test(exported, migrations, config['project_ref'])
        payload = {'last_success_at': utcnow(), 'last_attempt_at': attempted,
                   'last_attempt_status': 'PASS', 'path': str(path), 'sha256': digest,
                   'counts': restored['counts'], 'restore_test': restored,
                   'auth_user_count': snapshot['auth_user_count'],
                   'storage_object_count': snapshot['storage_object_count']}
        # A OneDrive outage must not invalidate a successful primary export/restore.
        try:
            payload['offsite'] = selected_offsite(snapshot, path)
        except Exception as error:
            payload['offsite'] = {'status': 'FAILED', 'error_type': type(error).__name__,
                                 'cloud_upload_verified': False}
        heartbeat('cloud_backup', payload)
        path.with_suffix('.verified.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
        if payload['offsite'].get('demo_only'):
            Path(payload['offsite']['path']).with_suffix('.verified.json').write_text(
                json.dumps(payload, indent=2), encoding='utf-8')
        return payload
    except Exception as error:
        heartbeat('cloud_backup', {**previous, 'last_attempt_at': attempted,
                                  'last_attempt_status': 'FAILED', 'error_type': type(error).__name__})
        raise


def main():
    parser = argparse.ArgumentParser(description='BAKAI cloud backup and isolated restore validation')
    parser.add_argument('--verify', type=Path, help='Verify an existing archive without overwriting production')
    parser.add_argument('--prepare-recovery', type=Path, help='Generate SQL only for a new empty project')
    parser.add_argument('--admin-id', help='Recreated ADMIN UUID, never a password')
    parser.add_argument('--output', type=Path, help='Private output SQL path; contains application data')
    args = parser.parse_args()
    try:
        if args.prepare_recovery:
            if not args.admin_id or not args.output:
                raise ValueError('ADMIN UUID and private output path required')
            output = args.output.resolve()
            if output.is_relative_to(ROOT.resolve()) or output.exists():
                raise ValueError('Use a new private output file outside the repository')
            snapshot, migrations, metadata = read_archive(args.prepare_recovery)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(prepare_recovery_sql(snapshot, migrations, args.admin_id), encoding='utf-8')
            result = {'status': 'SQL PREPARED; NOT EXECUTED', 'path': str(output),
                      'target_requirement': 'new empty project with recreated ADMIN',
                      'contains_application_data': True}
        elif args.verify:
            snapshot, migrations, metadata = read_archive(args.verify)
            result = restore_test(snapshot, migrations, load_config()['project_ref'])
        else:
            result = run_backup()
        print(json.dumps(result))  # counts/checksums only; no rows or credentials
    except Exception as error:
        print(json.dumps({'status': 'FAILED', 'error_type': type(error).__name__}))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
