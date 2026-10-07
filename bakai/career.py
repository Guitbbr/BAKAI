"""Local career preparation and tracking. Never logs in or submits applications."""
import argparse
import hashlib
import html
import ipaddress
import json
import re
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta, date
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from . import core

STATUSES = ('DISCOVERED', 'VERIFIED_OPEN', 'UNCERTAIN', 'CLOSED', 'DUPLICATE')
QUEUES = ('APPLY_FIRST', 'APPLY_LATER', 'RESERVE', 'FUTURE', 'REJECTED')
EVIDENCE = ('KNOWN', 'LEARNING', 'PROJECT_EVIDENCE', 'NOT_PROVEN')
OUTCOMES = ('Applied', 'Rejected', 'Interview', 'Technical Interview', 'Offer', 'Withdrawn')
LANGUAGES = ('PT_BR', 'EN_NL')
MAX_AGE = timedelta(days=7)

def stamp():
    return datetime.now(timezone.utc).isoformat()

def packed(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)

def checksum(value):
    return hashlib.sha256(packed(value).encode()).hexdigest()

def canonical_url(value):
    if not isinstance(value, str) or len(value) > 2000:
        raise ValueError('URL inválida')
    p = urlsplit(value)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.port not in (None, 443):
        raise ValueError('Use link público HTTPS sem credenciais')
    host = p.hostname.lower()
    if host == 'localhost' or '.' not in host or host.endswith(('.local', '.internal')):
        raise ValueError('Link público necessário')
    try:
        if not ipaddress.ip_address(host).is_global:
            raise ValueError('IP privado rejeitado')
    except ValueError:
        if re.fullmatch(r'[\d.]+', host) or ':' in host:
            raise ValueError('Endereço IP rejeitado')
    query = [(k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith('utm_') and k.lower() not in ('trk', 'jobboardsource', 'source', 'ref')]
    return urlunsplit(('https', host, p.path.rstrip('/') or '/', urlencode(sorted(query)), ''))

def validate_profile(p):
    if not isinstance(p, dict) or not p.get('name') or len(packed(p)) > 250000:
        raise ValueError('Perfil estruturado necessário')
    for item in p.get('skills', []):
        if not item.get('name') or item.get('evidence') not in EVIDENCE:
            raise ValueError('Skill precisa de nome e evidência')
        if not item.get('source'):
            raise ValueError('Skill sem fonte')
    for group in ('experiences', 'education', 'projects', 'languages'):
        for item in p.get(group, []):
            if not item.get('source') or not isinstance(item.get('pt'), str) or not isinstance(item.get('en'), str):
                raise ValueError('Fato precisa de fonte e versões PT/EN')
    return p

class CareerEngine:
    def __init__(self, database=None, output=None):
        self.database = Path(database or core.DATA / 'bakai.sqlite')
        self.output = Path(output or core.DATA / 'career')
        self.database.parent.mkdir(parents=True, exist_ok=True)
        self.output.mkdir(parents=True, exist_ok=True)
        with self.db() as d:
            d.executescript('''CREATE TABLE IF NOT EXISTS career_profiles(version INTEGER PRIMARY KEY, payload TEXT NOT NULL, created_at TEXT NOT NULL, changelog TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS career_jobs(id TEXT PRIMARY KEY, canonical TEXT UNIQUE NOT NULL, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS career_applications(job_id TEXT PRIMARY KEY, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS career_events(id TEXT PRIMARY KEY, job_id TEXT, kind TEXT, at TEXT, payload TEXT);
                CREATE TABLE IF NOT EXISTS career_imports(sha256 TEXT PRIMARY KEY, payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS career_assets(sha256 TEXT PRIMARY KEY, content BLOB NOT NULL);''')

    def db(self):
        d = sqlite3.connect(self.database, timeout=10, factory=core.ManagedConnection)
        d.row_factory = sqlite3.Row
        d.execute('PRAGMA journal_mode=WAL')
        return d

    def save_profile(self, p, changelog, human_reviewed=False):
        p = json.loads(packed(validate_profile(p)))
        if not changelog.strip():
            raise ValueError('Changelog necessário')
        p['reviewed'] = human_reviewed is True
        p['updated_at'] = stamp()
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            version = d.execute('SELECT coalesce(max(version),0)+1 FROM career_profiles').fetchone()[0]
            p['version'] = version
            d.execute('INSERT INTO career_profiles VALUES(?,?,?,?)', (version, packed(p), stamp(), changelog))
        return p

    def profile(self, version=None):
        with self.db() as d:
            row = d.execute('SELECT payload FROM career_profiles WHERE version=?', (version,)).fetchone() if version else d.execute('SELECT payload FROM career_profiles ORDER BY version DESC LIMIT 1').fetchone()
        if not row:
            raise ValueError('CV Master ainda não cadastrado')
        return json.loads(row[0])

    def register_import(self, info, content=None):
        if content is not None and (len(content)>10_000_000 or hashlib.sha256(content).hexdigest()!=info['sha256']):
            raise ValueError('Arquivo importado inválido')
        with self.db() as d:
            d.execute('INSERT OR IGNORE INTO career_imports VALUES(?,?)', (info['sha256'], packed(info)))
            if content is not None: d.execute('INSERT OR IGNORE INTO career_assets VALUES(?,?)', (info['sha256'], content))

    def restore_import(self, sha256, destination):
        path=Path(destination)
        with self.db() as d: row=d.execute('SELECT content FROM career_assets WHERE sha256=?',(sha256,)).fetchone()
        if not row or hashlib.sha256(row[0]).hexdigest()!=sha256: raise ValueError('Arquivo ausente ou checksum inválido')
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream: stream.write(row[0])
        return path

    def add_job(self, value):
        j = json.loads(packed(value))
        for key in ('company', 'title', 'country', 'location', 'source'):
            if not isinstance(j.get(key), str) or not j[key].strip() or len(j[key]) > 500:
                raise ValueError('Campo obrigatório: ' + key)
        url = canonical_url(j['official_url'])
        if not isinstance(j.get('requirements', []), list) or len(packed(j)) > 100000:
            raise ValueError('Requisitos inválidos')
        j.update(id=uuid.uuid4().hex, official_url=url, status='DISCOVERED', discovered_at=stamp(), verified_at=None,
                 queue=None, category=None, applied_at=None, application_status=None, cv_version=None, follow_up_date=None)
        key = checksum([j['company'].casefold().strip(), j['title'].casefold().strip(), j['country'].casefold().strip(), j['location'].casefold().strip()])
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            for row in d.execute('SELECT payload FROM career_jobs'):
                old = json.loads(row[0])
                if old['official_url'] == url or old.get('identity_key') == key:
                    return {'status': 'DUPLICATE', 'existing_id': old['id']}
            j['identity_key'] = key
            d.execute('INSERT INTO career_jobs VALUES(?,?,?)', (j['id'], url, packed(j)))
        return j

    def jobs(self):
        with self.db() as d:
            return [json.loads(r[0]) for r in d.execute('SELECT payload FROM career_jobs ORDER BY rowid DESC')]

    def ranked(self):
        order={'APLICAR_AGORA':0,'BOA_APOSTA':1,'STRETCH_CONTROLADA':2,'FUTURO':3,'DESCARTAR':4}
        eligible=[]
        for j in self.jobs():
            try:self.require_open(j)
            except ValueError:continue
            eligible.append(j)
        return sorted(eligible,key=lambda j:(order.get(j.get('category'),5),len(j.get('gaps',[])),j['discovered_at']))

    def get_job(self, ident):
        with self.db() as d:
            r = d.execute('SELECT payload FROM career_jobs WHERE id=?', (ident,)).fetchone()
        if not r:
            raise ValueError('Vaga não encontrada')
        return json.loads(r[0])

    def save_job(self, j):
        with self.db() as d:
            d.execute('UPDATE career_jobs SET payload=? WHERE id=?', (packed(j), j['id']))
        return j

    def verify(self, ident, status, evidence_url, note, method='human_public_page'):
        if status not in ('VERIFIED_OPEN', 'UNCERTAIN', 'CLOSED') or not note.strip() or method not in ('human_public_page', 'official_public_page', 'official_feed', 'test_fixture'):
            raise ValueError('Verificação com evidência necessária')
        j = self.get_job(ident)
        if canonical_url(evidence_url) != j['official_url']:
            raise ValueError('Evidência deve ser da mesma vaga')
        if method == 'test_fixture' and j.get('demo') is not True:
            raise ValueError('Fixture não verifica vaga real')
        j.update(status=status, verified_at=stamp(), verification={'url': canonical_url(evidence_url), 'note': note[:5000], 'method': method})
        if status != 'VERIFIED_OPEN':
            j['queue'] = 'REJECTED' if status == 'CLOSED' else None
        self.save_job(j)
        # Preparation/approval is invalidated after any new verification.
        with self.db() as d:
            r = d.execute('SELECT payload FROM career_applications WHERE job_id=?', (ident,)).fetchone()
            if r:
                a = json.loads(r[0]); a['approved'] = False
                d.execute('UPDATE career_applications SET payload=? WHERE job_id=?', (packed(a), ident))
        return j

    def require_open(self, j):
        if j['status'] != 'VERIFIED_OPEN' or not j.get('verified_at'):
            raise ValueError('Somente VERIFIED_OPEN entra na fila principal')
        age = datetime.now(timezone.utc) - datetime.fromisoformat(j['verified_at'])
        if age < timedelta(minutes=-5) or age > MAX_AGE:
            raise ValueError('Verificação vencida; abra o link e confira novamente')

    def classify(self, ident):
        j = self.get_job(ident); p = self.profile()
        known = {s['name'].casefold(): s for s in p['skills']}
        matched, gaps = [], []
        for req in j.get('requirements', []):
            s = known.get(str(req).casefold())
            if s and s['evidence'] == 'KNOWN':
                matched.append(req)
            else:
                gaps.append({'requirement': req, 'evidence': s['evidence'] if s else 'NOT_PROVEN'})
        seniority = j.get('seniority', 'UNKNOWN').upper()
        reasons = ['Experiência/formação: comparar descrição e CV; palavras-chave não comprovam experiência',
                   'Idioma: ' + j.get('language', 'UNKNOWN'), 'Localização: ' + j['location'], 'Modalidade: ' + j.get('work_mode', 'UNKNOWN')]
        category = 'BOA_APOSTA'
        if j['status'] == 'CLOSED': category = 'DESCARTAR'
        elif seniority in ('SENIOR', 'LEAD', 'HEAD', 'MANAGER'): category = 'FUTURO'; reasons.append('Senioridade acima da evidência atual')
        elif seniority == 'UNKNOWN' or not j.get('requirements_complete'): category = 'STRETCH_CONTROLADA'; reasons.append('Requisitos/senioridade incompletos')
        elif gaps: category = 'STRETCH_CONTROLADA'; reasons.append('Gaps explícitos, sem aumentar nível no CV')
        elif j.get('work_mode') in ('HYBRID', 'REMOTE') and j['country'] == 'BR': category = 'APLICAR_AGORA'
        if j.get('work_mode') == 'ONSITE':
            if category not in ('FUTURO', 'DESCARTAR'): category = 'STRETCH_CONTROLADA'
            reasons.append('Presencial exige decisão excepcional sobre aderência/deslocamento')
        if j['country'] != 'BR':
            reasons.append('Mobilidade/direito de trabalho a confirmar; sem presumir sponsorship')
        j.update(category=category, matched_skills=matched, gaps=gaps, analysis={'reasons': reasons, 'direction': 'Business + Process + Analytics + AI/Automation', 'hiring_probability': None, 'human_review_required': True})
        return self.save_job(j)

    def enqueue(self, ident, queue):
        if queue not in QUEUES: raise ValueError('Fila inválida')
        j = self.classify(ident)
        if queue != 'REJECTED': self.require_open(j)
        if queue in ('APPLY_FIRST', 'APPLY_LATER') and j['category'] in ('FUTURO', 'DESCARTAR'):
            raise ValueError('Senioridade inadequada não entra na fila principal')
        j['queue'] = queue
        return self.save_job(j)

    def cv(self, language, version=None, selected_skills=None, required_claims=None):
        if language not in LANGUAGES: raise ValueError('Selecione PT_BR ou EN_NL')
        p = self.profile(version); skills = {s['name']: s for s in p['skills']}
        chosen = list(skills) if selected_skills is None else selected_skills
        if any(s not in skills for s in chosen): raise ValueError('Skill inventada rejeitada')
        for s in required_claims or []:
            if s not in skills or skills[s]['evidence'] != 'KNOWN': raise ValueError('Não alegar domínio não comprovado')
        en = language == 'EN_NL'; field = 'en' if en else 'pt'
        lines = [p['name'], 'DRAFT — HUMAN REVIEW REQUIRED' if not p.get('reviewed') else 'Human reviewed profile', p.get('headline', {}).get(field, ''), p.get('summary', {}).get(field, '')]
        for key in ('email', 'phone', 'linkedin', 'city'):
            if p.get('contact', {}).get(key): lines.append(p['contact'][key])
        for group, pt, english in [('experiences', 'EXPERIÊNCIA', 'EXPERIENCE'), ('education', 'FORMAÇÃO', 'EDUCATION'), ('projects', 'PROJETOS PESSOAIS/ACADÊMICOS', 'PERSONAL/ACADEMIC PROJECTS'), ('languages', 'IDIOMAS', 'LANGUAGES')]:
            lines.append('\n' + (english if en else pt))
            lines.extend(item[field] for item in p.get(group, []))
        lines.append('\nSKILLS')
        for name in chosen:
            s = skills[name]
            if s['evidence'] == 'NOT_PROVEN': continue
            lines.append(f"{name}: {s['level']} — {s['evidence']}")
        lines.append('\nCV v' + str(p['version']) + ' | ' + p['updated_at'])
        return '\n'.join(lines)

    def masters(self):
        p = self.profile()
        folder = self.output / 'cv_master' / ('v' + str(p['version']))
        folder.mkdir(parents=True, exist_ok=True)
        for language in LANGUAGES:
            text = self.cv(language)
            (folder / ('MASTER_' + language + '.txt')).write_text(text, encoding='utf-8')
            (folder / ('MASTER_' + language + '.html')).write_text(page('CV Master ' + language, '<pre>' + html.escape(text) + '</pre>'), encoding='utf-8')
        (folder / 'profile.json').write_text(packed(p), encoding='utf-8')
        return folder

    def prepare(self, ident, language, selected_skills=None, required_claims=None):
        j = self.get_job(ident); self.require_open(j)
        if j.get('queue') not in ('APPLY_FIRST', 'APPLY_LATER', 'RESERVE'):
            raise ValueError('Escolha fila antes de preparar')
        p = self.profile(); text = self.cv(language, selected_skills=selected_skills, required_claims=required_claims)
        packet = {'job_id': ident, 'company': j['company'], 'title': j['title'], 'official_url': j['official_url'], 'language': language, 'profile_version': p['version'], 'profile_sha256': checksum(p), 'job_sha256': checksum(j), 'prepared_at': stamp(), 'demo': j.get('demo', False), 'cv_text': text, 'why_apply': j.get('analysis', {}), 'keywords': j.get('requirements', []), 'gaps': j.get('gaps', []), 'suggested_changes': ['Priorizar experiências verdadeiras ligadas à vaga; revisão humana necessária'], 'defensible': j.get('matched_skills', []), 'do_not_claim': [s['name'] for s in p['skills'] if s['evidence'] != 'KNOWN'], 'checklist': ['Reabrir link oficial e confirmar disponibilidade', 'Revisar cargo, país e modalidade', 'Revisar perfil, datas e contato', 'Não alegar gaps como domínio', 'Aprovar este pacote', 'Enviar manualmente no site', 'Registrar envio e follow-up']}
        a = {'job_id': ident, 'packet': packet, 'packet_sha256': checksum(packet), 'approved': False, 'status': 'PREPARED', 'cv_version': p['version'], 'follow_up_date': None, 'applied_at': None, 'history': []}
        with self.db() as d:
            old = d.execute('SELECT payload FROM career_applications WHERE job_id=?', (ident,)).fetchone()
            if old and json.loads(old[0]).get('applied_at'): raise ValueError('Candidatura já registrada; não duplicar')
            d.execute('INSERT OR REPLACE INTO career_applications VALUES(?,?)', (ident, packed(a)))
        folder = self.output / 'applications' / ident; folder.mkdir(parents=True, exist_ok=True)
        (folder / 'packet.json').write_text(packed(packet), encoding='utf-8')
        (folder / 'CV.txt').write_text(text, encoding='utf-8')
        body = '<p>PREPARED — não enviado; revisão e aprovação humanas obrigatórias.</p><p><a rel="noreferrer" href="' + html.escape(j['official_url'], quote=True) + '">Abrir vaga oficial</a></p><pre>' + html.escape(json.dumps(packet, ensure_ascii=False, indent=2)) + '</pre>'
        (folder / 'packet.html').write_text(page('Pacote de candidatura', body), encoding='utf-8')
        return a

    def application(self, ident):
        with self.db() as d: r = d.execute('SELECT payload FROM career_applications WHERE job_id=?', (ident,)).fetchone()
        if not r: raise ValueError('Prepare o pacote primeiro')
        return json.loads(r[0])

    def check_packet_files(self, a):
        folder=self.output/'applications'/a['job_id']
        if checksum(a['packet'])!=a['packet_sha256']:
            raise ValueError('Pacote alterado')
        try:
            disk=json.loads((folder/'packet.json').read_text(encoding='utf-8'))
            cv=(folder/'CV.txt').read_text(encoding='utf-8')
        except (OSError,json.JSONDecodeError):raise ValueError('Regenere arquivos do pacote')
        if checksum(disk)!=a['packet_sha256'] or cv!=a['packet']['cv_text']:
            raise ValueError('Arquivo mudou; prepare novamente a partir do perfil')

    def approve(self, ident, human_approval=False, note=''):
        if human_approval is not True or not note.strip(): raise ValueError('Aprovação humana explícita obrigatória')
        j = self.get_job(ident); self.require_open(j); p = self.profile(); a = self.application(ident)
        self.check_packet_files(a)
        if not p.get('reviewed'): raise ValueError('CV Master ainda precisa de revisão humana')
        if a['packet']['profile_sha256'] != checksum(p) or a['packet']['job_sha256'] != checksum(j): raise ValueError('Perfil/vaga mudou; prepare e revise novamente')
        a.update(approved=True, approved_at=stamp(), approval_note=note[:2000], status='APPROVED')
        with self.db() as d: d.execute('UPDATE career_applications SET payload=? WHERE job_id=?', (packed(a), ident))
        return a

    def track(self, ident, outcome, human_confirmed=False, note='', follow_up_date=None):
        if outcome not in OUTCOMES or human_confirmed is not True or not note.strip(): raise ValueError('Registro humano e resultado válidos necessários')
        if follow_up_date: date.fromisoformat(follow_up_date)
        a = self.application(ident); j = self.get_job(ident)
        if outcome == 'Applied':
            self.check_packet_files(a)
            self.require_open(j)
            if not a['approved'] or a['applied_at']: raise ValueError('Aprovação ausente ou candidatura duplicada')
            if a['packet']['profile_sha256'] != checksum(self.profile()) or a['packet']['job_sha256'] != checksum(j): raise ValueError('Pacote mudou; revisar')
            if datetime.now(timezone.utc) - datetime.fromisoformat(a['approved_at']) > timedelta(hours=24): raise ValueError('Aprovação expirada; reconfirmar')
            a['applied_at'] = stamp()
        elif not a['applied_at']: raise ValueError('Não houve envio registrado')
        event = {'outcome': outcome, 'note': note[:5000], 'at': stamp()}
        a['history'].append(event); a.update(status=outcome, follow_up_date=follow_up_date)
        j.update(applied_at=a['applied_at'], application_status=outcome, cv_version=a['cv_version'], follow_up_date=follow_up_date)
        with self.db() as d:
            d.execute('BEGIN IMMEDIATE')
            d.execute('UPDATE career_applications SET payload=? WHERE job_id=?', (packed(a), ident))
            d.execute('UPDATE career_jobs SET payload=? WHERE id=?', (packed(j), ident))
            d.execute('INSERT INTO career_events VALUES(?,?,?,?,?)', (uuid.uuid4().hex, ident, outcome, stamp(), packed(event)))
        return a

    def brief(self):
        jobs = [j for j in self.jobs() if not j.get('demo')]
        fresh = []
        for j in jobs:
            try: self.require_open(j); fresh.append(j)
            except ValueError: pass
        active = [j for j in jobs if j.get('application_status') not in ('Rejected', 'Withdrawn', 'Offer')]
        gaps = sorted({g['requirement'] for j in fresh for g in j.get('gaps', [])})
        return {'generated_at': stamp(), 'new_jobs': sum(j['discovered_at'][:10] == stamp()[:10] for j in jobs), 'verified_open': len(fresh), 'apply_first': sum(j['queue'] == 'APPLY_FIRST' for j in fresh), 'apply_later': sum(j['queue'] == 'APPLY_LATER' for j in fresh), 'closed_removed': sum(j['status'] == 'CLOSED' for j in jobs), 'applications': sum(bool(j['applied_at']) for j in jobs), 'follow_ups': sum(bool(j.get('follow_up_date')) and j['follow_up_date'] <= date.today().isoformat() for j in active), 'skill_signal': gaps, 'feedback_note': 'Resultados são registros; rejeições não demonstram causa. Gaps são hipóteses para investigar.'}

    def dashboard(self):
        self.masters(); brief = self.brief(); p = self.profile()
        cards = '<p>CV MASTER: v' + str(p['version']) + (' — REVISADO' if p.get('reviewed') else ' — REVISÃO PENDENTE') + '</p>'
        cards += '<pre>' + html.escape(json.dumps(brief, ensure_ascii=False, indent=2)) + '</pre>'
        cards += '<p><a href="cv_master/v' + str(p['version']) + '/MASTER_PT_BR.html">CV PT-BR</a> · <a href="cv_master/v' + str(p['version']) + '/MASTER_EN_NL.html">CV EN para Holanda</a> · <a href="README_GUI.html">Como usar</a></p>'
        rows = []
        rank={j['id']:i+1 for i,j in enumerate(self.ranked())}
        for j in sorted(self.jobs(),key=lambda j:(rank.get(j['id'],100000),j['discovered_at'])):
            eligible=j['id'] in rank
            shown={**j,'queue':j['queue'] if eligible or j['queue']=='REJECTED' else 'REVERIFY_REQUIRED','status':j['status'] if eligible or j['status']!='VERIFIED_OPEN' else 'UNCERTAIN — verificação vencida'}
            rows.append('<tr>' + ''.join('<td>' + html.escape(str(shown.get(k) or '—')) + '</td>' for k in ('company', 'title', 'status', 'category', 'queue', 'application_status')) + '<td><a rel="noreferrer" href="' + html.escape(j['official_url'], quote=True) + '">Vaga oficial</a></td><td><code>' + j['id'] + '</code></td></tr>')
        cards += '<h2>Application Queue e vagas</h2><p>Somente VERIFIED_OPEN com verificação recente pode entrar na fila. Esta página é uma fotografia; use o menu para atualizar.</p><table><tr><th>Empresa</th><th>Vaga</th><th>Status</th><th>Categoria</th><th>Fila</th><th>Candidatura</th><th>Link</th><th>ID</th></tr>' + ''.join(rows) + '</table>'
        (self.output / 'dashboard.html').write_text(page('BAKAI Career Engine', cards), encoding='utf-8')
        (self.output / 'daily_brief.json').write_text(packed(brief), encoding='utf-8')
        return brief

def page(title, body):
    return '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src \'self\'; base-uri \'none\'"><title>' + html.escape(title) + '</title><style>body{font:17px/1.6 Segoe UI,Arial;margin:32px;background:#f4f6f8;color:#15212b}main{max-width:1200px;margin:auto}a{color:#005d85}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:white;padding:20px}table{border-collapse:collapse;width:100%;background:white}td,th{border:1px solid #ccd5df;padding:9px;text-align:left;overflow-wrap:anywhere}code{font-size:12px}h1{font-size:32px}</style><main><h1>' + html.escape(title) + '</h1>' + body + '</main></html>'

def menu(e):
    while True:
        print('\nBAKAI Career Engine — local, não envia candidaturas\n1 Atualizar dashboard\n2 Adicionar vaga por JSON\n3 Verificar vaga\n4 Classificar e colocar na fila\n5 Preparar pacote\n6 Revisar CV Master\n7 Aprovar pacote\n8 Marcar envio/resultado\n9 Atualizar perfil por JSON\n0 Sair')
        choice = input('Número: ').strip()
        try:
            if choice == '0': return
            if choice == '1': e.dashboard(); print('Dashboard atualizado em data/career/dashboard.html'); continue
            if choice == '2': print('ID:', e.add_job(json.loads(Path(input('Arquivo JSON da vaga: ')).read_text(encoding='utf-8-sig'))).get('id')); continue
            if choice == '6':
                p=e.profile(); print('Abra CV Master, confira dados/datas/skills. Nada será enviado.')
                if input('Você revisou e confirma os dados? Digite SIM: ') == 'SIM': e.save_profile(p, 'Perfil confirmado por usuário no menu local', True)
                e.dashboard(); continue
            if choice == '9':
                p=json.loads(Path(input('Perfil JSON revisado: ')).read_text(encoding='utf-8-sig'));e.save_profile(p,input('O que mudou: '));e.dashboard();continue
            ident = input('ID da vaga: ').strip()
            if choice == '3':
                j=e.get_job(ident); print(j['official_url']);e.verify(ident,input('VERIFIED_OPEN / UNCERTAIN / CLOSED: ').strip(),j['official_url'],input('Evidência da página que você abriu agora: '))
            elif choice == '4': print(e.enqueue(ident,input('APPLY_FIRST / APPLY_LATER / RESERVE / FUTURE / REJECTED: ').strip())['category'])
            elif choice == '5': e.prepare(ident,input('PT_BR / EN_NL: ').strip()); print('Pacote em data/career/applications/' + ident)
            elif choice == '7': e.approve(ident,input('Revisou este pacote e aprova? Digite SIM: ')=='SIM',input('Nota da revisão: '))
            elif choice == '8': e.track(ident,input('Applied / Rejected / Interview / Technical Interview / Offer / Withdrawn: ').strip(),input('Resultado ocorreu e você confirma? Digite SIM: ')=='SIM',input('Evidência/nota sem senha: '),input('Follow-up AAAA-MM-DD ou vazio: ').strip() or None)
            else: print('Escolha inválida')
            e.dashboard()
        except (ValueError, KeyError, OSError, json.JSONDecodeError): print('Ação rejeitada. Confira dados, revisão, aprovação e verificação da vaga; nenhum envio ocorreu.')

def main():
    p=argparse.ArgumentParser(description='Local preparation only; no submission');p.add_argument('action',choices=('menu','dashboard','brief'));args=p.parse_args();e=CareerEngine()
    if args.action=='menu':menu(e)
    elif args.action=='dashboard':e.dashboard();print('Dashboard local atualizado')
    else:print(packed(e.brief()))

if __name__ == '__main__': main()
