-- Substitute the base64 build of the official starter before running.
begin;
set local role anon;
do $$
declare
  p jsonb := jsonb_build_object('id',gen_random_uuid(),'challenge','vault-v1',
    'seconds',0,'tries',1,'hint',false,'passed',3,'rating',8,'comment','',
    'consent',false,'username',null,'channel',null,'address',null,
    'wallet',null,'alias','TimerFixture','publish',true);
  t uuid := public.start_rootbit_clock();
  ms integer;
  b text := '__REFERENCE_ELF__';
begin
  if t is null or has_function_privilege('anon','public.submit_rootbit_vault(jsonb)','execute')
    or has_schema_privilege('anon','rootbit_beta','usage')
    or public.submit_rootbit_timed(p,t)
    or public.finish_rootbit_clock(t,repeat('A',608)) is not null
    then raise exception 'clock preconditions'; end if;
  perform pg_sleep(0.012);
  ms:=public.finish_rootbit_clock(t,b);
  if ms is null or ms<10 or public.finish_rootbit_clock(t,b) is not null
    or public.submit_rootbit_timed(p||'{"elapsed_ms":1}',t)
    or public.submit_rootbit_timed(p||'{"passed":null}',t)
    or not public.submit_rootbit_timed(p,t)
    or not public.submit_rootbit_timed(p,t)
    or public.submit_rootbit_timed(p||jsonb_build_object('id',gen_random_uuid()),t)
    or not public.submit_rootbit_timed(p||jsonb_build_object('id',gen_random_uuid(),
       'publish',false,'alias',null),null)
    then raise exception 'timing or single use'; end if;
  if not exists(select from public.rootbit_vault_board() where nickname='TimerFixture' and milliseconds=ms)
    then raise exception 'server time missing'; end if;
end $$;
reset role;
do $$ declare t uuid:=public.start_rootbit_clock();
begin
  update rootbit_beta.clocks set started=now()-interval '61 minutes' where ticket=t;
  if public.finish_rootbit_clock(t,'__REFERENCE_ELF__') is not null then raise exception 'expired'; end if;
end $$;
rollback;
