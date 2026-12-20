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
fn main() {
    let token = Address::from_str("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA").unwrap();
    let pid = Address::from([42; 32]);
    let payer = Keypair::new_from_array([9; 32]);
    let market = Keypair::new_from_array([10; 32]);
    let key = market.pubkey();
    let wallets = [
        Address::new_unique(),
        Address::new_unique(),
        Address::new_unique(),
        Address::new_unique(),
    ];
    println!("impl,group,action,scale,program_cu,settled_cu,bytes");
    for imp in std::env::args().skip(1) {
        let mut vm = LiteSVM::new();
        vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
        let programs = [Address::from([43; 32]), Address::from([45; 32])];
        let vaults = programs
            .map(|id| Address::find_program_address(&[b"vault", payer.pubkey().as_ref()], &id).0);
        let vault = std::fs::read(format!("../bench/bin/{imp}/vault.so")).unwrap();
        for id in programs {
            vm.add_program(id, &vault).unwrap();
        }
        let routed = std::env::var_os("ROOTBIT_ROUTED").is_some();
        let mut last = String::new();
        let mut size = 0;
        let mut balances = [0u64; 4];
        for line in include_str!("../../vectors.csv").lines() {
            let t: Vec<_> = line.split(',').collect();
            let g = t[0];
            let nums: Vec<i64> = t[2..].iter().map(|s| s.parse().unwrap()).collect();
            let n = |i: usize| nums[i] as u64;
            let data = |start: usize| {
                [42, n(start), n(start + 1), n(start + 2), n(start + 3)]
                    .into_iter()
                    .flat_map(u64::to_le_bytes)
                    .collect::<Vec<_>>()
            };
            let router = Address::from(
                [match g {
                    "amm" => 50,
                    "staking" => 51,
                    "lending" => 52,
                    "book" => 53,
                    _ => unreachable!(),
                }; 32],
            );
            if last != g {
                if routed {
                    vm.add_program(router, &std::fs::read("router.so").unwrap())
                        .unwrap();
                }
                let elf = std::fs::read(format!("bin/{imp}/{g}.so")).unwrap();
                size = elf.len() + vault.len();
                vm.add_program(pid, &elf).unwrap();
                last = g.into();
            }
            let first = matches!(t[1], "swap_a" | "stake" | "deposit" | "place");
            if first {
                vm.set_account(key, account(pid, data(5))).unwrap();
                balances = match g {
                    "amm" => [1000000, n(5), 1000000, n(6)],
                    "staking" => [1000000, n(5), 0, n(8)],
                    "lending" => [n(6), n(5), 0, n(8)],
                    "book" => [1000000, 0, 1000000, 0],
                    _ => unreachable!(),
                };
                for i in 0..2 {
                    let mut state = vec![0; 112];
                    state[0] = 43;
                    state[8..40].copy_from_slice(payer.pubkey().as_ref());
                    state[40..48].copy_from_slice(&balances[2 * i + 1].to_le_bytes());
                    state[48..80].copy_from_slice(wallets[2 * i + 1].as_ref());
                    vm.set_account(vaults[i], account(programs[i], state))
                        .unwrap();
                }
                for (j, addr) in wallets.iter().enumerate() {
                    let mut d = vec![0; 165];
                    d[..32].fill(8 + (j / 2) as u8);
                    d[32..64].copy_from_slice(
                        if j % 2 == 0 {
                            payer.pubkey()
                        } else {
                            vaults[j / 2]
                        }
                        .as_ref(),
                    );
                    d[64..72].copy_from_slice(&balances[j].to_le_bytes());
                    d[108] = 1;
                    vm.set_account(*addr, account(token, d)).unwrap();
                }
            }
            assert_eq!(vm.get_account(&key).unwrap().data, data(5), "{imp} {line}");
            let ix = |x: u64, y: u64, signed| Instruction {
                program_id: pid,
                accounts: vec![Meta::new(key, signed)],
                data: std::iter::once(1)
                    .chain([n(1), x, y, n(4)].into_iter().flat_map(u64::to_le_bytes))
                    .collect(),
            };
            vm.expire_blockhash();
            let hash = vm.latest_blockhash();
            let tx = |ins: &[Instruction], signed: bool| {
                let mut keys = vec![&payer];
                if signed {
                    keys.push(&market)
                }
                Transaction::new_signed_with_payer(ins, Some(&payer.pubkey()), &keys, hash)
            };
            assert!(
                vm.simulate_transaction(tx(&[ix(n(15), n(16), true)], true))
                    .is_err(),
                "{imp} accepted bad {line}"
            );
            if first {
                assert!(
                    vm.simulate_transaction(tx(&[ix(n(2), n(3), false)], false))
                        .is_err(),
                    "{imp} unsigned"
                );
            }
            let mut instructions = vec![ix(n(2), n(3), true)];
            let bare = vm
                .simulate_transaction(tx(&instructions, true))
                .unwrap_or_else(|e| panic!("{imp} {line} {e:?}"))
                .meta
                .compute_units_consumed;
            let transfer = |j: usize, amount: u64| Instruction {
                program_id: programs[j / 2],
                accounts: vec![
                    Meta::new_readonly(payer.pubkey(), true),
                    Meta::new(vaults[j / 2], false),
                    Meta::new(wallets[j | 1], false),
                    Meta::new(wallets[j & !1], false),
                    Meta::new_readonly(token, false),
                ],
                data: [1 + (j % 2) as u64, amount]
                    .into_iter()
                    .flat_map(u64::to_le_bytes)
                    .collect(),
            };
            for i in 0..2 {
                let flow = nums[13 + i];
                if flow == 0 {
                    continue;
                }
                let j = i * 2 + usize::from(flow < 0);
                let amt = flow.unsigned_abs();
                instructions.push(transfer(j, amt));
                balances[j] -= amt;
                balances[j ^ 1] += amt;
            }
            let legs = instructions.len() - 1;
            if routed {
                let mut accounts = vec![
                    Meta::new_readonly(pid, false),
                    Meta::new(key, true),
                    Meta::new_readonly(payer.pubkey(), true),
                    Meta::new_readonly(token, false),
                ];
                for i in 0..2 {
                    accounts.extend([
                        Meta::new_readonly(programs[i], false),
                        Meta::new(vaults[i], false),
                        Meta::new(wallets[2 * i + 1], false),
                        Meta::new(wallets[2 * i], false),
                    ]);
                }
                instructions = vec![Instruction {
                    program_id: router,
                    accounts,
                    data: instructions[0].data.clone(),
                }];
                let mut invalid = instructions.clone();
                invalid[0].data = ix(n(15), n(16), true).data;
                assert!(vm.simulate_transaction(tx(&invalid, true)).is_err());
            }
            if first {
                let snapshot = [
                    key, vaults[0], vaults[1], wallets[0], wallets[1], wallets[2], wallets[3],
                ];
                let mut broken = instructions.clone();
                if routed {
                    let slot = if legs == 2 { 11 } else { 7 };
                    broken[0].accounts[slot].pubkey = Address::from([85;32]);
                } else {
                    broken.push(transfer(0, 99999999));
                }
                let before = snapshot.map(|k| vm.get_account(&k));
                let failure = vm.send_transaction(tx(&broken, true)).unwrap_err();
                assert!(
                    matches!(failure.err,solana_transaction_error::TransactionError::InstructionError(i,_) if i as usize==broken.len()-1)
                );
                assert_eq!(snapshot.map(|k| vm.get_account(&k)), before);
            }
            let result = vm
                .send_transaction(tx(&instructions, true))
                .unwrap_or_else(|e| panic!("{imp} {line} {e:?}"));
            assert_eq!(vm.get_account(&key).unwrap().data, data(9), "{imp} {line}");
            for (j, addr) in wallets.iter().enumerate() {
                assert_eq!(
                    vm.get_account(addr).unwrap().data[64..72],
                    balances[j].to_le_bytes()
                );
            }
            assert_eq!(
                result
                    .logs
                    .iter()
                    .filter(|l| l.starts_with(&format!(
                        "Program {token} invoke [{}]",
                        if routed { 3 } else { 2 }
                    )))
                    .count(),
                legs
            );
            for (i, k) in vaults.iter().enumerate() {
                assert_eq!(
                    vm.get_account(k).unwrap().data[40..48],
                    balances[2 * i + 1].to_le_bytes()
                );
            }
            match g {
                "amm" => assert_eq!([balances[1], balances[3]], [n(9), n(10)]),
                "staking" => assert_eq!([balances[1], balances[3]], [n(9), n(12)]),
                "lending" => assert_eq!(balances, [n(10), n(9), n(11), n(12)]),
                "book" => assert_eq!(balances[1], n(10) + n(12)),
                _ => unreachable!(),
            }
            println!(
                "{imp},{g},{},{},{bare},{},{size}",
                t[1],
                n(0),
                result.compute_units_consumed
            );
        }
    }
}
