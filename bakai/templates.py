"""Reusable declarative data quality rules; never execute expressions."""
from .datacheck import DataCheck,Findings
def inspect_template(data,template,suffix='.csv'):
    allowed={'required_columns','unique_columns','date_columns','numeric_columns','allowed_values','max_rows','rules'}
    if not isinstance(template,dict) or set(template)-allowed:raise ValueError('Unknown template option')
    lists={k:template.get(k,[]) for k in ('required_columns','unique_columns','date_columns','numeric_columns')}
    if any(not isinstance(v,list) or any(not isinstance(x,str) for x in v) for v in lists.values()):raise ValueError('Columns must be names')
    maximum=template.get('max_rows',50000)
    if isinstance(maximum,bool) or not isinstance(maximum,int) or not 1<=maximum<=50000:raise ValueError('Invalid row limit')
    if template.get('rules') not in (None,[],['nonempty']):raise ValueError('Only declarative supported rules')
    allowed_values=template.get('allowed_values',{})
    if not isinstance(allowed_values,dict) or any(not isinstance(v,list) or any(not isinstance(x,str) for x in v) for v in allowed_values.values()):raise ValueError('Invalid allowed values')
    parser=DataCheck.parsers.get(suffix)
    if not parser:raise ValueError('Unsupported format')
    parsed=parser.parse(data)
    if len(parsed.rows)>maximum:raise ValueError('Template row limit')
    configured=set(sum(lists.values(),[]))|set(allowed_values)
    if configured-set(parsed.headers):raise ValueError('Template column missing')
    schema={**{x:'date' for x in lists['date_columns']},**{x:'number' for x in lists['numeric_columns']}}
    r=DataCheck().inspect(data,suffix=suffix,schema=schema);f=Findings(r['anomalies'],r['findings_total'],r['finding_counts']);seen={k:set() for k in lists['unique_columns']}
    for i,row in enumerate(parsed.rows,2):
        if len(row)!=len(parsed.headers):continue
        values=dict(zip(parsed.headers,row))
        for k in seen:
            v=values[k].strip()
            if v and v in seen[k]:f.add(i,'duplicate_unique',k)
            seen[k].add(v)
        for k,options in allowed_values.items():
            if values[k] not in options:f.add(i,'disallowed_value',k)
    r.update(template='DATA_QUALITY_CHECK',findings_total=f.total,finding_counts=f.counts,anomalies=f.items,exceptions_truncated=f.total>len(f.items));return r
