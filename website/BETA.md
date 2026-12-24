# Browser Challenge

The original dev6 my-vault starter at /beta/ runs in a worker. The timer starts on Start. The browser builds, simulates 21 → 42 and verifies the 456-byte ELF digest from the kit. Apply vault.sql after feedback.sql. An optional X handle or email goes in address only with explicit consent. The public card excludes source and feedback. Browser scores are self-reported and never count toward the D01 CLI study.

# First-project study operations

The static route lives in docs/beta/cli/. The Astro publisher preserves standalone routes. Run `node tools/beta-check.mjs` for local fixtures. The page imports the CSV in memory and opens a GitHub issue draft after explicit consent. Only the participant decides whether to submit. All submitted fields and the GitHub username will be public.

## Review one attempt

1. Confirm the participant is new, ran the dev6 kit and has not participated under another account. Confirm the elapsed time includes retries, record help honestly and include genuine failures. Reject synthetic data and duplicate attempts. Never execute uploaded material or ask for personal data.
2. Confirm the issue has the original form structure. From the owner account, copy the single line beginning with `D01 approved` including the entire digest from the rendered issue into its own comment, without formatting. Do this only after verifying the response. Apply the **d01-reviewed** label. Remove the label to withdraw an approval.
3. Check https://rootbit.org/beta/cli/#results after GitHub refreshes. An edited response needs a matching approval. If a participant amends data, review again. Prior approval only covers exactly the prior answers. Count the earliest eligible issue per GitHub account. Reviewers are responsible for confirming one human per attempt.

Only approved responses are aggregated. The dashboard reads issues in creation order and stops after ten eligible accounts. It ignores PRs, bots, incomplete forms, unlabelled issues and non-owner comments. The SHA-256 identifies a specific set of answers. It cannot prove the participant ran the test. If GitHub is unavailable or a result page is truncated, the dashboard shows an unavailable state. Public GitHub API limits apply.

The study needs 5–10 new developers. Check completion ≥90%, successful attempts below 300 seconds ≥80%, unaided successes ≥80%, and mean ease ≥8/10. Use all reviewed first attempts as the denominator. A time of 300 seconds misses the speed target. Do not close D01 automatically.

## Optional my-vault leaderboard

Apply tools/challenge/leaderboard.sql after vault.sql. Run test_board.sql in a disposable empty database after test_vault.sql. The tests roll back. The original expiry job removes the new data together with its attempt.

The public board shows up to 50 opted-in aliases, ranked by minimum elapsed milliseconds per case-insensitive alias. Equal times share rank. The 90-day window includes compiler loading on the participant's device. Only server-timed attempts are ranked. Aliases are unreserved and wallet ownership is unverified. Do not use this board for payouts or D01 validation. The optional Solana public address requires contact consent. No wallet connection, signature, third-party wallet lookup or public contact listing is involved.

## Server clock

Apply clock.sql after leaderboard.sql and clock_expiry.sql with pg_cron enabled. Check test_clock.sql in an empty database with the base64 of the reference ELF substituted for __REFERENCE_ELF__. Never persist test participants.

Start requests a random ticket before the compiler loads. The server measures the interval between issuing the ticket and receiving the exact public dev6 ELF within one hour. Only builds matching the public digest locally are sent. No source, contact or wallet is needed for timing. A ticket can book one result within two hours of issue. Anonymous timing rows expire on a ten-minute schedule after two hours. The separate 90-day retention applies to submitted feedback. Previous client times remain private.

The browser cannot choose the ranked milliseconds. The reference ELF is public and reproducible, so this does not attest to live compilation, identity, human activity or fair network conditions. Never use these times alone for rewards. Network failure permits unranked practice.
