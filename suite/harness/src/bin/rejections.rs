// Replay oracle-rejected inputs on the full Rootbit ABI. No transaction is committed.
use litesvm::LiteSVM;
use solana_account::Account;
use solana_address::Address;
use solana_instruction::{AccountMeta, Instruction};
use solana_instruction_error::InstructionError;
use solana_keypair::Keypair;
use solana_signer::Signer;
use solana_transaction::Transaction;
use solana_transaction_error::TransactionError;
fn main() {
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let key = Address::new_unique();
    let mut vm = LiteSVM::new().with_sigverify(false);
    vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
    let args: Vec<_> = std::env::args().collect();
    let bytes = std::fs::read(&args[1]).unwrap();
    vm.add_program(pid, &bytes).unwrap();
    vm.set_account(
        key,
        Account {
            owner: pid,
            data: vec![0xff; 48],
            lamports: 10000000,
            rent_epoch: u64::MAX,
            ..Default::default()
        },
    )
    .unwrap();
    println!("operation,case,status,cu");
    for line in std::fs::read_to_string(&args[2]).unwrap().lines() {
        let n: Vec<u64> = line.split(',').map(|s| s.parse().unwrap()).collect();
        assert_eq!(n.len(), 11);
        let ix = Instruction {
            program_id: pid,
            accounts: vec![AccountMeta::new(key, false)],
            data: n[1..].iter().flat_map(|x| x.to_le_bytes()).collect(),
        };
        let mut tx = Transaction::new_with_payer(&[ix], Some(&payer.pubkey()));
        tx.message.recent_blockhash = vm.latest_blockhash();
        let err = vm
            .simulate_transaction(tx)
            .expect_err("invalid input accepted");
        assert_eq!(
            err.err,
            TransactionError::InstructionError(0, InstructionError::Custom(1)),
            "{line}"
        );
        println!("{},{},1,{}", n[1], n[0], err.meta.compute_units_consumed);
    }
}
