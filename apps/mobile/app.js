let state=null,demo=false,busy=false;
const $=id=>document.getElementById(id);
const text=(tag,value)=>{const n=document.createElement(tag);n.textContent=String(value??'—');return n};
function headers(){return {'X-BAKAI-Demo':String(demo),'Content-Type':'application/json','X-BAKAI-CSRF':state?.csrf||''}}
async function api(path,data){const r=await fetch(path,{method:data?'POST':'GET',headers:headers(),body:data?JSON.stringify(data):undefined,cache:'no-store'});const value=await r.json();if(!r.ok)throw Error(value.error);return value}
function controls(disabled){document.querySelectorAll('button').forEach(b=>b.disabled=disabled);if(!disabled)document.querySelectorAll('[data-ineligible]').forEach(b=>b.disabled=true)}
async function refresh(){try{state=await api('/api/state');$('connection').textContent=(demo?'DEMO FICTÍCIA · ':'DADOS REAIS · ')+(state.paused?'PREPARAÇÕES PAUSADAS':'ONLINE — atualizado '+new Date(state.at).toLocaleTimeString());render();controls(false)}catch(e){state=null;$('connection').textContent='OFFLINE / acesso indisponível. Nenhuma ação fica em fila offline.';controls(true);$('refresh').disabled=false;$('demo').disabled=false}}
async function action(path,data){if(busy||!state)return;busy=true;controls(true);try{await api(path,data);await refresh();return true}catch(e){await refresh();$('connection').textContent=e.message;return false}finally{busy=false}}
function render(){
 $('today').replaceChildren(...state.priorities.map(v=>text('p',v)));
 $('health').replaceChildren(text('p','SYSTEM HEALTH: '+state.health.worker_status));
 $('ai').textContent='LOCAL AI: '+state.local_ai;$('running').textContent='TASKS RUNNING: '+state.tasks_running;
 $('summary').textContent=`CV v${state.profile_version}: ${state.profile_reviewed?'revisado':'DRAFT / revisão pendente'} · VERIFIED OPEN ${state.career.verified_open} · APPLY FIRST ${state.career.apply_first}`;
 $('jobs').replaceChildren();state.jobs.forEach(j=>{const a=document.createElement('article');a.append(text('h3',j.company+' · '+j.title),text('p',(j.demo?'FICTÍCIA · ':'')+j.status+' · '+(j.category||'classificação pendente')),text('p','MOTIVO: '+(j.analysis.reasons||[]).join(' · ')),text('p','GAPS: '+(j.gaps.map(g=>g.requirement+' ('+g.evidence+')').join(', ')||'Requisitos completos ainda precisam ser conferidos')));
 const link=text('a','OPEN JOB');link.href=j.official_url;link.target='_blank';link.rel='noopener noreferrer';a.append(link);
 ['APPROVE','REJECT','LATER'].forEach(choice=>{const b=text('button',choice==='APPROVE'?'APPROVE · preparar PT-BR':choice);if(choice==='APPROVE'&&(!j.eligible||state.paused)){b.disabled=true;b.dataset.ineligible='true'}b.onclick=()=>action('/api/decision',{id:j.id,action:choice,snapshot:j.snapshot,language:'PT_BR'});a.append(b)});if(!j.eligible)a.append(text('p','Não elegível para preparação: confirmar abertura e fila no Career Engine.'));$('jobs').append(a)});
 $('decisions').replaceChildren(text('p',state.profile_reviewed?'Perfil revisado.':'Revisão do perfil ainda pendente; não foi aprovada automaticamente.'),...state.decisions.map(d=>text('p',d.action+' · '+d.result+' · '+new Date(d.at).toLocaleString())));
 $('notes').replaceChildren(...state.inbox.map(n=>text('p',n.content)));$('events').replaceChildren(...state.events.map(e=>text('p',e.kind+' · '+e.created_at)));
 $('projectlist').replaceChildren(...state.projects.map(p=>text('p',p.name+' · '+p.status+' · Próxima ação: '+p.next_action)));
 $('proofs').replaceChildren(...state.proofs.map(p=>text('p',p.what+' · '+p.evidence+' · publicação: '+p.can_be_public)));
}
$('refresh').onclick=refresh;$('demo').onclick=()=>{demo=!demo;$('demo').textContent=demo?'Voltar aos dados reais':'Usar demonstração fictícia';$('cv').hidden=true;$('cv').textContent='';refresh()};
$('stop').onclick=()=>action('/api/pause',{paused:true});$('run').onclick=()=>action('/api/pause',{paused:false});
$('capture').onclick=async()=>{const value=$('note').value;if(await action('/api/inbox',{content:value}))$('note').value=''};
async function cv(language){try{const r=await fetch('/api/cv/'+language,{headers:headers(),cache:'no-store'});if(!r.ok)throw Error('CV indisponível');$('cv').textContent=await r.text();$('cv').hidden=false}catch(e){$('connection').textContent=e.message}}
$('cvpt').onclick=()=>cv('PT_BR');$('cven').onclick=()=>cv('EN_NL');window.addEventListener('offline',()=>{state=null;controls(true);$('connection').textContent='OFFLINE — ações bloqueadas; não serão reenviadas automaticamente'});window.addEventListener('online',refresh);
if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{});refresh();

async function ask(task){if(!state||busy)return;busy=true;controls(true);$('airesult').textContent='Processando localmente; pode levar até 120 segundos…';try{const r=await api('/api/assist',{content:$('aitext').value,task});$('airesult').textContent=(r.result.summary||('Empresa: '+(r.result.company||'não informada')+'\nCargo: '+(r.result.title||'não informado')+'\nHabilidades citadas: '+r.result.skills.join(', ')))+'\n\nRASCUNHO LOCAL — confirme os fatos.\nTempo: '+r.seconds+' s'}catch(e){$('airesult').textContent=e.message}finally{busy=false;await refresh()}}
$('summarize').onclick=()=>ask('summary');$('extract').onclick=()=>ask('extract');
