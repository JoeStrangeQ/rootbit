select cron.schedule('rootbit-vault-clock-expiry','*/10 * * * *',
  $$delete from rootbit_beta.clocks where started<=now()-interval '2 hours'$$);
