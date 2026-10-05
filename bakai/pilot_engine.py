"""Private local discovery and evidence. Validation requires human confirmation."""
import base64,hashlib,json,time,uuid
from .core import connect,LocalStorage
STATES=('DISCOVERY','DATA_RECEIVED','TESTING','REVIEW','VALIDATED','REJECTED')
QUESTIONS=[line.split('. ',1)[1] for line in (__import__('bakai.core',fromlist=['ROOT']).ROOT/'working-sp/PILOT_INTERVIEW.md').read_text(encoding='utf-8').splitlines() if line.split('. ',1)[0].isdigit()][:10]
class PilotEngine:
    def db(self):
        d=connect();d.execute('CREATE TABLE IF NOT EXISTS pilots(id TEXT PRIMARY KEY,payload TEXT)');d.commit();return d
    def save(self,p):
        with self.db() as d:d.execute('INSERT OR REPLACE INTO pilots VALUES(?,?)',(p['id'],json.dumps(p)))
        return p
    def list(self):
        with self.db() as d:return [json.loads(r[0]) for r in d.execute('SELECT payload FROM pilots ORDER BY rowid DESC')]
    def get(self,ident):
        with self.db() as d:r=d.execute('SELECT payload FROM pilots WHERE id=?',(ident,)).fetchone()
        if not r:raise ValueError('Pilot missing')
        return json.loads(r[0])
    def discover(self,p):
        answers=p.get('answers')
        if not isinstance(answers,list) or len(answers)!=10 or any(not isinstance(a,str) or len(a)>3000 for a in answers):raise ValueError('Ten bounded answers required')
        client=p.get('client','');process=p.get('process_name','')
        if not isinstance(client,str) or not isinstance(process,str) or not client.strip() or not process.strip() or len(client)>200 or len(process)>300:raise ValueError('Client/process required')
        return self.save({'id':uuid.uuid4().hex,'client':client,'process_name':process,'status':'DISCOVERY','demo':p.get('demo') is True,'answers':answers,'created_at':time.time(),'notes':'Discovery is not an active or validated pilot'})
    def analyze(self,ident,p):
        pilot=self.get(ident)
        if pilot['status'] not in ('DISCOVERY','DATA_RECEIVED','REVIEW'):raise ValueError('Pilot state rejected')
        if p.get('authorized_anonymized') is not True:raise ValueError('Authorized anonymized copy required')
        filename=p.get('filename','')
        if not filename.lower().endswith('.csv'):raise ValueError('CSV required')
        data=base64.b64decode(p['content'],validate=True)
        from .value import validate_baseline,calculate
        baseline=validate_baseline(p['baseline']);baseline['demo']=pilot['demo']
        key=LocalStorage().put(data);pilot.update(status='DATA_RECEIVED',sample={'key':key,'hash':hashlib.sha256(data).hexdigest(),'type':'csv','size':len(data),'received_at':time.time()});self.save(pilot)
        pilot['status']='TESTING';self.save(pilot);start=time.perf_counter()
        try:
            from .templates import inspect_template
            report=inspect_template(data,p.get('template',{}));duration=time.perf_counter()-start
            pilot.update(status='REVIEW',report=report,value=calculate(baseline,duration),manual_minutes_before=baseline['estimated_manual_minutes'],automation_seconds=duration,review_minutes=baseline['human_review_minutes'],problems_found=report['findings_total'],false_positives=None)
        except Exception:
            pilot.update(status='DATA_RECEIVED',notes='Analysis rejected; revise rules or sample');self.save(pilot);raise
        return self.save(pilot)
    def review(self,ident,p):
        pilot=self.get(ident)
        if pilot['status']!='REVIEW':raise ValueError('Analysis required')
        n=p.get('false_positives');confirmed=p.get('confirmed_findings')
        if any(isinstance(v,bool) or not isinstance(v,int) or v<0 for v in (n,confirmed)) or n+confirmed!=pilot['problems_found']:raise ValueError('Every finding must be reviewed')
        if p.get('human_confirmed') is not True:raise ValueError('Human confirmation required')
        notes=p.get('notes','')
        if not isinstance(notes,str) or not notes.strip() or len(notes)>5000:raise ValueError('Review notes required')
        accepted=p.get('accepted') is True
        if accepted and pilot['value']['time_saved_minutes']<=0:raise ValueError('Positive net time required for validation')
        return self.save({**pilot,'status':'VALIDATED' if accepted else 'REJECTED','false_positives':n,'confirmed_findings':confirmed,'notes':notes,'human_confirmed':True})
    def case(self,ident):
        p=self.get(ident)
        if p['status']!='VALIDATED' or p['demo']:raise ValueError('Real validated pilot required')
        v=p['value']
        return f"# Caso BAKAI — rascunho privado, aprovação do cliente pendente\n\nProblema: {p['process_name']}\n\nProcesso anterior: {p['manual_minutes_before']} minutos por ciclo, evidência {v['evidence']}.\n\nAutomação BAKAI: inspeção declarativa de cópia anonimizada; relatório revisado por humano.\n\nResultado: {p['confirmed_findings']} achados confirmados; {p['false_positives']} falsos positivos.\n\nTempo economizado: {v['time_saved_minutes']} minutos líquidos por ciclo.\n\nValor estimado: R$ {v['net_value']:.2f}; não é receita.\n\nLimitações: {p['notes']}. Um ciclo não comprova ganho recorrente.\n\nPróximos passos: repetir três ciclos e decidir contratação.\n"
def pricing(p):
    import math
    names=('implementation_hours','hourly_delivery_cost','risk_reserve','recurring_cost','support_hours','client_monthly_value')
    if any(isinstance(p.get(k),bool) or not isinstance(p.get(k),(float,int)) or not math.isfinite(p[k]) or p[k]<0 for k in names):raise ValueError('Invalid pricing inputs')
    cost=p['implementation_hours']*p['hourly_delivery_cost']+p['risk_reserve'];care=p['recurring_cost']+p['support_hours']*p['hourly_delivery_cost']
    return {'internal_only':True,'implementation_cost_floor':round(cost,2),'monthly_cost_floor':round(care,2),'client_monthly_value_estimated':p['client_monthly_value'],'warning':'Cost floors are not sale prices; validate value, margin, scope and willingness to pay'}
