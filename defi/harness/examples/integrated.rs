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
    println!("implementation,action,seed,bump,amount,payout,cu,bytes");
    for imp in std::env::args().skip(1) {
        let mut vm = LiteSVM::new();
        let payer = Keypair::new_from_array([19; 32]);
        // Cover transaction fees for the 50,000-case signed stress replay.
        vm.airdrop(&payer.pubkey(), 10_000_000_000).unwrap();
        let liquidation = std::env::var_os("ROOTBIT_LIQUIDATION").is_some() && imp == "rootbit";
        for (i, g) in ["swap", "stake", "repay", "fill", "liquidate"]
            .iter()
            .take(if liquidation { 5 } else { 4 })
            .enumerate()
        {
            let pid = Address::from([43 + i as u8; 32]);
            let elf = std::fs::read(format!("bin/{imp}/{g}.so")).unwrap();
            vm.add_program(pid, &elf).unwrap();
            let samples: Vec<(u32, u64, u64, u64, u64)> = match std::env::var("ROOTBIT_CASES") {
                Ok(path) => std::fs::read_to_string(path)
                    .unwrap()
                    .lines()
                    .skip(1)
                    .filter_map(|line| {
                        let mut cols = line.split(',');
                        if cols.next() != Some(*g) {
                            return None;
                        }
                        let mut next = || cols.next().unwrap().parse::<u64>().unwrap();
                        Some((next().try_into().unwrap(), next(), next(), next(), next()))
                    })
                    .collect(),
                Err(_) => (9..=11)
                    .map(|k| (k, 1000 * (k - 8) as u64, 100000, 180000, 50000))
                    .collect(),
            };
            assert!(!samples.is_empty());
            for (seed, n, x, y, v) in samples {
                let mut bytes = [seed as u8; 32];
                if seed > 255 {
                    bytes[..4].copy_from_slice(&seed.to_le_bytes());
                }
                let user = Keypair::new_from_array(bytes);
                let a = user.pubkey();
                vm.airdrop(&a, 10_000_000).unwrap();
                let (s, bump) = Address::find_program_address(&[b"vault", a.as_ref()], &pid);
                let [c, e, d, f] = [61, 62, 63, 64].map(|b| Address::from([b; 32]));

                let (q, next) = match i {
                    0 => (y * n * 997 / (x * 1000 + n * 997), v + n * 3 / 1000),
                    1 => (n * v / x, v + n * v / x),
                    2 => (n * y / v, v - n),
                    4 => (n * 105 / 100, v - n),
                    _ => (n / 10, v - n / 10),
                };
                for case in [
                    "slippage",
                    "second",
                    "wrong_pda",
                    "wrong_mint",
                    "unsigned",
                    "zero",
                    "healthy",
                    "overclose",
                    "valid",
                ] {
                    if i != 4 && matches!(case, "healthy" | "overclose") {
                        continue;
                    }
                    let debt = match case {
                        "healthy" => y * 80 / 100,
                        "overclose" => v,
                        _ => v,
                    };
                    let s = if case == "wrong_pda" {
                        Address::from([71; 32])
                    } else {
                        s
                    };
                    let mut state = 43u64.to_le_bytes().to_vec();
                    state.extend(a.as_ref());
                    state.extend(debt.to_le_bytes());
                    state.extend(c.as_ref());
                    state.extend(d.as_ref());
                    vm.set_account(s, account(pid, state)).unwrap();
                    for (k, m, owner, amount) in [
                        (c, 7, s, x),
                        (e, 7, a, if case == "overclose" { v } else { 20000 }),
                        (d, 8, s, y),
                        (f, 8, a, 50),
                    ] {
                        let mut data = vec![0; 165];
                        data[..32].fill(if case == "wrong_mint" && k == f { 9 } else { m });
                        data[32..64].copy_from_slice(owner.as_ref());
                        data[64..72].copy_from_slice(&amount.to_le_bytes());
                        data[108] = 1;
                        if case == "second" && k == d {
                            // A native token source with insufficient lamports makes the second CPI fail.
                            data[109..113].copy_from_slice(&1u32.to_le_bytes());
                        }
                        let mut acc = account(token, data);
                        if case == "second" && k == d {
                            acc.lamports = 1;
                        }
                        vm.set_account(k, acc).unwrap();
                    }
                    let keys = [s, c, e, d, f];
                    let before = keys.map(|k| vm.get_account(&k).unwrap());
                    vm.expire_blockhash();
                    let ix = Instruction {
                        program_id: pid,
                        accounts: vec![
                            Meta::new_readonly(a, case != "unsigned"),
                            Meta::new(s, false),
                            Meta::new(c, false),
                            Meta::new(e, false),
                            Meta::new(d, false),
                            Meta::new(f, false),
                            Meta::new_readonly(token, false),
                        ],
                        data: [
                            1,
                            if case == "zero" {
                                0
                            } else if case == "overclose" {
                                v / 2 + 1
                            } else {
                                n
                            },
                            q + u64::from(case == "slippage"),
                        ]
                        .into_iter()
                        .flat_map(u64::to_le_bytes)
                        .collect(),
                    };
                    let tx = Transaction::new_signed_with_payer(
                        &[ix],
                        Some(&payer.pubkey()),
                        if case == "unsigned" {
                            vec![&payer]
                        } else {
                            vec![&payer, &user]
                        }
                        .as_slice(),
                        vm.latest_blockhash(),
                    );
                    let result = vm.send_transaction(tx);
                    let calls = |logs: &Vec<String>| {
                        logs.iter()
                            .filter(|l| l.starts_with(&format!("Program {token} invoke [2]")))
                            .count()
                    };
                    if case != "valid" {
                        let err = result.unwrap_err();
                        if case == "second" {
                            assert_eq!(calls(&err.meta.logs), 2, "{imp} {g} {err:?}");
                        }
                        assert_eq!(before, keys.map(|k| vm.get_account(&k).unwrap()));
                        continue;
                    }
                    let meta = result.unwrap_or_else(|err| panic!("{imp} {g} {err:?}"));
                    assert_eq!(calls(&meta.logs), 2);
                    assert_eq!(number(&vm, s, 40), next);
                    assert_eq!(
                        [c, e, d, f].map(|k| number(&vm, k, 64)),
                        [x + n, 20000 - n, y - q, 50 + q]
                    );
                    println!(
                        "{imp},{g},{seed},{bump},{n},{q},{},{}",
                        meta.compute_units_consumed,
                        elf.len()
                    );
                }
            }
        }
    }
}
