let state=null,demo=false,busy=false;
const $=id=>document.getElementById(id);
const text=(tag,value)=>{const n=document.createElement(tag);n.textContent=String(value??'—');return n};
function tone(value){const s=String(value).toUpperCase();if(/OFFLINE|FAIL|ERROR/.test(s))return 'danger';if(/PENDING|WAIT|DRAFT|PAUS|SAFE|REVIEW|APPROVAL|DEGRADED/.test(s))return 'warning';if(/ONLINE|PASS|DONE|RUN|ACTIVE|CONCLU/.test(s))return 'success';return 'info'}
function badge(value){const n=text('span',value);n.className='status-badge';n.dataset.tone=tone(value);return n}
function statusLine(label,value){const p=text('p','');p.className='status-line';p.append(text('span',label),badge(value));return p}
function navigation(){document.querySelectorAll('nav a').forEach(a=>{const active=a.hash===(location.hash||'#home');a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}
window.addEventListener('hashchange',navigation);navigation();
function headers(){return {'X-BAKAI-Demo':String(demo),'Content-Type':'application/json','X-BAKAI-CSRF':state?.csrf||''}}
async function api(path,data){const r=await fetch(path,{method:data?'POST':'GET',headers:headers(),body:data?JSON.stringify(data):undefined,cache:'no-store'});const value=await r.json();if(!r.ok)throw Error(value.error);return value}
function controls(disabled){document.querySelectorAll('button').forEach(b=>b.disabled=disabled);if(!disabled)document.querySelectorAll('[data-ineligible]').forEach(b=>b.disabled=true)}
async function refresh(){try{state=await api('/api/state');$('connection').textContent=(demo?'DEMO FICTÍCIA · ':'DADOS REAIS · ')+(state.paused?'PREPARAÇÕES PAUSADAS':'ONLINE — atualizado '+new Date(state.at).toLocaleTimeString());render();controls(false)}catch(e){state=null;$('connection').dataset.tone='danger';$('connection').textContent='OFFLINE / acesso indisponível. Nenhuma ação fica em fila offline.';controls(true);$('refresh').disabled=false;$('demo').disabled=false}}
async function action(path,data){if(busy||!state)return;busy=true;controls(true);try{await api(path,data);await refresh();return true}catch(e){await refresh();$('connection').textContent=e.message;return false}finally{busy=false}}
function render(){
 $('today').replaceChildren(...state.priorities.map(v=>text('p',v)));
 $('health').replaceChildren(statusLine('MiniPC / worker',state.health.worker_status),statusLine('Backup',demo?'DEMO':state.health.backup_error?.active?'FAILED — conferir relatório':state.health.backup?'Registrado em '+state.health.backup.timestamp+' · restore no relatório':'PENDING'),statusLine('Watchdog',demo?'DEMO':state.health.watchdog?.status||'PENDING'));
 $('connection').dataset.tone=tone(state.paused?'PAUSE':'ONLINE');
 $('ai').textContent='LOCAL AI: '+state.local_ai;$('running').textContent='TASKS RUNNING: '+state.tasks_running;
 $('summary').textContent=`CV v${state.profile_version}: ${state.profile_reviewed?'revisado':'DRAFT / revisão pendente'} · VERIFIED OPEN ${state.career.verified_open} · APPLY FIRST ${state.career.apply_first}`;
 $('jobs').replaceChildren();state.jobs.forEach(j=>{const a=document.createElement('article');a.append(text('h3',j.company+' · '+j.title),text('p',(j.demo?'FICTÍCIA · ':'')+j.status+' · '+(j.category||'classificação pendente')),text('p','MOTIVO: '+(j.analysis.reasons||[]).join(' · ')),text('p','GAPS: '+(j.gaps.map(g=>g.requirement+' ('+g.evidence+')').join(', ')||'Requisitos completos ainda precisam ser conferidos')));
 const link=text('a','OPEN JOB');link.href=j.official_url;link.target='_blank';link.rel='noopener noreferrer';a.append(link);
 ['APPROVE','REJECT','LATER'].forEach(choice=>{const b=text('button',choice==='APPROVE'?'APPROVE · preparar PT-BR':choice);if(choice==='APPROVE'&&(!j.eligible||state.paused)){b.disabled=true;b.dataset.ineligible='true'}b.onclick=()=>action('/api/decision',{id:j.id,action:choice,snapshot:j.snapshot,language:'PT_BR'});a.append(b)});if(!j.eligible)a.append(text('p','Não elegível para preparação: confirmar abertura e fila no Career Engine.'));$('jobs').append(a)});
 $('decisions').replaceChildren(text('p',state.profile_reviewed?'Perfil revisado.':'Revisão do perfil ainda pendente; não foi aprovada automaticamente.'),...state.decisions.map(d=>text('p',d.action+' · '+d.result+' · '+new Date(d.at).toLocaleString())));
 $('notes').replaceChildren(...state.organization.inbox.map(n=>text('p',n.content)));$('events').replaceChildren(...[...state.organization.events,...state.events].map(e=>text('p',e.kind+' · '+e.created_at)));
 renderOrganization();renderExecutions();
 $('proofs').replaceChildren(...state.proofs.map(p=>text('p',p.what+' · '+p.evidence+' · publicação: '+p.can_be_public)));
}
$('refresh').onclick=refresh;$('demo').onclick=()=>{demo=!demo;$('demo').textContent=demo?'Voltar aos dados reais':'Usar demonstração fictícia';$('cv').hidden=true;$('cv').textContent='';refresh()};
$('stop').onclick=()=>action('/api/pause',{paused:true});$('run').onclick=()=>action('/api/pause',{paused:false});
$('capture').onclick=async()=>{const value=$('note').value;if(await action('/api/inbox',{content:value,module:$('module').value,kind:$('kind').value}))$('note').value=''};
async function cv(language){try{const r=await fetch('/api/cv/'+language,{headers:headers(),cache:'no-store'});if(!r.ok)throw Error('CV indisponível');$('cv').textContent=await r.text();$('cv').hidden=false}catch(e){$('connection').textContent=e.message}}
$('cvpt').onclick=()=>cv('PT_BR');$('cven').onclick=()=>cv('EN_NL');window.addEventListener('offline',()=>{state=null;controls(true);$('connection').dataset.tone='danger';$('connection').textContent='OFFLINE — ações bloqueadas; não serão reenviadas automaticamente'});window.addEventListener('online',refresh);
if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{});

async function ask(task){if(!state||busy)return;busy=true;controls(true);$('airesult').textContent='Processando localmente; pode levar até 120 segundos…';try{const r=await api('/api/assist',{content:$('aitext').value,task});$('airesult').textContent=(r.result.summary||('Empresa: '+(r.result.company||'não informada')+'\nCargo: '+(r.result.title||'não informado')+'\nHabilidades citadas: '+r.result.skills.join(', ')))+'\n\nRASCUNHO LOCAL — confirme os fatos.\nTempo: '+r.seconds+' s'}catch(e){$('airesult').textContent=e.message}finally{busy=false;await refresh()}}
$('summarize').onclick=()=>ask('summary');$('extract').onclick=()=>ask('extract');

function renderOrganization(){
 const o=state.organization,domain=$('domain').value;
 const modules=o.modules.filter(p=>domain==='ALL'||p.domain===domain);
 $('orgsummary').textContent=`${o.mode} · Inbox ${o.inbox.filter(i=>i.status==='OPEN').length} · decisões pendentes ${o.approvals.length} · Cloud: ${o.cloud}`;
 $('projectlist').replaceChildren(...modules.map(p=>{const a=document.createElement('details');const summary=text('summary',p.name+' · '+p.domain+' ');summary.append(badge(p.status));a.append(summary,text('p','Próxima ação: '+p.next_action),text('p','Última atividade registrada: '+(p.last_activity||'PENDING evidência')),text('p','Arquivos (referência): '+p.data_location),text('p','Agente: '+p.agent+' · Autonomia '+p.autonomy_level),text('p',p.notes));return a}));
 const selected=$('module').value;$('module').replaceChildren(...o.modules.map(p=>{const n=text('option',p.name+' · '+p.domain);n.value=p.id;return n}));if(o.modules.some(p=>p.id===selected))$('module').value=selected;else $('module').value='gui-os';
 function item(n){const a=document.createElement('article');a.append(statusLine(n.domain+' · '+n.kind,n.status),text('p',n.content));['review','approve','dismiss','defer'].filter(v=>v!=='approve'||n.kind==='APPROVAL').forEach(v=>{const b=text('button',({review:'Revisar',approve:'Registrar aprovação',dismiss:'Dispensar',defer:'Adiar'})[v]);b.onclick=()=>action('/api/inbox/decision',{id:n.id,action:v});a.append(b)});return a}
 $('notes').replaceChildren(...o.inbox.filter(n=>domain==='ALL'||n.domain===domain).map(item));$('orgapprovals').replaceChildren(...o.approvals.map(item));
 $('agentlist').replaceChildren(...o.agents.map(a=>text('p',a.agent+' · '+a.status+' · '+a.task+' · '+a.autonomy+' · Última ação: '+(a.last_action?.kind||'PENDING'))));
 $('modevalue').textContent='Modo: '+o.mode+' · Política '+o.policy_version;
 const m=o.money;$('moneyvalue').replaceChildren(text('p','Recebido com evidência no registro: '+(m.received_cents/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})),text('p','Meta: R$ 1.000 recebidos · comprovantes: '+m.evidence_receipts),text('p',m.studio),text('p','WorkingSP: '+m.pilots+' · Project Cash: '+m.cash),text('p','Clientes: '+m.customers),text('p','Oportunidades registradas: '+m.opportunities.length+' · Economia estimada não é receita'));
}
$('domain').onchange=()=>{if(state)renderOrganization()};
['run','pause','safe'].forEach(v=>$('mode-'+v).onclick=()=>action('/api/mode',{mode:({run:'RUN',pause:'PAUSE',safe:'SAFE_MODE'})[v]}));

refresh();

$('askstatus').onclick=()=>{if(state)$('airesult').textContent=JSON.stringify({mode:state.organization.mode,worker:state.health.worker_status,projects:state.organization.modules.length,money:state.organization.money.received_cents},null,2)};
$('asktask').onclick=()=>action('/api/task',{module:$('module').value,content:$('aitext').value});

function renderExecutions(){
 const words={DONE:'CONCLUÍDO',FAILED:'FALHOU',QUEUED:'NA FILA',RUNNING:'EXECUTANDO',WAITING_FOR_WORKER:'AGUARDANDO WORKER',WAITING_FOR_POLICY:'AGUARDANDO POLÍTICA',WAITING_FOR_CAPABILITY:'AGUARDANDO CAPABILITY'};
 $('executionjobs').replaceChildren(...(state.execution_jobs||[]).map(j=>{const a=document.createElement('article');a.append(text('h3',j.intent),badge(words[j.scheduling_state||j.status]||j.status),text('p',j.domain+' · '+j.risk+' · '+j.capability),text('p','Worker: '+(j.worker_id||'aguardando')+' · Job '+j.id),text('p','Início: '+(j.started_at||'—')+' · Fim: '+(j.finished_at||'—')));const details=document.createElement('details');details.append(text('summary','Proof of Work'),text('pre',JSON.stringify({request:j.request,result:j.result,verification:j.verification,evidence:j.evidence,error:j.error},null,2)));a.append(details);return a}));
 $('workerlist').replaceChildren(...(state.workers||[]).map(w=>{const a=document.createElement('article');a.append(text('h3',w.type),statusLine(w.worker_id,w.status),text('p',w.capabilities.join(' · ')),text('p','Último contato: '+(w.last_seen||'PENDING')));return a}));
}
$('execute').onclick=()=>action('/api/execute',{content:$('aitext').value,module:$('module').value});
$('healthjob').onclick=()=>action('/api/execute/structured',{intent:'HEALTH_CHECK',module:'core',payload:{}});
$('datajob').onclick=()=>action('/api/execute/structured',{intent:'DATA_CHECK_DEMO',module:'core',payload:{}});
setInterval(()=>{if(state&&!busy&&navigator.onLine&&(state.execution_jobs||[]).some(j=>['QUEUED','RUNNING'].includes(j.status)))refresh()},3000);
