-- Prepared only, not applied. Summary-only pilots; raw files/evidence stay private.
create table if not exists bakai_pilots (
 id text primary key,
 project_id uuid references bakai_projects(id),
 process_name text not null,
 status text not null check(status in ('DISCOVERY','DATA_RECEIVED','TESTING','REVIEW','VALIDATED','REJECTED')),
 demo boolean not null default true,
 summary jsonb not null default '{}',
 updated_at timestamptz not null default now()
);
alter table bakai_pilots enable row level security;
create policy admin_read on bakai_pilots for select to authenticated using(bakai_is_admin());
-- No browser/worker write policy, no public access, no automatic local sync.
