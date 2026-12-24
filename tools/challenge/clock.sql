-- This clock attests to elapsed server time, not human participation.
create table rootbit_beta.clocks (
  ticket uuid primary key default gen_random_uuid(),
  started timestamptz not null default clock_timestamp(),
  elapsed integer check (elapsed between 1 and 3600000),
  submission uuid unique
);
alter table rootbit_beta.clocks enable row level security;
revoke all on rootbit_beta.clocks from public,anon,authenticated;
create index clock_age on rootbit_beta.clocks(started);
alter table rootbit_beta.attempts add column timed boolean not null default false;

create function public.start_rootbit_clock() returns uuid
language plpgsql security definer set search_path='' as $$
declare result uuid;
begin
  perform pg_advisory_xact_lock(174039506);
  if (select count(*) from rootbit_beta.clocks where started>statement_timestamp()-interval '1 minute')>=120
    then return null; end if;
  insert into rootbit_beta.clocks default values returning ticket into result;
  return result;
end $$;

create function public.finish_rootbit_clock(token uuid, elf text) returns integer
language plpgsql security definer set search_path='' as $$
declare result integer;
begin
  if elf is null or length(elf)<>608 or elf !~ '^[A-Za-z0-9+/]+$'
    or encode(sha256(decode(elf,'base64')),'hex')<>'c0a64d22b911aaaef4c9701e3e65fb32cdda371bbdbf23573fa79d40e2c29145'
    then return null; end if;
  update rootbit_beta.clocks set elapsed=floor(extract(epoch from (clock_timestamp()-started))*1000)::integer
    where ticket=token and elapsed is null and started>clock_timestamp()-interval '1 hour'
    returning elapsed into result;
  return result;
end $$;

-- Retire the client-time publication path. The old private RPC cannot write timed.
revoke execute on function public.submit_rootbit_vault(jsonb) from public,anon,authenticated;
create function public.submit_rootbit_timed(data jsonb, token uuid) returns boolean
language plpgsql security definer set search_path='' as $$
declare
  elapsed_server integer;
  previous uuid;
  attempt uuid := (data->>'id')::uuid;
begin
  if data is null or jsonb_typeof(data)<>'object' or data ? 'elapsed_ms'
    or data ? 'timed' or attempt is null then return false; end if;
  if data->'publish'='false'::jsonb then
    return public.submit_rootbit_vault(data||'{"elapsed_ms":null}'::jsonb);
  end if;
  if data->'publish' is distinct from 'true'::jsonb or token is null then return false; end if;
  select elapsed,submission into elapsed_server,previous from rootbit_beta.clocks
    where ticket=token and started>clock_timestamp()-interval '2 hours' for update;
  if elapsed_server is null then return false; end if;
  if previous is not null then return previous=attempt; end if;
  perform pg_advisory_xact_lock(174039505);
  if exists(select from rootbit_beta.attempts where id=attempt) then return false; end if;
  if not public.submit_rootbit_vault(data||jsonb_build_object('elapsed_ms',elapsed_server,
      'seconds',elapsed_server/1000)) then return false; end if;
  update rootbit_beta.attempts set timed=true where id=attempt;
  update rootbit_beta.clocks set submission=attempt where ticket=token;
  return true;
end $$;
revoke all on function public.start_rootbit_clock(),public.finish_rootbit_clock(uuid,text),
  public.submit_rootbit_timed(jsonb,uuid) from public,anon,authenticated;
grant execute on function public.start_rootbit_clock(),public.finish_rootbit_clock(uuid,text),
  public.submit_rootbit_timed(jsonb,uuid) to anon;
create or replace function public.rootbit_vault_board()
returns table (rank_no bigint, nickname text, milliseconds integer)
language sql stable security definer set search_path='' as $$
  with best as (
    select distinct on (lower(public_alias)) public_alias, elapsed_ms
    from rootbit_beta.attempts
    where timed and public_alias is not null and challenge='vault-v1' and passed=3
      and received>now()-interval '90 days'
    order by lower(public_alias), elapsed_ms, received, id
  )
  select rank() over(order by elapsed_ms), public_alias::text, elapsed_ms
  from best order by elapsed_ms,lower(public_alias) limit 50
$$;
