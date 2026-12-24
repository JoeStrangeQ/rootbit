begin;
set local role anon;
do $$
declare
  p jsonb := jsonb_build_object('id',gen_random_uuid(),'challenge','vault-v1',
    'seconds',4,'tries',1,'hint',false,'passed',3,'rating',8,'comment','',
    'consent',true,'username',null,'channel','X','address','@fixture',
    'wallet',repeat('1',32),'alias','Alpha','publish',true,'elapsed_ms',4210);
begin
  if public.submit_rootbit_vault(p||'{"publish":false}')
    or public.submit_rootbit_vault(p||'{"passed":null}')
    or public.submit_rootbit_vault(p||'{"passed":2}')
    or public.submit_rootbit_vault(p||'{"alias":"fixture"}')
    or public.submit_rootbit_vault(p||'{"elapsed_ms":19}')
    or public.submit_rootbit_vault(p||jsonb_build_object('wallet',repeat('1',33)))
    or public.submit_rootbit_vault(p||'{"consent":false,"channel":null,"address":null}')
    or not public.submit_rootbit_vault(p)
    or not public.submit_rootbit_vault(p||'{"alias":"Changed"}')
    or not public.submit_rootbit_vault(p||jsonb_build_object('id',gen_random_uuid(),'alias','alpha','elapsed_ms',4100))
    or not public.submit_rootbit_vault(p||jsonb_build_object('id',gen_random_uuid(),'alias','Beta','elapsed_ms',4100))
    or not public.submit_rootbit_vault(p||jsonb_build_object('id',gen_random_uuid(),'alias','Third'))
    or not public.submit_rootbit_vault(p||jsonb_build_object('id',gen_random_uuid(),'alias',null,'publish',false,'elapsed_ms',null))
    then raise exception 'unexpected validation'; end if;
  if (select string_agg(rank_no||nickname||milliseconds,',' order by rank_no,lower(nickname))
      from public.rootbit_vault_board()) is distinct from '1alpha4100,1Beta4100,3Third4210'
    then raise exception 'unexpected ranking'; end if;
end $$;
rollback;
