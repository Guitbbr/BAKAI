import {adminHTML} from "./admin.js";
// Deployment candidate; a passing local test is not a provider go-live.
const demoCSV='nome,valor\nAna,10\nBruno,20\n';
class ProviderError extends Error{}
export function backupStatus(backup,now=Date.now()){
 if(!backup||!backup.last_success_at)return {...backup,status:backup?.last_attempt_status==='FAILED'?'FAILED':'STALE'};
 const timestamp=Date.parse(backup.last_success_at),age=(now-timestamp)/1000;
 return {...backup,age_seconds:Number.isFinite(age)?Math.max(0,age):null,status:backup.last_attempt_status==='FAILED'?'FAILED':Number.isFinite(age)&&age>=-300&&age<129600?'OK':'STALE'};
}
async function db(env,path,body,method='POST'){let r;try{r=await fetch(env.SUPABASE_URL+'/rest/v1/'+path,{method,signal:AbortSignal.timeout(10000),headers:{apikey:env.SUPABASE_SERVICE_KEY,Authorization:'Bearer '+env.SUPABASE_SERVICE_KEY,'Content-Type':'application/json',Prefer:'resolution=merge-duplicates'},body:body===undefined?undefined:JSON.stringify(body)})}catch{throw new ProviderError()};if(!r.ok)throw new ProviderError();const t=await r.text();return t?JSON.parse(t):null}
export default {async fetch(request,env){
 const reply=(x,status=200)=>new Response(JSON.stringify(x),{status,headers:{'Content-Type':'application/json','Cache-Control':'no-store'}});
 try{
  const path=new URL(request.url).pathname;
  if(path==='/'&&request.method==='GET')return new Response(adminHTML,{headers:{'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self' https://*.supabase.co; frame-ancestors 'none'",'X-Content-Type-Options':'nosniff'}});
  if(path==='/api/config'&&request.method==='GET')return reply({url:env.SUPABASE_URL,key:env.SUPABASE_PUBLISHABLE_KEY});
  const auth=request.headers.get('Authorization')||'';
  if(['/heartbeat','/claim','/finish'].includes(path)){
   if(request.method!=='POST'||!env.WORKER_TOKEN||auth!=='Bearer '+env.WORKER_TOKEN)return reply({error:'Unauthorized'},403);
   const text=await request.text();if(text.length>300000)return reply({error:'Too large'},413);const p=JSON.parse(text);
   if(path==='/heartbeat'){if(p.worker_id!==env.WORKER_ID||!['ONLINE','BUSY','DEGRADED'].includes(p.status))return reply({error:'Rejected'},400);await db(env,'bakai_workers',{worker_id:env.WORKER_ID,payload:p,last_seen:new Date().toISOString()});return reply({ok:true})}
   if(path==='/claim'){if(p.worker_id!==env.WORKER_ID)return reply({error:'Rejected'},400);return reply(await db(env,'rpc/bakai_claim',{p_worker:env.WORKER_ID}))}
   if(p.worker!==env.WORKER_ID||typeof p.error!=='boolean')return reply({error:'Rejected'},400);
   await db(env,'rpc/bakai_finish',{p_id:p.ident,p_worker:env.WORKER_ID,p_lease:p.lease,p_result:p.result,p_error:p.error});return reply({ok:true});
  }
  if(path==='/api/admin'||path==='/api/admin/jobs'){
   if(!auth.startsWith('Bearer ')||auth.length<8)return reply({error:'Unauthorized'},403);
   const r=await fetch(env.SUPABASE_URL+'/auth/v1/user',{headers:{apikey:env.SUPABASE_PUBLISHABLE_KEY,Authorization:auth}});
   if(!r.ok)return reply({error:'Unauthorized'},403);const user=await r.json();if(!env.ADMIN_USER_ID||user.id!==env.ADMIN_USER_ID)return reply({error:'Forbidden'},403);
   if(path==='/api/admin/jobs'){
    if(request.method!=='POST')return reply({error:'Method not allowed'},405);
    const text=await request.text();if(text.length>1024)return reply({error:'Too large'},413);
    const p=JSON.parse(text);
    if(Object.keys(p).length!==1||!['HEALTH_REPORT','DATA_CHECK','BACKUP_VERIFY'].includes(p.type))return reply({error:'Only predefined demonstrations are accepted'},400);
    const id=crypto.randomUUID().replaceAll('-','');
    await db(env,'bakai_jobs',{id,type:p.type,risk:'SAFE',status:'QUEUED',payload:p.type==='DATA_CHECK'?{demo:true,content:btoa(demoCSV),template:{}}:{}});
    return reply({id,status:'QUEUED',demo:true},201);
   }
   if(request.method!=='GET')return reply({error:'Method not allowed'},405);
   const [workers,jobs,clients,runs,automations,metrics,projects,pilots]=await Promise.all(['bakai_workers?select=*','bakai_jobs?select=id,status,type,demo,created_at,claimed_at,started_at,completed_at,duration_ms&order=created_at.desc&limit=100','bakai_clients?select=*','bakai_runs?select=id,status,result,finished_at&order=finished_at.desc&limit=100','bakai_automations?select=id,name,template','bakai_metrics?select=job_id,payload&limit=100','bakai_projects?select=id,name,client_id','bakai_pilots?select=id,process_name,status,demo,summary,updated_at&limit=100'].map(p=>db(env,p,undefined,'GET')));
   return reply({active_worker_id:env.WORKER_ID,workers:workers.map(w=>({...w,status:Date.now()-Date.parse(w.last_seen)>30000?'OFFLINE':w.payload.status,cloud_backup:backupStatus(w.payload.cloud_backup)})),jobs,clients,runs,automations,metrics,projects,pilots,business:{revenue_brl:0,paying_customers:0,mrr_brl:0,note:"No commercial ledger configured"}});
  }
  return reply({error:'Not found'},404);
 }catch(e){return reply({error:e instanceof ProviderError?'Cloud unavailable; retry later':'Request rejected'},e instanceof ProviderError?503:400)}
}};
