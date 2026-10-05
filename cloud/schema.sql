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
-- No policies: fail closed for normal authenticated clients until ownership rules are reviewed.
