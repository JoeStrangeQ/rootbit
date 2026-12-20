use litesvm::LiteSVM;
use solana_account::Account;
use solana_address::Address;
use solana_instruction::{AccountMeta as Meta, Instruction};
use solana_keypair::Keypair;
use solana_signer::Signer;
use solana_transaction::Transaction;
use std::{path::Path, str::FromStr};

fn account(owner: Address, data: Vec<u8>) -> Account {
    Account {
        owner,
        data,
        lamports: 10000000,
        rent_epoch: u64::MAX,
        ..Default::default()
    }
}
fn number(vm: &LiteSVM, k: Address, i: usize) -> u64 {
    u64::from_le_bytes(
        vm.get_account(&k).unwrap().data[i..i + 8]
            .try_into()
            .unwrap(),
    )
}
fn main() {
    println!("implementation,seed,legs,vault_bump,escrow_bump,cu");
    for imp in std::env::args().skip(1) {
        for seed in [9, 10, 11] {
            let mut vm = LiteSVM::new();
            let payer = Keypair::new();
            let auth = Keypair::new_from_array([seed; 32]);
            let key = auth.pubkey();
            vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
            vm.airdrop(&key, 10000000).unwrap();
            let token = Address::from_str("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA").unwrap();
            let vault = Address::from([43; 32]);
            let escrow = Address::from([44; 32]);
            let user = Address::from([22; 32]);
            let vendor = Address::from([23; 32]);
            let vc = Address::from([21; 32]);
            let ec = Address::from([25; 32]);
            let init = |vm: &mut LiteSVM, name: &str, pid: Address, custody: Address, v: u64| {
                let path = Path::new(env!("CARGO_MANIFEST_DIR"))
                    .join("../bin")
                    .join(&imp)
                    .join(format!("{name}.so"));
                vm.add_program(pid, &std::fs::read(path).unwrap()).unwrap();
                let (state, bump) =
                    Address::find_program_address(&[name.as_bytes(), key.as_ref()], &pid);
                let mut d = vec![0; 112];
                d[0] = pid.as_ref()[0];
                d[8..40].copy_from_slice(key.as_ref());
                d[40..48].copy_from_slice(&v.to_le_bytes());
                d[48..80].copy_from_slice(custody.as_ref());
                d[80..112].copy_from_slice(vendor.as_ref());
                vm.set_account(state, account(pid, d)).unwrap();
                (state, bump)
            };
            let (vs, vb) = init(&mut vm, "vault", vault, vc, 100);
            let (es, eb) = init(&mut vm, "escrow", escrow, ec, 0);
            for (k, owner, amt) in [
                (vc, vs, 100u64),
                (ec, es, 0),
                (user, key, 0),
                (vendor, Address::from([24; 32]), 0),
            ] {
                let mut d = vec![0; 165];
                d[..32].fill(7);
                d[32..64].copy_from_slice(owner.as_ref());
                d[64..72].copy_from_slice(&amt.to_le_bytes());
                d[108] = 1;
                vm.set_account(k, account(token, d)).unwrap();
            }
            let keys = [vs, es, vc, ec, user, vendor];
            let start = keys.map(|k| vm.get_account(&k).unwrap());
            let ix = |program_id, s, c, e, tag: u64, n: u64| Instruction {
                program_id,
                accounts: vec![
                    Meta::new_readonly(key, true),
                    Meta::new(s, false),
                    Meta::new(c, false),
                    Meta::new(e, false),
                    Meta::new_readonly(token, false),
                ],
                data: [tag.to_le_bytes(), n.to_le_bytes()].concat(),
            };
            for (legs, bad) in [(3, true), (2, false), (3, false)] {
                for (k, acc) in keys.into_iter().zip(start.clone()) {
                    vm.set_account(k, acc).unwrap();
                }
                vm.expire_blockhash();
                let ixs = [
                    ix(vault, vs, vc, user, 2, 17),
                    ix(escrow, es, ec, user, 1, 17),
                    ix(escrow, es, ec, vendor, 2, if bad { 18 } else { 17 }),
                ];
                let tx = Transaction::new_signed_with_payer(
                    &ixs[..legs],
                    Some(&payer.pubkey()),
                    &[&payer, &auth],
                    vm.latest_blockhash(),
                );
                let result = vm.send_transaction(tx);
                if bad {
                    let err = result.unwrap_err();
                    assert!(matches!(
                        err.err,
                        solana_transaction_error::TransactionError::InstructionError(2, _)
                    ));
                    assert_eq!(keys.map(|k| vm.get_account(&k).unwrap()), start);
                    continue;
                }
                let meta = result.unwrap();
                let balance = if legs == 2 { 17 } else { 0 };
                assert_eq!(
                    [
                        number(&vm, vs, 40),
                        number(&vm, es, 40),
                        number(&vm, vc, 64),
                        number(&vm, ec, 64),
                        number(&vm, user, 64),
                        number(&vm, vendor, 64)
                    ],
                    [83, balance, 83, balance, 0, 17 - balance]
                );
                assert_eq!(
                    meta.logs
                        .iter()
                        .filter(|l| l.starts_with(&format!("Program {token} invoke")))
                        .count(),
                    legs
                );
                println!(
                    "{imp},{seed},{legs},{vb},{eb},{}",
                    meta.compute_units_consumed
                );
            }
        }
    }
}
