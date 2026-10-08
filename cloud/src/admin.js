import {themeCSS} from './theme.js';
export const adminHTML=`<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b0914"><title>BAKAI Studio · Cloud</title>

<style>${themeCSS}</style>

<main><header class="brand-header"><small>BAKAI STUDIO · CLOUD</small><h1><span class="brand-glyph" aria-hidden="true">B</span>BAKAI</h1><p class="brand-subtitle">Seu centro de operações. Projetos, workers e resultados em um só lugar.</p></header><section style="margin-top:20px"><h2 id="access-title">Acesso ao Studio</h2><form id="login"><label>E-mail<input id="email" type="email" required autocomplete="username"></label><label>Senha<input id="password" type="password" required autocomplete="current-password"></label><button>Entrar</button></form><p id="notice" role="status">Entre para consultar a nuvem.</p></section><nav id="nav" hidden></nav><section id="panel" hidden><h2 id="title">Overview</h2><div id="actions" class="actions"></div><div id="output"></div></section><button id="logout" hidden>Sair</button></main>

<script>

let token=null,snapshot=null,selected='Overview';const $=id=>document.getElementById(id);

const labels={id:'Identificador',status:'Estado',type:'Trabalho',created_at:'Criado',finished_at:'Concluído',result:'Resultado',summary:'Resumo',cpu_percent:'CPU (%)',ram_percent:'Memória (%)',rows:'Linhas',issues:'Problemas encontrados'};
Object.assign(labels,{bakai_jobs:'Trabalhos',bakai_runs:'Execuções',bakai_users:'Admins',bakai_clients:'Clientes',bakai_projects:'Projetos',bakai_automations:'Automações',bakai_workers:'Workers',bakai_metrics:'Métricas',bakai_pilots:'Pilotos',bakai_approvals:'Aprovações'});

function value(v){if(v==null)return 'Não informado';if(typeof v==='boolean')return v?'Sim':'Não';if(Array.isArray(v))return v.length?v.map(value).join(' · '):'Nenhum';if(typeof v==='object')return Object.entries(v).map(([k,x])=>(labels[k]||k)+': '+value(x)).join(String.fromCharCode(10));return String(v)}

function note(t){const p=document.createElement('p');p.textContent=t;$('output').append(p)}

function tone(v){const s=String(v).toUpperCase();if(/OFFLINE|FAIL|ERROR/.test(s))return 'danger';if(/PENDING|WAIT|STALE|PAUS|DEGRADED|QUEUED/.test(s))return 'warning';if(/ONLINE|OK|PASS|SUCCEEDED|DONE/.test(s))return 'success';return 'info'}
function card(title,fields){const a=document.createElement('article'),h=document.createElement('h3');h.textContent=title;a.append(h);const dl=document.createElement('dl');for(const[k,v]of Object.entries(fields)){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=labels[k]||k;dd.textContent=value(v);if(typeof v==='string'&&/^(ONLINE|OFFLINE|BUSY|DEGRADED|OK|STALE|FAILED|SUCCEEDED|QUEUED|RUNNING|PENDING REAL DATA)$/.test(v)){const badge=document.createElement('span');badge.className='status-badge';badge.dataset.tone=tone(v);badge.textContent=v;dd.replaceChildren(badge)}dl.append(dt,dd)}a.append(dl);$('output').append(a)}

async function create(type,b){b.disabled=true;try{const r=await fetch('/api/admin/jobs',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify({type})});if(!r.ok)throw Error('Não foi possível criar a demonstração');$('notice').textContent='DEMO criada. Aguarde o worker executar.';await refresh()}catch(e){$('notice').textContent=e.message}finally{b.disabled=false}}

function show(name){selected=name;document.querySelectorAll('#nav button').forEach(b=>{b.classList.toggle('active',b.textContent===name)});$('title').textContent=name;$('output').replaceChildren();$('actions').replaceChildren();if(!snapshot)return;
const active=snapshot.active_worker_id?snapshot.workers.find(w=>w.worker_id===snapshot.active_worker_id):snapshot.workers.find(w=>w.status!=='OFFLINE')||snapshot.workers[0],backup=active?.cloud_backup||{status:'STALE'},failed=snapshot.jobs.filter(j=>j.status==='FAILED').length,offline=!active||active.status==='OFFLINE'?1:0;

if(name==='Overview'){card('Estado da BAKAI',{'Nuvem':'Conectada','Workers online':snapshot.workers.filter(w=>w.status!=='OFFLINE').length,'Worker':active?.worker_id||'Nenhum','Estado do worker':active?.status||'Não conectado','Último heartbeat':active?.last_seen||'Ainda não recebido','Último trabalho':snapshot.jobs[0]?.status||'Nenhum','Execuções com sucesso':snapshot.runs.filter(r=>r.status==='SUCCEEDED').length,'Falhas':snapshot.runs.filter(r=>r.status==='FAILED').length,'CLOUD BACKUP':backup.status,'Último backup validado':backup.last_success_at||'Ainda não confirmado','Receita real':'R$ 0','WorkingSP':'PENDING REAL DATA'});card('Alertas',{'Worker offline':offline?offline+' sem contato':'Nenhum','Job failed':failed?failed+' falhas nas últimas 100 entradas':'Nenhum','Backup cloud':backup.status==='OK'?'OK — validado há menos de 36 horas':backup.status==='FAILED'?'FAILED — última tentativa falhou; confira System':'STALE — ausente ou com 36 horas ou mais'});note('Contagens das últimas 100 execuções. DEMO não comprova economia ou receita real.');}

if(name==='Workers'){for(const w of snapshot.workers)card(w.worker_id,{'Estado':w.status,'Último contato':w.last_seen,'Computador':w.payload?.hostname,'Versão':w.payload?.version,'Capacidades':w.payload?.capabilities||'Ainda não informadas'});if(!snapshot.workers.length)note('Nenhum worker conectado.');}

if(name==='Jobs'){note('Somente demonstrações predefinidas. Nenhum arquivo real é enviado.');for(const t of ['HEALTH_REPORT','DATA_CHECK','BACKUP_VERIFY']){const b=document.createElement('button');b.textContent='DEMO: '+t;b.onclick=()=>create(t,b);$('actions').append(b)}for(const j of snapshot.jobs)card(j.type,{id:j.id,status:j.status,created_at:j.created_at,'DEMO':j.demo,'Início':j.started_at,'Conclusão':j.completed_at,'Duração (ms)':j.duration_ms});if(!snapshot.jobs.length)note('Nenhum trabalho criado.');}

if(name==='Runs'){for(const r of snapshot.runs)card('Execução',{id:r.id,status:r.status,finished_at:r.finished_at,result:r.result});if(!snapshot.runs.length)note('Nenhuma execução concluída.');}

if(name==='Pilots'){note('WorkingSP: PENDING REAL DATA. Nenhuma amostra real é sincronizada automaticamente.');for(const p of snapshot.pilots)card(p.process_name,{'Estado':p.status,'DEMO':p.demo,summary:p.summary});}

if(name==='Metrics'){note('Economia real ainda não comprovada. DEMO é um teste técnico.');for(const m of snapshot.metrics)card('Métrica',{id:m.job_id,summary:m.payload});if(!snapshot.metrics.length)note('Nenhuma métrica comercial registrada. Consulte os resultados em Runs.');}

if(name==='System'){card('Operação',{'Conexão':'Worker inicia HTTPS; sem portas públicas no MiniPC','Contato':'OFFLINE após 30 segundos sem heartbeat','Histórico':'Persistente na nuvem; sair do painel não apaga jobs','Custo':'Free-tier MVP; confira plano e limites na conta'});card('CLOUD BACKUP',{'Estado':backup.status,'Último sucesso':backup.last_success_at,'Idade (horas)':backup.age_seconds==null?'Não conhecida':Math.round(backup.age_seconds/3600*10)/10,'Contagens':backup.counts,'SHA-256':backup.sha256,'Rotina':'Uma vez por dia com o MiniPC ligado; valida restauração isolada','Escopo':'Dados da aplicação e migrations; senhas Auth e secrets separados'});note('Se a nuvem falhar, os serviços locais continuam. Se o MiniPC parar, o backup diário também para. O painel calcula STALE mesmo sem novos heartbeats.');}}

for(const name of ['Overview','Workers','Jobs','Runs','Pilots','Metrics','System']){const b=document.createElement('button');b.textContent=name;b.onclick=()=>show(name);$('nav').append(b)}

async function refresh(){const r=await fetch('/api/admin',{headers:{Authorization:'Bearer '+token}});if(!r.ok)throw Error('Nuvem indisponível ou sessão expirada; tente entrar novamente');snapshot=await r.json();show(selected)}

$('login').onsubmit=async e=>{e.preventDefault();try{const config=await(await fetch('/api/config')).json();const r=await fetch(config.url+'/auth/v1/token?grant_type=password',{method:'POST',headers:{apikey:config.key,'Content-Type':'application/json'},body:JSON.stringify({email:$('email').value,password:$('password').value})});$('password').value='';if(!r.ok)throw Error('Login recusado');token=(await r.json()).access_token;await refresh();$('access-title').textContent='Studio conectado';$('login').hidden=true;$('nav').hidden=false;$('panel').hidden=false;$('logout').hidden=false;$('notice').textContent='Conectado. Sessão em memória; entre novamente após recarregar ou expirar.'}catch(e){token=null;$('password').value='';$('notice').textContent=e.message}};

$('logout').onclick=()=>{token=null;snapshot=null;$('access-title').textContent='Acesso ao Studio';$('login').hidden=false;$('nav').hidden=true;$('panel').hidden=true;$('logout').hidden=true;$('output').replaceChildren();$('notice').textContent='Sessão encerrada neste painel.'};setInterval(()=>{if(token)refresh().catch(e=>$('notice').textContent=e.message)},30000);

</script></html>`;

