-- Proposal for cloud state. Not executed; no authentication or RLS policies provisioned.
-- A deployed API must enforce authenticated client ownership, RLS, and worker leases.
create table if not exists bakai_jobs (
 id text primary key,
 client_id uuid not null,
 type text not null,
 created_at timestamptz not null default now(),
 status text not null check (status in ('QUEUED','RUNNING','WAITING_APPROVAL','SUCCEEDED','FAILED','CANCELLED')),
 input jsonb not null,
 output jsonb,
 started_at timestamptz,
 finished_at timestamptz,
 error text,
 worker_id text
);
alter table bakai_jobs enable row level security;
create table if not exists bakai_metrics (
 job_id text primary key references bakai_jobs(id),
 client_id uuid not null,
 payload jsonb not null
);
alter table bakai_metrics enable row level security;
create table if not exists bakai_workers (
 worker_id text primary key,
 client_id uuid not null,
 last_seen timestamptz not null,
 payload jsonb not null
);
alter table bakai_workers enable row level security;
-- No policies: fail closed for normal authenticated clients until ownership rules are reviewed.
