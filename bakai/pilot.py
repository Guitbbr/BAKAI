"""Generate a pilot evidence document only from an explicitly authorized local sample."""
import argparse, json
from pathlib import Path
from .datacheck import DataCheck
from .value import calculate
def run(sample,description,baseline,schema,comparison,output,authorized=False):
    if not authorized:raise ValueError('Explicit anonymized-sample authorization required')
    if not description.strip():raise ValueError('Human routine description required')
    fields=('manually_found','false_positives','confirmed_problems')
    for name in fields:
        value=comparison.get(name)
        if not isinstance(value,int) or isinstance(value,bool) or value<0:raise ValueError('Comparison field invalid: '+name)
    import time
    started=time.perf_counter();report=DataCheck().inspect(Path(sample).read_bytes(),schema=schema.get('types',{}),id_column=schema.get('id_column'))
    value=calculate(baseline,time.perf_counter()-started)
    if comparison['false_positives']+comparison['confirmed_problems']>report['findings_total']:raise ValueError('Review counts exceed findings')
    kind='DEMONSTRAÇÃO FICTÍCIA — NÃO É CASE REAL' if value['demo'] else 'PILOTO — EVIDÊNCIA FORNECIDA PELO RESPONSÁVEL'
    text=f'''# WorkingSP Pilot Result
{kind}
Rotina descrita: {description}
Evidência dos tempos/custos: {value['evidence']}
Tempo manual: {value['estimated_manual_minutes']:.2f} min
Tempo BAKAI: {value['actual_automation_seconds']:.4f} s
Revisão humana: {value['human_review_minutes']:.2f} min
Supervisão: {value['automation_supervision_minutes']:.2f} min
Economia estimada de tempo: {value['time_saved_minutes']:.2f} min
Achados automáticos: {report['findings_total']} (podem ser múltiplos na mesma linha, não somar como casos únicos)
Problemas confirmados pelo responsável: {comparison['confirmed_problems']}
Problemas encontrados manualmente: {comparison['manually_found']}
Falsos positivos: {comparison['false_positives']}
Valor estimado: R${value['estimated_value_saved']:.2f}
Custo de execução/IA: R${value['total_cost']:.2f}
Valor líquido estimado: R${value['net_value']:.2f}
Não representa receita recebida. Não publicar como case sem validação e autorização do cliente.
'''
    dest=Path(output)
    if dest.exists():raise FileExistsError('Do not overwrite prior pilot evidence')
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text,encoding='utf-8');return {'report':report,'value':value,'document':str(dest)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--sample',required=True);p.add_argument('--evidence',required=True);p.add_argument('--output',required=True)
    p.add_argument('--authorized-anonymized',action='store_true');a=p.parse_args();e=json.loads(Path(a.evidence).read_text())
    result=run(a.sample,e['description'],e['baseline'],e['schema'],e['comparison'],a.output,a.authorized_anonymized)
    print(json.dumps({'document':result['document'],'value':result['value']}))
if __name__=='__main__':main()
