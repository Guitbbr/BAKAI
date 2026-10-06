-- Apply after 001 and 002. Deployment candidate, not yet verified on Supabase.
alter table public.bakai_jobs add column client_id uuid references public.bakai_clients(id);
alter table public.bakai_jobs add column demo boolean not null default true;
alter table public.bakai_jobs add column claimed_at timestamptz;
alter table public.bakai_jobs add column started_at timestamptz;
alter table public.bakai_jobs add column completed_at timestamptz;
alter table public.bakai_jobs add column duration_ms numeric check(duration_ms>=0);
create index bakai_job_queue on public.bakai_jobs(created_at) where status='QUEUED';
create or replace function public.bakai_claim(p_worker text) returns jsonb language plpgsql security definer set search_path=public as $$
declare j bakai_jobs; token text; caps jsonb;
begin
 with expired as (
  update bakai_jobs set status='FAILED',completed_at=now(),result='{"error":"lease expired; review and resubmit"}'
  where status='RUNNING' and expires<now() returning *
 ) insert into bakai_runs(id,worker_id,status,result,finished_at)
 select id,worker_id,status,result,completed_at from expired on conflict(id) do nothing;
 select payload->'capabilities' into caps from bakai_workers where worker_id=p_worker;
 if jsonb_typeof(caps) is distinct from 'array' then return null; end if;
 select * into j from bakai_jobs where status='QUEUED' and risk='SAFE' and caps ? type
 order by created_at for update skip locked limit 1;
 if not found then return null; end if;
 -- UUID randomness avoids dependence on pgcrypto extension placement.
 token=replace(gen_random_uuid()::text,'-','')||substr(replace(gen_random_uuid()::text,'-',''),1,16);
 update bakai_jobs set status='RUNNING',worker_id=p_worker,lease=token,claimed_at=now(),expires=now()+interval '120 seconds' where id=j.id;
 return jsonb_build_object('id',j.id,'lease',token,'job',jsonb_build_object('type',j.type,'payload',j.payload,'risk',j.risk));
end $$;
create or replace function public.bakai_finish(p_id text,p_worker text,p_lease text,p_result jsonb,p_error boolean) returns boolean language plpgsql security definer set search_path=public as $$
declare j bakai_jobs; s text; report jsonb;
begin
 select * into j from bakai_jobs where id=p_id for update;
 if not found or j.worker_id is distinct from p_worker or j.lease is distinct from p_lease then raise exception 'wrong lease'; end if;
 if j.status in ('SUCCEEDED','FAILED') then return true; end if;
 if j.status<>'RUNNING' then raise exception 'not running'; end if;
 s=case when p_error or j.expires<now() then 'FAILED' else 'SUCCEEDED' end;
 report=case when j.expires<now() then '{"error":"lease expired; review and resubmit"}'::jsonb else p_result end;
 update bakai_jobs set status=s,result=report,completed_at=now(),
 started_at=(report#>>'{_execution,started_at}')::timestamptz,
 duration_ms=(report#>>'{_execution,duration_ms}')::numeric where id=p_id;
 insert into bakai_runs(id,worker_id,status,result) values(p_id,p_worker,s,report) on conflict(id) do nothing;
 return true;
end $$;
revoke all on function public.bakai_claim(text) from public,anon,authenticated;
revoke all on function public.bakai_finish(text,text,text,jsonb,boolean) from public,anon,authenticated;
grant execute on function public.bakai_claim(text),public.bakai_finish(text,text,text,jsonb,boolean) to service_role;
