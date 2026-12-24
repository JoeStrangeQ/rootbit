begin;
set local role anon;
do $$
declare
  p jsonb := '{"id":"ed78b630-1d1b-4517-8f50-11338bd2a746","challenge":"counter-v1",
    "seconds":150,"tries":2,"hint":false,"passed":6,"rating":9,"comment":"fixture",
    "consent":false,"username":null,"channel":null,"address":null}';
begin
  if not public.submit_rootbit_attempt(p) or not public.submit_rootbit_attempt(p)
    or public.submit_rootbit_attempt(p||'{"rating":0}')
    or public.submit_rootbit_attempt(p||'{"source":"private"}')
    or public.submit_rootbit_attempt(p||'{"address":"@fixture"}')
    or public.submit_rootbit_attempt(p||'{"consent":true}')
    or not public.submit_rootbit_attempt(p||'{"id":"c4805610-19a8-414c-a680-9ba918068b60","username":"fixture","channel":"X","address":"@fixture","consent":true}')
    then raise exception 'unexpected validation result'; end if;
  begin
    perform 1 from rootbit_beta.attempts limit 1;
    raise exception 'unexpected read access';
  exception when insufficient_privilege then null;
  end;
end $$;
reset role;
do $$ begin
  if (select count(*) from rootbit_beta.attempts where comment='fixture')<>2
    then raise exception 'duplicate'; end if;
end $$;
rollback;
