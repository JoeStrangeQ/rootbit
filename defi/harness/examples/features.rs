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
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let key = payer.pubkey();
    let fresh = Keypair::new();
    let state = fresh.pubkey();
    let mut vm = LiteSVM::new();
    vm.airdrop(&key, 1000000000).unwrap();
    let load = |vm: &mut LiteSVM, name: &str| {
        let file = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join(format!("../../examples/v08/{name}.so"));
        vm.add_program(pid, &std::fs::read(file).unwrap()).unwrap();
        vm.expire_blockhash();
    };
    let recipient = Address::new_unique();
    vm.airdrop(&recipient, 2000000).unwrap();
    for phase in ["create", "init", "update", "close"] {
        load(&mut vm, phase);
        let mut accounts = vec![Meta::new(state, true)];
        let mut data = vec![];
        if phase == "create" {
            accounts.insert(0, Meta::new(key, true));
            accounts.push(Meta::new_readonly(Address::default(), false));
            data = 3000000u64.to_le_bytes().to_vec();
        }
        if phase == "close" {
            accounts.push(Meta::new(recipient, false));
        }
        let ix = Instruction {
            program_id: pid,
            accounts,
            data,
        };
        let tx = |vm: &LiteSVM| {
            Transaction::new_signed_with_payer(
                &[ix.clone()],
                Some(&key),
                &[&payer, &fresh],
                vm.latest_blockhash(),
            )
        };
        let r = vm
            .send_transaction(tx(&vm))
            .unwrap_or_else(|e| panic!("{phase} {e:?}"));
        println!("{phase}: {} CU", r.compute_units_consumed);
        if phase == "close" {
            assert_eq!(vm.get_balance(&state).unwrap_or(0), 0);
            assert_eq!(vm.get_balance(&recipient), Some(5000000));
            continue;
        }
        let a = vm.get_account(&state).unwrap();
        assert_eq!(a.owner, pid);
        assert_eq!(a.data.len(), 33);
        if phase == "create" {
            assert_eq!(a.data, vec![0; 33]);
            continue;
        }
        assert_eq!(a.data[0], 1);
        for j in 0..4 {
            assert_eq!(
                &a.data[1 + 8 * j..9 + 8 * j],
                &(10 * (j as u64 + 1) + if phase == "update" { 2 } else { 0 }).to_le_bytes()
            );
        }
        if phase == "init" {
            vm.expire_blockhash();
            assert!(vm.send_transaction(tx(&vm)).is_err());
        }
    }
    for (name, id) in [
        ("spl", "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"),
        ("spl22", "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"),
    ] {
        let token = Address::from_str(id).unwrap();
        load(&mut vm, name);
        let mint = Address::new_unique();
        let src = Address::new_unique();
        let dst = Address::new_unique();
        let mut m = vec![0; 82];
        m[36..44].copy_from_slice(&100u64.to_le_bytes());
        m[44] = 6;
        m[45] = 1;
        vm.set_account(mint, account(token, m)).unwrap();
        for (a, n) in [(src, 100u64), (dst, 0)] {
            let mut data = vec![0; 165];
            data[..32].copy_from_slice(mint.as_ref());
            data[32..64].copy_from_slice(key.as_ref());
            data[64..72].copy_from_slice(&n.to_le_bytes());
            data[108] = 1;
            if name == "spl22" {
                data.extend([2, 7, 0, 0, 0]);
            }
            vm.set_account(a, account(token, data)).unwrap();
        }
        for n in [101u64, 17] {
            let ix = Instruction {
                program_id: pid,
                accounts: vec![
                    Meta::new(src, false),
                    Meta::new_readonly(mint, false),
                    Meta::new(dst, false),
                    Meta::new_readonly(key, true),
                    Meta::new_readonly(token, false),
                ],
                data: n.to_le_bytes().to_vec(),
            };
            let tx = Transaction::new_signed_with_payer(
                &[ix],
                Some(&key),
                &[&payer],
                vm.latest_blockhash(),
            );
            let r = vm.send_transaction(tx);
            if n == 101 {
                assert!(r.is_err());
                continue;
            }
            println!("{name}: {} CU", r.unwrap().compute_units_consumed);
            assert_eq!(
                &vm.get_account(&src).unwrap().data[64..72],
                &83u64.to_le_bytes()
            );
            assert_eq!(
                &vm.get_account(&dst).unwrap().data[64..72],
                &17u64.to_le_bytes()
            );
        }
    }
}
