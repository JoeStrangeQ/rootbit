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
    let implementation = std::env::args().nth(1).unwrap_or("rootbit".into());
    let seed: u8 = std::env::args()
        .nth(2)
        .unwrap_or("9".into())
        .parse()
        .unwrap();
    println!("implementation,program,tag,seed,bump,elf_bytes,compute_units");
    for (name, byte) in [("counter", 42u8), ("vault", 43), ("escrow", 44)] {
        if let Some(only) = std::env::args().nth(3) {
            if only != name {
                continue;
            }
        }
        let path = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../bin")
            .join(&implementation)
            .join(format!("{name}.so"));
        let path = match std::env::var("ROOTBIT_PROFILE") {
            Ok(dir) => Path::new(&dir).join(format!("{name}.so")),
            Err(_) => path,
        };
        let bytes = std::fs::read(path).unwrap();
        let mut vm = LiteSVM::new();
        let pid = Address::from([byte; 32]);
        vm.add_program(pid, &bytes).unwrap();
        let payer = Keypair::new();
        let auth = Keypair::new_from_array([seed; 32]);
        let key = auth.pubkey();
        vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
        vm.airdrop(&key, 10000000).unwrap();
        let (state, bump) = Address::find_program_address(&[name.as_bytes(), key.as_ref()], &pid);
        let token = Address::from_str("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA").unwrap();
        let custody = Address::from([21; 32]);
        let user = Address::from([22; 32]);
        let receiver = Address::from([23; 32]);
        let mut data = vec![0; if byte == 42 { 48 } else { 112 }];
        data[0] = byte;
        data[8..40].copy_from_slice(key.as_ref());
        if byte != 42 {
            data[48..80].copy_from_slice(custody.as_ref());
            data[80..112].copy_from_slice(receiver.as_ref());
            for (addr, owner, amount) in [
                (custody, state, 0u64),
                (user, key, 100),
                (receiver, Address::from([24; 32]), 0),
            ] {
                let mut d = vec![0; 165];
                d[..32].fill(7);
                d[32..64].copy_from_slice(owner.as_ref());
                d[64..72].copy_from_slice(&amount.to_le_bytes());
                d[108] = 1;
                vm.set_account(addr, account(token, d)).unwrap();
            }
        }
        vm.set_account(state, account(pid, data)).unwrap();
        let mut trials = vec![
            ("zero", 1u64, 0u64, false),
            ("bad tag", 3, 5, false),
            ("readonly", 1, 17, false),
            ("unsigned", 1, 17, false),
            ("wrong owner", 1, 17, false),
            ("bad authority", 1, 17, false),
            ("wrong PDA", 1, 17, false),
            ("wrong type", 1, 17, false),
            ("short", 1, 17, false),
            ("extra", 1, 17, false),
            ("alias", 1, 17, false),
        ];
        if byte == 42 {
            trials.push(("overflow", 1, 1, false));
        } else {
            trials.extend([
                ("insufficient", 1, 101, false),
                ("mint", 1, 17, false),
                ("wrong program", 1, 17, false),
            ]);
        }
        trials.push(("first", 1, 17, true));
        if byte == 44 {
            trials.extend([
                ("double fund", 1, 17, false),
                ("wrong recipient", 2, 17, false),
            ]);
        }
        trials.extend([("excess", 2, 18, false), ("second", 2, 17, byte != 42)]);
        let count = trials.len();
        for (case, tag, amt, success) in trials {
            if !success && std::env::var_os("ROOTBIT_PROFILE").is_some() {
                continue;
            }
            vm.expire_blockhash();
            let original = vm.get_account(&state).unwrap();
            let mut fixture = original.clone();
            match case {
                "wrong owner" => fixture.owner = Address::from([88; 32]),
                "bad authority" => fixture.data[8] ^= 1,
                "wrong type" => fixture.data[0] ^= 1,
                "overflow" => fixture.data[40..48].fill(255),
                _ => {}
            }
            vm.set_account(state, fixture.clone()).unwrap();
            let other = Address::from([89; 32]);
            if case == "wrong PDA" {
                vm.set_account(other, fixture).unwrap();
            }
            let saved = vm.get_account(&user);
            if case == "mint" {
                let mut x = saved.clone().unwrap();
                x.data[0] ^= 1;
                vm.set_account(user, x).unwrap();
            }
            let mut accounts = vec![Meta::new_readonly(key, true), Meta::new(state, false)];
            if byte != 42 {
                let external = if byte == 44 && tag == 2 {
                    receiver
                } else {
                    user
                };
                accounts.extend([
                    Meta::new(custody, false),
                    Meta::new(external, false),
                    Meta::new_readonly(token, false),
                ]);
            }
            match case {
                "readonly" => accounts[1].is_writable = false,
                "unsigned" => accounts[0].is_signer = false,
                "wrong PDA" => accounts[1].pubkey = other,
                "alias" => accounts[1].pubkey = key,
                "wrong recipient" => accounts[3].pubkey = user,
                "wrong program" => accounts[4].pubkey = Address::default(),
                "extra" => accounts.push(Meta::new_readonly(payer.pubkey(), false)),
                _ => {}
            }
            let snapshot =
                || [state, custody, user, receiver, other, key].map(|k| vm.get_account(&k));
            let before = snapshot();
            let mut ix = Instruction {
                program_id: pid,
                accounts,
                data: [tag.to_le_bytes(), amt.to_le_bytes()].concat(),
            };
            if case == "short" {
                ix.data.pop();
            }
            let mut signers = vec![&payer];
            if case != "unsigned" {
                signers.push(&auth);
            }
            let tx = Transaction::new_signed_with_payer(
                &[ix],
                Some(&payer.pubkey()),
                &signers,
                vm.latest_blockhash(),
            );
            let result = vm.send_transaction(tx);
            if !success {
                assert!(
                    result.is_err(),
                    "{implementation}/{name}/{case} unexpectedly passed"
                );
                if case == "insufficient" {
                    assert!(
                        result
                            .as_ref()
                            .unwrap_err()
                            .meta
                            .logs
                            .iter()
                            .any(|l| l.contains("Tokenkeg") && l.contains("invoke")),
                        "expected downstream SPL failure"
                    );
                }
                assert_eq!(
                    before,
                    [state, custody, user, receiver, other, key].map(|k| vm.get_account(&k))
                );
                vm.set_account(state, original).unwrap();
                if let Some(x) = saved {
                    vm.set_account(user, x).unwrap();
                }
                continue;
            }
            let meta = result.unwrap();
            if let Ok(dir) = std::env::var("ROOTBIT_PROFILE") {
                let token_cu: u64 = meta
                    .logs
                    .iter()
                    .filter_map(|log| {
                        let prefix = format!("Program {token} consumed ");
                        log.strip_prefix(&prefix)?
                            .split_whitespace()
                            .next()?
                            .parse::<u64>()
                            .ok()
                    })
                    .sum();
                let trace = Path::new(&dir).join("active");
                let dest = Path::new(&dir).join(format!("{name}-{tag}"));
                std::fs::rename(&trace, &dest).unwrap();
                std::fs::write(dest.join("metadata"), format!("{pid} {token_cu}")).unwrap();
            }
            let expected = if tag == 1 { 17 } else { 0 };
            assert_eq!(number(&vm, state, 40), expected);
            if byte != 42 {
                assert_eq!(number(&vm, custody, 64), expected);
                assert_eq!(
                    number(&vm, user, 64),
                    if tag == 2 && byte == 43 { 100 } else { 83 }
                );
                assert_eq!(
                    number(&vm, receiver, 64),
                    if tag == 2 && byte == 44 { 17 } else { 0 }
                );
            }
            println!(
                "{implementation},{name},{tag},{seed},{bump},{},{}",
                bytes.len(),
                meta.compute_units_consumed
            );
        }
        if std::env::var_os("ROOTBIT_PROFILE").is_none() {
            eprintln!("{implementation}/{name}: {count} cases passed");
        }
    }
}
