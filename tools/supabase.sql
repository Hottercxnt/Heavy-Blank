-- Orbit Hop online leaderboard.
-- Paste all of this into Supabase: SQL Editor -> New query -> Run.

create table if not exists public.scores (
  id         bigint generated always as identity primary key,
  player     text not null check (char_length(player) between 1 and 64),
  name       text not null check (char_length(name) between 1 and 12),
  score      integer not null check (score between 1 and 5000),
  mode       text not null check (mode in ('free', 'daily')),
  day        date,
  created_at timestamptz not null default now(),
  check ((mode = 'daily') = (day is not null))
);

alter table public.scores enable row level security;

-- Anyone may read scores and add new ones; nobody can edit or delete them through the public key.
drop policy if exists "read scores" on public.scores;
create policy "read scores" on public.scores for select to anon using (true);
drop policy if exists "add scores" on public.scores;
create policy "add scores" on public.scores for insert to anon
  with check (day is null or day between current_date - 1 and current_date + 1);

grant select, insert on public.scores to anon;

-- Each player's best all-time score (newest name wins on ties).
create or replace view public.leaderboard_all as
select name, score, player from (
  select distinct on (player) name, score, player
  from public.scores where mode = 'free'
  order by player, score desc, created_at desc
) best;

-- Each player's best daily-challenge score per day.
create or replace view public.leaderboard_daily as
select name, score, player, day from (
  select distinct on (player, day) name, score, player, day
  from public.scores where mode = 'daily'
  order by player, day, score desc, created_at desc
) best;

grant select on public.leaderboard_all, public.leaderboard_daily to anon;
