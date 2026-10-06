import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './src/index.js';
import {adminHTML} from './src/admin.js';
import vm from 'node:vm';
const env={SUPABASE_URL:'https://dev.supabase.co',SUPABASE_SERVICE_KEY:'fake-server-secret',SUPABASE_PUBLISHABLE_KEY:'fake-public',ADMIN_USER_ID:'admin',WORKER_TOKEN:'fake-worker',WORKER_ID:'w'};
test('browser program parses and renders untrusted values as text',()=>{
 const script=adminHTML.match(/<script>([\s\S]*?)<\/script>/)[1];
 assert.doesNotThrow(()=>new vm.Script(script));assert(!script.includes('innerHTML'));
});
test('anonymous cannot enqueue demonstrations',async()=>{
 assert.equal((await worker.fetch(new Request('https://dev/api/admin/jobs',{method:'POST',body:'{"type":"HEALTH_REPORT"}'}),env)).status,403);
});
test('provider failure never confirms a created job or leaks response details',async()=>{
 const original=globalThis.fetch;
 globalThis.fetch=async url=>new Response(url.includes('/auth/v1/user')?'{"id":"admin"}':'private provider detail',{status:url.includes('/auth/v1/user')?200:500});
 try{const r=await worker.fetch(new Request('https://dev/api/admin/jobs',{method:'POST',headers:{Authorization:'Bearer admin-token'},body:'{"type":"HEALTH_REPORT"}'}),env);assert.equal(r.status,503);assert(!(await r.text()).includes('private provider detail'))}finally{globalThis.fetch=original}
});
test('admin creates fixed synthetic data, arbitrary commands and payloads rejected',async()=>{
 const original=globalThis.fetch;let inserted;
 globalThis.fetch=async(url,opts)=>{if(url.includes('/auth/v1/user'))return new Response('{"id":"admin"}');inserted=JSON.parse(opts.body);return new Response('')};
 const request=p=>new Request('https://dev/api/admin/jobs',{method:'POST',headers:{Authorization:'Bearer admin-token'},body:JSON.stringify(p)});
 try{
  assert.equal((await worker.fetch(request({type:'DATA_CHECK'}),env)).status,201);
  assert.match(inserted.id,/^[a-f0-9]{32}$/);assert.equal(inserted.payload.demo,true);assert.equal(inserted.risk,'SAFE');assert.equal(atob(inserted.payload.content),'nome,valor\nAna,10\nBruno,20\n');
  assert.equal((await worker.fetch(request({type:'shell'}),env)).status,400);
  assert.equal((await worker.fetch(request({type:'DATA_CHECK',payload:{content:'private'}}),env)).status,400);
 }finally{globalThis.fetch=original}
});
test('anonymous cannot read admin or poll worker',async()=>{
 assert.equal((await worker.fetch(new Request('https://dev/api/admin'),env)).status,403);
 assert.equal((await worker.fetch(new Request('https://dev/claim',{method:'POST',body:'{}'}),env)).status,403);
});
test('public configuration excludes privileged secrets',async()=>{
 const text=await (await worker.fetch(new Request('https://dev/api/config'),env)).text();assert(!text.includes('fake-server-secret'));assert(!text.includes('fake-worker'));
});
test('worker identity is fixed by server',async()=>{
 const r=await worker.fetch(new Request('https://dev/claim',{method:'POST',headers:{Authorization:'Bearer fake-worker'},body:'{"worker_id":"other"}'}),env);assert.equal(r.status,400);
});
test('authenticated worker claim uses restricted RPC',async()=>{
 const original=globalThis.fetch;let called;
 globalThis.fetch=async(url,opts)=>{called={url,opts};return new Response('null')};
 try{const r=await worker.fetch(new Request('https://dev/claim',{method:'POST',headers:{Authorization:'Bearer fake-worker'},body:'{"worker_id":"w"}'}),env);assert.equal(r.status,200);assert(called.url.endsWith('/rpc/bakai_claim'));assert.deepEqual(JSON.parse(called.opts.body),{p_worker:'w'})}finally{globalThis.fetch=original}
});
test('admin check rejects another authenticated user',async()=>{
 const original=globalThis.fetch;globalThis.fetch=async()=>new Response('{"id":"other"}');
 try{assert.equal((await worker.fetch(new Request('https://dev/api/admin',{headers:{Authorization:'Bearer user-token'}}),env)).status,403)}finally{globalThis.fetch=original}
});
test('authorized admin reads pilot summaries, no raw file upload',async()=>{
 const original=globalThis.fetch;const paths=[];
 globalThis.fetch=async url=>{paths.push(url);return new Response(url.includes('/auth/v1/user')?'{"id":"admin"}':'[]')};
 try{const r=await worker.fetch(new Request('https://dev/api/admin',{headers:{Authorization:'Bearer user-token'}}),env);assert.equal(r.status,200);const data=await r.json();assert.deepEqual(data.pilots,[]);assert(paths.some(p=>p.includes('bakai_pilots?select=id,process_name,status,demo,summary,updated_at')))}finally{globalThis.fetch=original}
});
