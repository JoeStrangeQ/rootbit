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
    for op in ["add", "sub", "mul", "div", "rem"] {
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
            let expected = match op {
                "add" => a.checked_add(b),
                "sub" => a.checked_sub(b),
                "mul" => a.checked_mul(b),
                "div" => a.checked_div(b),
                "rem" => a.checked_rem(b),
                _ => None,
            };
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
                data: [a.to_le_bytes(), b.to_le_bytes()].concat(),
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
