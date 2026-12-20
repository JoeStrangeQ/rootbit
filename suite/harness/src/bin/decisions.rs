use litesvm::LiteSVM;
use solana_account::{Account, ReadableAccount};
use solana_address::Address;
use solana_instruction::{AccountMeta, Instruction};
use solana_keypair::Keypair;
use solana_signer::Signer;
use solana_transaction::Transaction;

fn main() {
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let key = Address::new_unique();
    let reject = std::env::args().nth(3).as_deref() == Some("--reject");
    if reject {
        assert_eq!(std::env::args().nth(2).as_deref(), Some("rootbit"));
    }
    let full = std::env::args().nth(1).as_deref() == Some("--full");
    let group = if full { "full" } else { "kernels" };
    let vectors = std::fs::read_to_string(if full { "full.csv" } else { "decisions.csv" }).unwrap();
    println!("impl,group,operation,case,cu,bytes");
    let implementations = if full {
        "rootbit rattle c rust anchor pinocchio quasar typesol lean assembly sated"
    } else {
        "rootbit rattle"
    };
    for imp in implementations.split_whitespace() {
        if let Some(only) = std::env::args().nth(2) {
            if imp != only {
                continue;
            }
        }
        let tag = matches!(imp, "quasar" | "typesol");
        let header = if tag || imp == "anchor" {
            42u64.to_le_bytes().to_vec()
        } else {
            vec![]
        };
        let mut vm = LiteSVM::new().with_sigverify(false);
        vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
        let file = if full && imp != "rattle" {
            "full"
        } else {
            "kernels"
        };
        let bytes = std::fs::read(format!("bin/{imp}/{file}.so")).unwrap();
        vm.add_program(pid, &bytes).unwrap();
        for line in vectors.lines() {
            let mut n: Vec<u64> = line.split(',').map(|s| s.parse().unwrap()).collect();
            assert_eq!(n.len(), 17);
            if reject {
                assert!(full);
                n[1] = match n[0] % 3 {
                    0 => 0,
                    1 => 15,
                    _ => n[2] | (1 << 63),
                };
            }
            vm.set_account(
                key,
                Account {
                    owner: pid,
                    data: [header.clone(), vec![0xff; 48]].concat(),
                    lamports: 10000000,
                    rent_epoch: u64::MAX,
                    ..Default::default()
                },
            )
            .unwrap();
            let ix = Instruction {
                program_id: pid,
                accounts: vec![AccountMeta::new(key, false)],
                data: tag
                    .then_some(1u8)
                    .into_iter()
                    .chain(n[1..11].iter().flat_map(|a| a.to_le_bytes()))
                    .collect(),
            };
            let mut tx = Transaction::new_with_payer(&[ix], Some(&payer.pubkey()));
            tx.message.recent_blockhash = vm.latest_blockhash();
            if reject {
                let err = vm
                    .simulate_transaction(tx)
                    .expect_err("invalid operation accepted");
                assert!(format!("{:?}", err.err).contains("Custom("), "{err:?}");
                continue;
            }
            let r = vm
                .simulate_transaction(tx)
                .unwrap_or_else(|e| panic!("{imp} {line} {e:?}"));
            let state = &r.post_accounts.iter().find(|p| p.0 == key).unwrap().1;
            let expected: Vec<_> = n[11..].iter().flat_map(|a| a.to_le_bytes()).collect();
            assert_eq!(
                state.data(),
                [header.clone(), expected].concat(),
                "{imp} {line}"
            );
            println!(
                "{imp},{group},{},{},{},{}",
                n[1],
                n[0],
                r.meta.compute_units_consumed,
                bytes.len()
            );
        }
    }
}
