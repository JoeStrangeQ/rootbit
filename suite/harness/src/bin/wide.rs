// Cross-check emitted sBPF against Rust's checked arithmetic on full-width values.
use litesvm::LiteSVM;
use solana_account::{Account, ReadableAccount};
use solana_address::Address;
use solana_instruction::{AccountMeta, Instruction};
use solana_keypair::Keypair;
use solana_signer::Signer;
use solana_transaction::Transaction;

fn main() {
    let mut seed = 170128u64;
    let mut next = || {
        seed ^= seed << 13;
        seed ^= seed >> 7;
        seed ^= seed << 17;
        seed as u128
    };
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let key = Address::new_unique();
    for op in [
        "add",
        "sub",
        "mul",
        "div",
        "rem",
        "muldiv",
        "muldiv_up",
        "muldiv_strict",
        "pow_scaled",
    ] {
        let mut vm = LiteSVM::new().with_sigverify(false);
        vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
        vm.add_program(pid, &std::fs::read(format!("{op}.so")).unwrap())
            .unwrap();
        let mut success = 0;
        for i in 0..1000 {
            let mut a = next() << 64 | next();
            let mut b = next() << 64 | next();
            if matches!(op, "div" | "rem") && i % 2 == 0 {
                b >>= 64;
            }
            if op == "mul" && i % 2 == 0 {
                a >>= 64;
                b >>= 64;
            }
            let m = u64::MAX as u128;
            (a, b) = match i {
                0 => (u128::MAX, 0),
                1 => (u128::MAX, 1),
                2 => (m, m),
                3 => (u128::MAX, m),
                4 => (1 << 64, 1),
                5 => (0, u128::MAX),
                6 => (m, 1),
                7 => (1 << 64, 1 << 64),
                8 => (0, 1),
                9 => (1, u128::MAX),
                _ => (a, b),
            };
            let mut expected = match op {
                "add" => a.checked_add(b),
                "sub" => a.checked_sub(b),
                "mul" => a.checked_mul(b),
                "div" => a.checked_div(b),
                "rem" => a.checked_rem(b),
                _ => None,
            };
            let mut data = [a.to_le_bytes(), b.to_le_bytes()].concat();
            if op.starts_with("muldiv") || op == "pow_scaled" {
                let scale = 1_000_000_000_000_000_000u128;
                let (mut x, mut y, mut d) = (next(), next(), next());
                if i % 3 == 0 {
                    d = 1u128 << (i % 64);
                    x %= d;
                }
                if i % 3 == 1 {
                    d = (next() & ((1u128 << 32) - 1)) + 1;
                    y %= d;
                }
                (x, y, d) = match i {
                    0 => (m, m, m),
                    1 => (m, m, m - 1),
                    2 => (m, m, 0),
                    3 => (0, 1, 1),
                    4 => (1 << 63, 2, 1),
                    5 => (m, 1 << 32, 1 << 32),
                    6 => (m, m - 1, m),
                    7 => (m, 1 << 63, (1 << 63) + 1),
                    _ => (x, y, d),
                };
                expected = if op == "pow_scaled" {
                    x %= scale + 1;
                    y %= 65536;
                    match i {
                        0 => y = 0,
                        1 => y = 65536,
                        2 => x = scale + 1,
                        3 => {
                            x = scale;
                            y = 65535;
                        }
                        4 => {
                            x = 0;
                            y = 65535;
                        }
                        _ => (),
                    }
                    if x > scale || y > 65535 {
                        None
                    } else {
                        let (mut factor, mut base, mut n) = (scale, x, y);
                        while n > 0 {
                            if n % 2 == 1 {
                                factor = factor * base / scale;
                            }
                            base = base * base / scale;
                            n /= 2;
                        }
                        Some(factor)
                    }
                } else if d == 0 {
                    None
                } else {
                    match op {
                        "muldiv" => Some(x * y / d),
                        "muldiv_up" => Some((x * y).div_ceil(d)),
                        _ => (x * y).checked_sub(1).map(|n| n / d),
                    }
                    .filter(|&v| v <= m)
                };
                data = [x as u64, y as u64, d as u64]
                    .into_iter()
                    .flat_map(u64::to_le_bytes)
                    .collect();
            }
            vm.set_account(
                key,
                Account {
                    owner: pid,
                    data: vec![0xaa; 16],
                    lamports: 10000000,
                    rent_epoch: u64::MAX,
                    ..Default::default()
                },
            )
            .unwrap();
            let ix = Instruction {
                program_id: pid,
                accounts: vec![AccountMeta::new(key, false)],
                data,
            };
            let mut tx = Transaction::new_with_payer(&[ix], Some(&payer.pubkey()));
            tx.message.recent_blockhash = vm.latest_blockhash();
            let result = vm.simulate_transaction(tx);
            if let Some(x) = expected {
                let r = result.unwrap_or_else(|e| panic!("{op} {i} {a} {b} {e:?}"));
                let account = &r.post_accounts.iter().find(|p| p.0 == key).unwrap().1;
                assert_eq!(account.data(), x.to_le_bytes(), "{op} {i} {a} {b}");
                success += 1;
            } else {
                assert!(result.is_err(), "{op} {i} {a} {b}");
            }
        }
        println!("{op} {success} successes, {} rejections", 1000 - success);
    }
}
