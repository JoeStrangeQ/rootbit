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
    let payer = Keypair::new();
    let market = Keypair::new();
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
            if last != g {
                let elf = std::fs::read(format!("bin/{imp}/{g}.so")).unwrap();
                size = elf.len();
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
                for (j, addr) in wallets.iter().enumerate() {
                    let mut d = vec![0; 165];
                    d[..32].fill(8 + (j / 2) as u8);
                    d[32..64]
                        .copy_from_slice(if j % 2 == 0 { payer.pubkey() } else { key }.as_ref());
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
                program_id: token,
                accounts: vec![
                    Meta::new(wallets[j], false),
                    Meta::new(wallets[j ^ 1], false),
                    Meta::new_readonly(if j % 2 == 0 { payer.pubkey() } else { key }, true),
                ],
                data: std::iter::once(3).chain(amount.to_le_bytes()).collect(),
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
            if first {
                let snapshot = || [key, wallets[0], wallets[1], wallets[2], wallets[3]];
                let before = snapshot().map(|k| vm.get_account(&k));
                let mut broken = instructions.clone();
                broken.push(transfer(0, 99999999));
                let failure = vm.send_transaction(tx(&broken, true)).unwrap_err();
                assert!(
                    matches!(failure.err,solana_transaction_error::TransactionError::InstructionError(i,_) if i as usize==broken.len()-1)
                );
                assert_eq!(snapshot().map(|k| vm.get_account(&k)), before);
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
