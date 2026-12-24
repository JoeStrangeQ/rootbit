-- Requires pg_cron. Install before collecting feedback.
select cron.schedule('rootbit-beta-expiry','17 * * * *',
  $$delete from rootbit_beta.attempts where received <= now() - interval '89 days 23 hours'$$);
