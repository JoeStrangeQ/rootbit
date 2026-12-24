-- Existing rows stay private. The existing expiry job also removes these fields.
alter table rootbit_beta.attempts
  add column wallet varchar(44),
  add column public_alias varchar(20),
  add column elapsed_ms integer,
  add constraint wallet_contact check (wallet is null or
    (challenge='vault-v1' and consent and wallet ~ '^[1-9A-HJ-NP-Za-km-z]{32,44}$')),
  add constraint leaderboard_entry check (
    (public_alias is null and elapsed_ms is null) or
    (public_alias is not null and public_alias ~ '^[A-Za-z0-9_]{3,20}$'
      and lower(public_alias) is distinct from lower(ltrim(address,'@'))
      and challenge='vault-v1' and passed is not distinct from 3 and tries>0
      and elapsed_ms is not null and elapsed_ms between 1 and 604800999
      and elapsed_ms/1000=seconds));

create function public.submit_rootbit_vault(data jsonb) returns boolean
language plpgsql security definer set search_path='' as $$
declare
  attempt uuid;
  w text := data->>'wallet';
  digits constant text := '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
  n numeric := 0;
  zeros integer;
begin
  if data is null or jsonb_typeof(data)<>'object' or octet_length(data::text)>5000
    or data->>'challenge' is distinct from 'vault-v1'
    or not (data ?& array['wallet','alias','publish','elapsed_ms'])
    or jsonb_typeof(data->'wallet') not in ('null','string')
    or not ((data->'publish'='true'::jsonb and jsonb_typeof(data->'alias')='string'
             and jsonb_typeof(data->'elapsed_ms')='number')
         or (data->'publish'='false'::jsonb and data->'alias'='null'::jsonb
             and data->'elapsed_ms'='null'::jsonb))
    then return false; end if;
  if w is not null then
    if length(w) not between 32 and 44 then return false; end if;
    zeros := length(w)-length(ltrim(w,'1'));
    for i in 1..length(w) loop
      if strpos(digits,substr(w,i,1))=0 then return false; end if;
      n := n*58+strpos(digits,substr(w,i,1))-1;
    end loop;
    while n>0 loop
      zeros := zeros+1;
      n := div(n,256);
    end loop;
    if zeros<>32 then return false; end if;
  end if;
  attempt := (data->>'id')::uuid;
  perform pg_advisory_xact_lock(174039505);
  if exists(select from rootbit_beta.attempts where id=attempt) then
    -- Replays must never publish or modify a previously private submission.
    return true;
  end if;
  if not public.submit_rootbit_attempt(data-array['wallet','alias','publish','elapsed_ms'])
    then return false; end if;
  update rootbit_beta.attempts set wallet=w,public_alias=data->>'alias',
    elapsed_ms=(data->>'elapsed_ms')::integer where id=attempt;
  return found;
exception when data_exception or integrity_constraint_violation then return false;
end $$;

create function public.rootbit_vault_board()
returns table (rank_no bigint, nickname text, milliseconds integer)
language sql stable security definer set search_path='' as $$
  with best as (
    select distinct on (lower(public_alias)) public_alias, elapsed_ms
    from rootbit_beta.attempts
    where public_alias is not null and challenge='vault-v1' and passed=3
      and received>now()-interval '90 days'
    order by lower(public_alias), elapsed_ms, received, id
  )
  select rank() over(order by elapsed_ms), public_alias::text, elapsed_ms
  from best order by elapsed_ms,lower(public_alias) limit 50
$$;
revoke all on function public.submit_rootbit_vault(jsonb), public.rootbit_vault_board() from public, anon, authenticated;
grant execute on function public.submit_rootbit_vault(jsonb), public.rootbit_vault_board() to anon;
