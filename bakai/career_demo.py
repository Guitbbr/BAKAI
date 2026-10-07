"""Reproducible isolated fixture, never a real application or human approval."""
from .career import CareerEngine, packed
from . import core

def run():
    folder=core.DATA/'career'/'demo'
    e=CareerEngine(folder/'fixture.sqlite',folder)
    p={'name':'Fictional Test Person','headline':{'pt':'Operações','en':'Operations'},'summary':{'pt':'Somente teste fictício','en':'Fictional fixture only'},'skills':[{'name':'Excel','level':'intermediate','evidence':'KNOWN','source':'test fixture'},{'name':'SQL','level':'basic','evidence':'LEARNING','source':'test fixture'}],'experiences':[],'education':[],'projects':[],'languages':[]}
    try:e.profile()
    except ValueError:e.save_profile(p,'Fictional fixture, not real user approval',True)
    value={'company':'FICTIONAL DEMO','title':'Operations Analyst Jr','country':'BR','location':'São Paulo','work_mode':'HYBRID','source':'TEST_FIXTURE','official_url':'https://example.com/jobs/fixture','requirements':['Excel'],'requirements_complete':True,'seniority':'JUNIOR','demo':True}
    j=e.add_job(value);ident=j.get('id') or j['existing_id'];j=e.get_job(ident)
    if not j.get('applied_at'):
        e.verify(ident,'VERIFIED_OPEN',value['official_url'],'Synthetic open-page fixture, not internet verification','test_fixture')
        e.classify(ident);e.enqueue(ident,'APPLY_FIRST');e.prepare(ident,'PT_BR')
        blocked=False
        try:e.approve(ident,False,'No human approval')
        except ValueError:blocked=True
        assert blocked
        e.approve(ident,True,'Synthetic human-approval fixture only; not approval by Guilherme')
        e.track(ident,'Applied',True,'SIMULATED manual application; no network request or real submission','2030-01-01')
    e.dashboard()
    report={'scope':'ISOLATED FICTIONAL DEMO ONLY','flow':'CV -> discovery -> fixture verification -> analysis -> ranking -> queue -> package -> gate rejects missing approval -> simulated approval -> simulated tracking','job_id':ident,'network_submission':False,'real_application':False,'real_human_approval':False,'status':'PASS','database':str(e.database)}
    (folder/'demo_report.json').write_text(packed(report),encoding='utf-8')
    print(packed(report))

if __name__=='__main__':run()
