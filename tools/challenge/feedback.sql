create schema rootbit_beta;
revoke all on schema rootbit_beta from public, anon, authenticated;
create table rootbit_beta.attempts (
  id uuid primary key,
  received timestamptz not null default now(),
  challenge text not null check (challenge='counter-v1'),
  seconds integer not null check(seconds between 0 and 604800),
  tries integer not null check(tries between 0 and 10000),
  hint boolean not null,
  passed integer check(passed between 0 and 6 and tries>0),
  rating integer not null check(rating between 1 and 10),
  comment varchar(350) not null,
  consent boolean not null,
  username varchar(50), channel text, address varchar(150),
  check (case when consent then
    username is not null and username ~ '[^[:space:]]' and address is not null
    and channel is not null and (
      (channel='X' and address ~ '^@?[A-Za-z0-9_]{1,15}$') or
      (channel='Email' and address ~ '^[^[:space:]@]+@[^[:space:]@]+[.][^[:space:]@]+$'))
    else username is null and channel is null and address is null end)
);
alter table rootbit_beta.attempts enable row level security;
revoke all on rootbit_beta.attempts from public, anon, authenticated;
create index attempts_received on rootbit_beta.attempts(received);

create function public.submit_rootbit_attempt(data jsonb) returns boolean
language plpgsql security definer set search_path='' as $$
declare
  fields constant text[] := array['id','challenge','seconds','tries','hint','passed',
    'rating','comment','consent','username','channel','address'];
begin
  if data is null or jsonb_typeof(data)<>'object' or octet_length(data::text)>5000
    or not (data ?& fields) or data-fields <> '{}'::jsonb
    or jsonb_typeof(data->'hint') <> 'boolean'
    or jsonb_typeof(data->'consent') <> 'boolean'
    or jsonb_typeof(data->'comment') <> 'string'
    or exists(select from unnest(array['seconds','tries','rating']) k
              where jsonb_typeof(data->k)<>'number')
    or jsonb_typeof(data->'passed') not in ('number','null')
    or jsonb_typeof(data->'username') not in ('string','null')
    then return false; end if;
  perform pg_advisory_xact_lock(174039505);
  if (select count(*) from rootbit_beta.attempts where received>now()-interval '1 minute')>=60
    then return false; end if;
  insert into rootbit_beta.attempts(id,challenge,seconds,tries,hint,passed,rating,comment,
                                    consent,username,channel,address)
  values ((data->>'id')::uuid,data->>'challenge',(data->>'seconds')::integer,
          (data->>'tries')::integer,(data->>'hint')::boolean,(data->>'passed')::integer,
          (data->>'rating')::integer,data->>'comment',(data->>'consent')::boolean,
          data->>'username',data->>'channel',data->>'address')
  on conflict (id) do nothing;
  return true;
exception when data_exception or integrity_constraint_violation then return false;
end $$;
revoke all on function public.submit_rootbit_attempt(jsonb) from public, anon, authenticated;
grant execute on function public.submit_rootbit_attempt(jsonb) to anon;
