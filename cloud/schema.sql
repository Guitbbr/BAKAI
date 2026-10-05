-- Work 3.0 initial schema. Fresh project only; apply with reviewed admin session.
create table bakai_users(id uuid primary key references auth.users(id), role text not null check(role='ADMIN'));
create table bakai_clients(id uuid primary key default gen_random_uuid(), name text not null);
create table bakai_projects(id uuid primary key default gen_random_uuid(),client_id uuid references bakai_clients(id),name text not null);
create table bakai_automations(id uuid primary key default gen_random_uuid(),project_id uuid references bakai_projects(id),name text not null,template jsonb not null);
create table bakai_workers(worker_id text primary key,payload jsonb not null,last_seen timestamptz not null default now());
create table bakai_jobs(id text primary key,automation_id uuid references bakai_automations(id),type text not null check(type in ('DATA_CHECK','HEALTH_REPORT','BACKUP_VERIFY')),payload jsonb not null,risk text not null check(risk in ('SAFE','REVIEW','SENSITIVE')),status text not null check(status in ('QUEUED','RUNNING','WAITING_APPROVAL','SUCCEEDED','FAILED','CANCELLED')),worker_id text,lease text,expires timestamptz,result jsonb,created_at timestamptz not null default now(),check(risk='SAFE' or status<>'QUEUED'));
-- Reviewed jobs need an approval-bound enqueue RPC before production; currently SAFE only.
create table bakai_runs(id text primary key references bakai_jobs(id),worker_id text,status text not null,result jsonb,finished_at timestamptz default now());
create table bakai_approvals(id uuid primary key default gen_random_uuid(),job_id text references bakai_jobs(id),payload_hash text not null,status text not null,expires timestamptz not null);
create table bakai_metrics(job_id text primary key references bakai_jobs(id),payload jsonb not null);
create function bakai_is_admin() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from bakai_users where id=auth.uid() and role='ADMIN') $$;
alter table bakai_users enable row level security;
create policy admin_read on bakai_users for select to authenticated using(bakai_is_admin());
alter table bakai_clients enable row level security;
create policy admin_read on bakai_clients for select to authenticated using(bakai_is_admin());
alter table bakai_projects enable row level security;
create policy admin_read on bakai_projects for select to authenticated using(bakai_is_admin());
alter table bakai_automations enable row level security;
create policy admin_read on bakai_automations for select to authenticated using(bakai_is_admin());
alter table bakai_workers enable row level security;
create policy admin_read on bakai_workers for select to authenticated using(bakai_is_admin());
alter table bakai_jobs enable row level security;
create policy admin_read on bakai_jobs for select to authenticated using(bakai_is_admin());
alter table bakai_runs enable row level security;
create policy admin_read on bakai_runs for select to authenticated using(bakai_is_admin());
alter table bakai_approvals enable row level security;
create policy admin_read on bakai_approvals for select to authenticated using(bakai_is_admin());
alter table bakai_metrics enable row level security;
create policy admin_read on bakai_metrics for select to authenticated using(bakai_is_admin());
create function bakai_claim(p_worker text) returns jsonb language plpgsql security definer set search_path=public as $$
declare j bakai_jobs; token text;
begin
 update bakai_jobs set status='FAILED',result='{"error":"lease expired; review and resubmit"}' where status='RUNNING' and expires<now();
 select * into j from bakai_jobs where status='QUEUED' and risk='SAFE' order by created_at for update skip locked limit 1;
 if not found then return null; end if;
 token=encode(gen_random_bytes(24),'hex');
 update bakai_jobs set status='RUNNING',worker_id=p_worker,lease=token,expires=now()+interval '120 seconds' where id=j.id;
 return jsonb_build_object('id',j.id,'lease',token,'job',jsonb_build_object('type',j.type,'payload',j.payload,'risk',j.risk));
end $$;
create function bakai_finish(p_id text,p_worker text,p_lease text,p_result jsonb,p_error boolean) returns boolean language plpgsql security definer set search_path=public as $$
declare j bakai_jobs; s text;
begin
 select * into j from bakai_jobs where id=p_id for update;
 if not found or j.worker_id is distinct from p_worker or j.lease is distinct from p_lease then raise exception 'wrong lease'; end if;
 if j.status in ('SUCCEEDED','FAILED') then return true; end if;
 if j.status<>'RUNNING' or j.expires<now() then raise exception 'expired'; end if;
 s=case when p_error then 'FAILED' else 'SUCCEEDED' end;
 update bakai_jobs set status=s,result=p_result where id=p_id;
 insert into bakai_runs(id,worker_id,status,result) values(p_id,p_worker,s,p_result);
 return true;
end $$;
revoke all on function bakai_claim(text) from public,anon,authenticated;
revoke all on function bakai_finish(text,text,text,jsonb,boolean) from public,anon,authenticated;
grant execute on function bakai_claim(text),bakai_finish(text,text,text,jsonb,boolean) to service_role;
