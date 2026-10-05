import {adminHTML} from "./admin.js";
// Minimum API candidate. Not deployed; provider integration still requires sandbox validation.
async function db(env,path,body,method='POST'){const r=await fetch(env.SUPABASE_URL+'/rest/v1/'+path,{method,headers:{apikey:env.SUPABASE_SERVICE_KEY,Authorization:'Bearer '+env.SUPABASE_SERVICE_KEY,'Content-Type':'application/json',Prefer:'resolution=merge-duplicates'},body:body===undefined?undefined:JSON.stringify(body)});if(!r.ok)throw Error('Database rejected');const t=await r.text();return t?JSON.parse(t):null}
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
  if(path==='/api/admin'&&request.method==='GET'){
   if(!auth.startsWith('Bearer ')||auth.length<8)return reply({error:'Unauthorized'},403);
   const r=await fetch(env.SUPABASE_URL+'/auth/v1/user',{headers:{apikey:env.SUPABASE_PUBLISHABLE_KEY,Authorization:auth}});
   if(!r.ok)return reply({error:'Unauthorized'},403);const user=await r.json();if(!env.ADMIN_USER_ID||user.id!==env.ADMIN_USER_ID)return reply({error:'Forbidden'},403);
   const [workers,jobs,clients,runs,automations,metrics,projects,pilots]=await Promise.all(['bakai_workers?select=*','bakai_jobs?select=id,status,type,created_at&order=created_at.desc&limit=100','bakai_clients?select=*','bakai_runs?select=id,status,finished_at&limit=100','bakai_automations?select=id,name,template','bakai_metrics?select=job_id,payload&limit=100','bakai_projects?select=id,name,client_id','bakai_pilots?select=id,process_name,status,demo,summary,updated_at&limit=100'].map(p=>db(env,p,undefined,'GET')));
   return reply({workers:workers.map(w=>({...w,status:Date.now()-Date.parse(w.last_seen)>30000?'OFFLINE':w.payload.status})),jobs,clients,runs,automations,metrics,projects,pilots,business:{revenue_brl:0,paying_customers:0,mrr_brl:0,note:"No commercial ledger configured"}});
  }
  return reply({error:'Not found'},404);
 }catch{return reply({error:'Request rejected'},400)}
}};
