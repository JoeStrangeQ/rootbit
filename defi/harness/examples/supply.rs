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
    let mint = Address::new_unique();
    let wallet = Address::new_unique();
    let mut m = vec![0; 82];
    m[0] = 1;
    m[4..36].copy_from_slice(key.as_ref());
    m[44] = 6;
    m[45] = 1;
    let mut data = vec![0; 165];
    data[..32].copy_from_slice(mint.as_ref());
    data[32..64].copy_from_slice(key.as_ref());
    data[108] = 1;
    vm.set_account(mint, account(token, m)).unwrap();
    vm.set_account(wallet, account(token, data)).unwrap();
    for (i, (op, amount, expected)) in [
        ("mint_to_checked", 100u64, 100u64),
        ("burn_checked", 40, 60),
    ]
    .into_iter()
    .enumerate()
    {
        let program_id = if i == 0 { pid } else { Address::from([43; 32]) };
        vm.add_program(
            program_id,
            &std::fs::read(format!("examples/v11/{op}.so")).unwrap(),
        )
        .unwrap();
        for (n, decimals, valid) in [(amount, 5, false), (0, 6, false), (amount, 6, true)] {
            vm.expire_blockhash();
            let before = [mint, wallet].map(|k| vm.get_account(&k));
            let ix = Instruction {
                program_id,
                accounts: vec![
                    Meta::new_readonly(key, true),
                    Meta::new(mint, false),
                    Meta::new(wallet, false),
                    Meta::new_readonly(token, false),
                ],
                data: [n.to_le_bytes().as_slice(), &[decimals]].concat(),
            };
            let result = vm.send_transaction(Transaction::new_signed_with_payer(
                &[ix],
                Some(&key),
                &[&payer],
                vm.latest_blockhash(),
            ));
            if !valid {
                result.unwrap_err();
                assert_eq!(before, [mint, wallet].map(|k| vm.get_account(&k)));
                continue;
            }
            let meta = result.unwrap();
            for (k, off) in [(mint, 36), (wallet, 64)] {
                assert_eq!(
                    vm.get_account(&k).unwrap().data[off..off + 8],
                    expected.to_le_bytes()
                );
            }
            println!("{op}: {} CU", meta.compute_units_consumed);
        }
    }
}
