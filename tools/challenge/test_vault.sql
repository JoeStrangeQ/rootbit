begin;
set local role anon;
do $$
declare
  p jsonb := jsonb_build_object('id',gen_random_uuid(),'challenge','vault-v1',
    'seconds',123,'tries',1,'hint',false,'passed',3,'rating',8,'comment','',
    'consent',true,'username',null,'channel','X','address','@fixture');
begin
  if public.submit_rootbit_attempt(p||'{"consent":false}')
    or public.submit_rootbit_attempt(p||'{"username":"extra"}')
    or public.submit_rootbit_attempt(p||'{"passed":6}')
    or public.submit_rootbit_attempt(p||'{"channel":"Email"}')
    or not public.submit_rootbit_attempt(p)
    or not public.submit_rootbit_attempt(p||jsonb_build_object('id',gen_random_uuid(),
       'channel','Email','address','test@example.org'))
    or not public.submit_rootbit_attempt(p||jsonb_build_object('id',gen_random_uuid(),
       'consent',false,'channel',null,'address',null))
    then raise exception 'unexpected my-vault validation result'; end if;
end $$;
rollback;
