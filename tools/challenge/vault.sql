-- Preserve the original counter records and accept a single contact for my-vault.
alter table rootbit_beta.attempts
  drop constraint attempts_challenge_check,
  drop constraint attempts_check1,
  add constraint attempts_challenge_check check (
    challenge='counter-v1' or
    (challenge='vault-v1' and username is null and (passed is null or passed<=3))
  ),
  add constraint attempts_contact_check check (
    case when consent then
      (challenge='vault-v1' or (username is not null and username ~ '[^[:space:]]'))
      and address is not null and channel is not null and (
        (channel='X' and address ~ '^@?[A-Za-z0-9_]{1,15}$') or
        (channel='Email' and address ~ '^[^[:space:]@]+@[^[:space:]@]+[.][^[:space:]@]+$'))
    else username is null and channel is null and address is null end
  );
