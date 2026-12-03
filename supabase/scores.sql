-- Fischer City: classifica su Supabase.
-- Da eseguire una volta in Supabase → SQL Editor → New query → Run. Si può rieseguire senza danni.
-- Serve anche: Authentication → Sign In / Providers → "Allow anonymous sign-ins" attivo.

create table if not exists public.scores (
  id       uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  nick     text        not null check (char_length(nick) between 1 and 16),
  best     integer     not null default 0 check (best between 0 and 99999999),
  missions integer     not null default 0 check (missions between 0 and 99999),
  plugs    integer     not null default 0 check (plugs between 0 and 1000),
  at       timestamptz not null default now()
);
create index if not exists scores_best_idx on public.scores (best desc);

alter table public.scores enable row level security;

-- tutti vedono la classifica; ognuno scrive solo il proprio record (id = utente anonimo del browser)
drop policy if exists "classifica visibile a tutti" on public.scores;
create policy "classifica visibile a tutti" on public.scores
  for select to anon, authenticated using (true);

drop policy if exists "inserisco solo il mio record" on public.scores;
create policy "inserisco solo il mio record" on public.scores
  for insert to authenticated with check (id = (select auth.uid()));

drop policy if exists "aggiorno solo il mio record" on public.scores;
create policy "aggiorno solo il mio record" on public.scores
  for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));

grant select on public.scores to anon, authenticated;
grant insert, update on public.scores to authenticated;
