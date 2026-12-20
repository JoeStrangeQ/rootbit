use litesvm::LiteSVM;
use solana_account::Account;
use solana_address::Address;
use solana_instruction::{AccountMeta as Meta, Instruction};
use solana_keypair::Keypair;
use solana_signer::Signer;
use solana_transaction::Transaction;

fn account(owner: Address, data: Vec<u8>) -> Account {
    Account {
        owner,
        data,
        lamports: 10000000,
        rent_epoch: u64::MAX,
        ..Default::default()
    }
}
use std::str::FromStr;
fn number(vm: &LiteSVM, key: Address, offset: usize) -> u64 {
    u64::from_le_bytes(
        vm.get_account(&key).unwrap().data[offset..offset + 8]
            .try_into()
            .unwrap(),
    )
}
fn main() {
    let token = Address::from_str("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA").unwrap();
    let time = Address::from_str("SysvarC1ock11111111111111111111111111111111").unwrap();
    println!("program,cu,user_pays,user_receives,rejected");
    for (kind, name, n, payout) in [
        (1u64, "swap", 100u64, 90u64),
        (2, "liquidate", 800, 840),
        (2, "pyth", 800, 840),
        (3, "fill", 100, 10),
        (4, "stake", 100, 100),
    ] {
        let pid = Address::from([40 + kind as u8; 32]);
        let payer = Keypair::new();
        let user = Keypair::new();
        let [pay, receive, inbound, outbound, feed, provider] =
            std::array::from_fn(|_| Address::new_unique());
        let pool =
            Address::find_program_address(&[b"market", inbound.as_ref(), outbound.as_ref()], &pid)
                .0;
        let keys = [pool, pay, receive, inbound, outbound];
        let mut vm = LiteSVM::new();
        vm.warp_to_slot(100);
        let mut clock = vm.get_account(&time).unwrap();
        clock.data[32..40].copy_from_slice(&100i64.to_le_bytes());
        vm.set_account(time, clock).unwrap();
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join(format!("../../protocols/{name}.so"));
        vm.add_program(pid, &std::fs::read(path).unwrap()).unwrap();
        vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
        vm.airdrop(&user.pubkey(), 10000000).unwrap();
        let mut cases = vec![
            "unsigned",
            "zero",
            "slippage",
            "paused",
            "overflow",
            "wrong-vault",
            "wrong-mint",
            "wrong-authority",
        ];
        if kind == 2 {
            cases.extend([
                "stale",
                "future",
                "wide",
                "inactive",
                "healthy",
                "wrong-provider",
                "wrong-feed",
            ])
        }
        if kind == 3 {
            cases.push("dust")
        }
        if kind != 1 {
            cases.push("second-fails");
        }
        if name == "pyth" {
            cases.extend(["negative", "exponent", "discriminator", "truncated"]);
        }
        let rejected = cases.len();
        cases.push("valid");
        for case in cases {
            vm.expire_blockhash();
            let mut state = kind.to_le_bytes().to_vec();
            for k in [
                if case == "wrong-vault" { pay } else { inbound },
                outbound,
                if case == "wrong-feed" { pay } else { feed },
                provider,
            ] {
                state.extend(k.as_ref())
            }
            for x in [
                1000u64,
                if kind == 3 { 10 } else { 800 },
                0,
                (case == "paused") as u64,
            ] {
                state.extend(x.to_le_bytes())
            }
            vm.set_account(pool, account(pid, state)).unwrap();
            let oracle = [
                if case == "healthy" {
                    2000000u64
                } else {
                    1000000
                },
                if case == "wide" { 20000 } else { 0 },
                match case {
                    "future" => 101,
                    "stale" => 70,
                    _ => 99,
                },
                (case != "inactive") as u64,
            ];
            vm.set_account(
                feed,
                account(
                    if case == "wrong-provider" {
                        pid
                    } else {
                        provider
                    },
                    if name == "pyth" {
                        let mut d = vec![0u8; 134];
                        d[..8].copy_from_slice(&[34, 241, 35, 99, 157, 126, 244, 205]);
                        if case == "discriminator" {
                            d[0] ^= 1;
                        }
                        d[40] = oracle[3] as u8;
                        d[41..73].copy_from_slice(feed.as_ref());
                        d[73..81].copy_from_slice(
                            &if case == "negative" {
                                u64::MAX
                            } else {
                                oracle[0]
                            }
                            .to_le_bytes(),
                        );
                        d[81..89].copy_from_slice(&oracle[1].to_le_bytes());
                        d[89..93].copy_from_slice(
                            &if case == "exponent" { -8i32 } else { -6 }.to_le_bytes(),
                        );
                        d[93..101].copy_from_slice(&oracle[2].to_le_bytes());
                        if case == "truncated" {
                            d.pop();
                        }
                        d
                    } else {
                        oracle.into_iter().flat_map(u64::to_le_bytes).collect()
                    },
                ),
            )
            .unwrap();
            for (addr, owner, mint, amt) in [
                (pay, user.pubkey(), 7, 2000u64),
                (
                    receive,
                    user.pubkey(),
                    if case == "wrong-mint" { 9 } else { 8 },
                    0,
                ),
                (inbound, pool, 7, 1000),
                (
                    outbound,
                    if case == "wrong-authority" {
                        user.pubkey()
                    } else {
                        pool
                    },
                    8,
                    1000,
                ),
            ] {
                let mut d = vec![0; 165];
                d[..32].fill(mint);
                d[32..64].copy_from_slice(owner.as_ref());
                d[64..72].copy_from_slice(&amt.to_le_bytes());
                d[108] = 1;
                if case == "second-fails" && addr == outbound {
                    d[64..72].fill(0)
                }
                if case == "overflow" && addr == receive {
                    d[64..72].fill(255)
                }
                vm.set_account(addr, account(token, d)).unwrap();
            }
            let signed = case != "unsigned";
            let amount = match case {
                "zero" => 0,
                "dust" => 101,
                _ => n,
            };
            let ix = Instruction {
                program_id: pid,
                accounts: std::iter::once(Meta::new_readonly(user.pubkey(), signed))
                    .chain(keys.map(|k| Meta::new(k, false)))
                    .chain([feed, time, token].map(|k| Meta::new_readonly(k, false)))
                    .collect(),
                data: [
                    amount,
                    if case == "slippage" {
                        payout + 1
                    } else {
                        payout
                    },
                ]
                .into_iter()
                .flat_map(u64::to_le_bytes)
                .collect(),
            };
            let mut signers = vec![&payer];
            if signed {
                signers.push(&user)
            }
            let tx = Transaction::new_signed_with_payer(
                &[ix],
                Some(&payer.pubkey()),
                &signers,
                vm.latest_blockhash(),
            );
            let before = keys.map(|k| vm.get_account(&k));
            let result = vm.send_transaction(tx);
            if case != "valid" {
                let e = result.expect_err(&format!("{case} {name}"));
                if case == "second-fails" {
                    assert_eq!(
                        e.meta
                            .logs
                            .iter()
                            .filter(|s| s.starts_with(&format!("Program {token} invoke")))
                            .count(),
                        2,
                        "{e:?}"
                    )
                }
                assert_eq!(keys.map(|k| vm.get_account(&k)), before);
                continue;
            }
            let meta = result.unwrap_or_else(|e| panic!("{name} {e:?}"));
            assert_eq!(
                [pay, receive, inbound, outbound].map(|k| number(&vm, k, 64)),
                [2000 - n, payout, 1000 + n, 1000 - payout]
            );
            assert_eq!(
                number(&vm, pool, 136),
                match kind {
                    2 => 160,
                    3 => 990,
                    4 => 1100,
                    _ => 1000,
                }
            );
            if kind == 2 {
                assert_eq!(number(&vm, pool, 144), 0)
            }
            println!(
                "{name},{},{n},{payout},{rejected}",
                meta.compute_units_consumed
            );
        }
    }
}
