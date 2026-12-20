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
    let token = Address::from_str("TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb").unwrap();
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let key = payer.pubkey();
    let mut vm = LiteSVM::new();
    vm.airdrop(&key, 1000000000).unwrap();
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../examples/v09/fee.so");
    vm.add_program(pid, &std::fs::read(path).unwrap()).unwrap();
    let mint = Address::new_unique();
    let src = Address::new_unique();
    let dst = Address::new_unique();
    let mut m = vec![0; 166];
    m[36..44].copy_from_slice(&1000u64.to_le_bytes());
    m[44] = 6;
    m[45] = 1;
    m[165] = 1;
    m.extend([1, 0, 108, 0]);
    m.resize(278, 0);
    for i in [242, 260] {
        m[i + 8..i + 16].copy_from_slice(&500u64.to_le_bytes());
        m[i + 16..i + 18].copy_from_slice(&100u16.to_le_bytes());
    }
    vm.set_account(mint, account(token, m)).unwrap();
    for case in ["bad_fee", "short", "ok"] {
        vm.expire_blockhash();
        for (a, n) in [(src, 1000u64), (dst, 0)] {
            let mut data = vec![0; 165];
            data[..32].copy_from_slice(mint.as_ref());
            data[32..64].copy_from_slice(key.as_ref());
            data[64..72].copy_from_slice(&n.to_le_bytes());
            data[108] = 1;
            data.extend([2, 7, 0, 0, 0, 2, 0, 8, 0]);
            data.extend([0; 8]);
            if case == "short" && a == dst {
                data.pop();
            }
            vm.set_account(a, account(token, data)).unwrap();
        }
        let ix = Instruction {
            program_id: pid,
            accounts: vec![
                Meta::new(src, false),
                Meta::new_readonly(mint, false),
                Meta::new(dst, false),
                Meta::new_readonly(key, true),
                Meta::new_readonly(token, false),
            ],
            data: [100u64, if case == "bad_fee" { 2 } else { 1 }]
                .into_iter()
                .flat_map(u64::to_le_bytes)
                .collect(),
        };
        let tx =
            Transaction::new_signed_with_payer(&[ix], Some(&key), &[&payer], vm.latest_blockhash());
        let r = vm.send_transaction(tx);
        if case != "ok" {
            let err = r.unwrap_err();
            assert_eq!(
                err.meta
                    .logs
                    .iter()
                    .any(|l| l.starts_with(&format!("Program {token} invoke"))),
                case == "bad_fee"
            );
            continue;
        }
        println!(
            "checked fee transfer: {} CU",
            r.unwrap().compute_units_consumed
        );
        assert_eq!(
            &vm.get_account(&src).unwrap().data[64..72],
            &900u64.to_le_bytes()
        );
        assert_eq!(
            &vm.get_account(&dst).unwrap().data[64..72],
            &99u64.to_le_bytes()
        );
        assert_eq!(
            &vm.get_account(&dst).unwrap().data[174..182],
            &1u64.to_le_bytes()
        );
    }
}
