"""Value estimates belong to a run, never to a marketing promise."""
import math
from .core import connect
FIELDS=('estimated_manual_minutes','human_review_minutes','automation_supervision_minutes','estimated_hourly_cost','execution_cost','AI_cost')
def validate_baseline(baseline):
    if not isinstance(baseline,dict):raise ValueError('Value baseline must be an object')
    if baseline.get('evidence') not in ('ESTIMATED','MEASURED'):raise ValueError('Evidence must be ESTIMATED or MEASURED')
    result={'evidence':baseline['evidence'],'demo':baseline.get('demo') is True}
    for name in FIELDS:
        value=baseline.get(name)
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:raise ValueError('Invalid value field: '+name)
        result[name]=float(value)
    return result
def calculate(baseline,actual_seconds):
    values=validate_baseline(baseline)
    if not math.isfinite(actual_seconds) or actual_seconds<0:raise ValueError('Invalid execution duration')
    saved=values['estimated_manual_minutes']-values['human_review_minutes']-values['automation_supervision_minutes']
    gross=saved/60*values['estimated_hourly_cost']
    return {**values,'actual_automation_seconds':round(actual_seconds,4),'duration_evidence':'MEASURED','time_saved_minutes':round(saved,4),
            'estimated_value_saved':round(gross,4),'total_cost':round(values['execution_cost']+values['AI_cost'],4),
            'net_value':round(gross-values['execution_cost']-values['AI_cost'],4),'currency':'BRL',
            'note':'Economic estimate, not revenue. Execution duration is not automatically supervision time.'}
class SQLiteMetricsRepository:
    def put(self,job_id,values):
        import json
        with connect() as db:db.execute('INSERT OR REPLACE INTO metrics VALUES(?,?)',(job_id,json.dumps(values)))
    def get(self,job_id):
        import json
        with connect() as db:r=db.execute('SELECT payload FROM metrics WHERE job_id=?',(job_id,)).fetchone()
        return json.loads(r[0]) if r else None
    def summary(self):
        import json
        with connect() as db:rows=[json.loads(r[0]) for r in db.execute("SELECT m.payload FROM metrics m JOIN jobs j ON j.id=m.job_id WHERE j.status='SUCCEEDED'")]
        def total(group):return {'runs':len(group),'time_saved_minutes':round(sum(v['time_saved_minutes'] for v in group),2),
            'estimated_value_saved':round(sum(v['estimated_value_saved'] for v in group),2),'cost':round(sum(v['total_cost'] for v in group),2),'net_value':round(sum(v['net_value'] for v in group),2)}
        return {'real':total([v for v in rows if not v.get('demo')]),'demo':total([v for v in rows if v.get('demo')]),'baseline_runs':len(rows),
                'business':{'revenue_brl':0,'paying_customers':0,'active_pilots':0,'candidate_pilots':1,'first_revenue_target_brl':1000}}
