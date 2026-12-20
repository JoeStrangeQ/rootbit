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
use solana_account::ReadableAccount;
fn oracle(g: &str, op: u64, x: u64, y: u64, z: u64, [a, b, c, d]: [u64; 4]) -> Option<[u64; 4]> {
    if x == 0 || [x, y, z, a, b, c, d].into_iter().max()? > 1000000 {
        return None;
    }
    match (g, op) {
        ("amm", 0 | 1) if a * b > 0 && y > 0 => {
            let (i, j) = if op == 0 { (a, b) } else { (b, a) };
            let out = (j as u128 * 997 * x as u128 / (i as u128 * 1000 + 997 * x as u128)) as u64;
            if out < y {
                return None;
            }
            let fee = x * 3 / 1000;
            let n = if op == 0 {
                [a + x, b - out, c + fee, d]
            } else {
                [a - out, b + x, c, d + fee]
            };
            assert!(n[0] * n[1] >= a * b);
            Some(n)
        }
        ("staking", _) if z >= c => {
            let due = b + a * (z - c) / 1000;
            match op {
                0 => Some([a + x, due, z, d]),
                1 => Some([a.checked_sub(x)?, due, z, d]),
                2 => Some([a, due.checked_sub(x)?, z, d.checked_sub(x)?]),
                _ => None,
            }
        }
        ("lending", 0) => Some([a + x, b.checked_sub(x)?, c, d]),
        ("lending", 1) if c + x <= a / 2 => Some([a, b, c + x, d.checked_sub(x)?]),
        ("lending", 2) => Some([a, b, c.checked_sub(x)?, d + x]),
        ("lending", 3) if x + c * 2 <= a => Some([a - x, b + x, c, d]),
        ("book", 0) if b + d == 0 && y > 0 => Some([y, x, c, d]),
        ("book", 1) if b != 0 && d == 0 && y > a => Some([a, b, y, x]),
        ("book", 2) if a <= y && x < b => Some([a, b - x, c, d]),
        ("book", 3) if a <= y && x == b => Some([c, d, 0, 0]),
        ("book", 4) if (x, y) == (d, c) => Some([a, b, 0, 0]),
        _ => None,
    }
}
fn main() {
    let count = std::env::args()
        .nth(1)
        .unwrap_or("16".into())
        .parse::<usize>()
        .unwrap();
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let signer = Keypair::new();
    let key = signer.pubkey();
    let mut seed = 0x8b12aa57u64;
    let mut draw = || {
        seed ^= seed << 13;
        seed ^= seed >> 7;
        seed ^= seed << 17;
        seed % 1000001
    };
    println!("group,cases,accepted,rejected,implementations");
    for (g, ops) in [("amm", 2), ("staking", 3), ("lending", 4), ("book", 5)] {
        let mut vms = vec![];
        for imp in [
            "rootbit",
            "assembly",
            "c",
            "rust",
            "pinocchio",
            "quasar",
            "lean",
            "typesol",
            "anchor",
        ] {
            let mut vm = LiteSVM::new();
            vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
            vm.add_program(pid, &std::fs::read(format!("bin/{imp}/{g}.so")).unwrap())
                .unwrap();
            vms.push((imp, vm));
        }
        let mut ok = 0;
        for i in 0..count {
            let mut s = [draw(), draw(), draw(), draw()];
            let op = i as u64 % ops;
            let (mut x, mut y, z) = (draw(), draw(), draw());
            if i % 7 == 0 {
                x = 0
            } else if i % 11 == 0 {
                x = 1000001
            } else if i % 13 == 0 {
                x = u64::MAX
            } else if i % 2 == 0 {
                match g {
                    "amm" => {
                        y = 1;
                    }
                    "staking" => {
                        s[2] = 0;
                    }
                    "lending" => {
                        x = 1;
                        s[2] = 1;
                    }
                    _ => {
                        s = [1, 100, 2, 500];
                        y = 3;
                        match op {
                            0 => s = [0; 4],
                            1 => s[3] = 0,
                            2 => x = 10,
                            3 => x = 100,
                            _ => {
                                x = 500;
                                y = 2
                            }
                        }
                    }
                }
            }
            let expected = oracle(g, op, x, y, z, s);
            if expected.is_some() {
                ok += 1
            }
            let bytes = |state: [u64; 4]| {
                std::iter::once(42u64)
                    .chain(state)
                    .flat_map(u64::to_le_bytes)
                    .collect::<Vec<_>>()
            };
            let ix = Instruction {
                program_id: pid,
                accounts: vec![Meta::new(key, true)],
                data: std::iter::once(1)
                    .chain([op, x, y, z].into_iter().flat_map(u64::to_le_bytes))
                    .collect(),
            };
            for (imp, vm) in &mut vms {
                vm.set_account(key, account(pid, bytes(s))).unwrap();
                let tx = Transaction::new_signed_with_payer(
                    &[ix.clone()],
                    Some(&payer.pubkey()),
                    &[&payer, &signer],
                    vm.latest_blockhash(),
                );
                let result = vm.simulate_transaction(tx);
                let actual = result.ok().map(|r| {
                    r.post_accounts
                        .iter()
                        .find(|p| p.0 == key)
                        .unwrap()
                        .1
                        .data()
                        .to_vec()
                });
                assert_eq!(
                    actual,
                    expected.map(bytes),
                    "{imp} {g} {op} {x} {y} {z} {s:?}"
                );
            }
        }
        println!("{g},{count},{ok},{},9", count - ok);
    }
}
