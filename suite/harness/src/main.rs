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
use solana_account::ReadableAccount;
fn main() {
    let pid = Address::from([42; 32]);
    let payer = Keypair::new();
    let signer = Keypair::new();
    let key = signer.pubkey();
    println!("impl,group,operation,case,cu,bytes");
    for imp in std::env::args().skip(1) {
        let fast = std::env::var_os("ROOTBIT_VECTORS").is_some();
        let mut vm = LiteSVM::new().with_sigverify(!fast);
        vm.airdrop(&payer.pubkey(), 1000000000).unwrap();
        let mut last = String::new();
        let mut size = 0;
        let vectors = std::env::var("ROOTBIT_VECTORS")
            .map(|path| std::fs::read_to_string(path).unwrap())
            .unwrap_or_else(|_| include_str!("../../vectors.csv").to_owned());
        for line in vectors.lines() {
            let t: Vec<_> = line.split(',').collect();
            let g = t[0];
            let fresh = last != g;
            if fresh {
                let bytes = std::fs::read(format!("bin/{imp}/{g}.so")).unwrap();
                size = bytes.len();
                vm.add_program(pid, &bytes).unwrap();
                last = g.to_string();
            }
            let n: Vec<u64> = t[2..].iter().map(|s| s.parse().unwrap()).collect();
            for bad in 0..if fresh { 9 } else { 1 } {
                let owner = if bad == 1 { payer.pubkey() } else { pid };
                let disc: u64 = if bad == 2 { 43 } else { 42 };
                let v = if bad == 3 { 10001 } else { n[5] };
                vm.set_account(
                    key,
                    account(owner, [disc.to_le_bytes(), v.to_le_bytes()].concat()),
                )
                .unwrap();
                let mut data = vec![if bad == 4 { 2 } else { 1 }];
                let mut args = [n[0], n[2], n[3], n[4]];
                match bad {
                    5 => args[0] = 4,
                    6 => args[1] = 0,
                    7 => args[3] = 0,
                    _ => (),
                }
                let signed_state = imp == "rattle" || imp == "matched";
                if signed_state {
                    data.resize(8, 0);
                }
                for a in args {
                    data.extend(a.to_le_bytes());
                }
                let ix = Instruction {
                    program_id: pid,
                    accounts: vec![if bad == 8 {
                        Meta::new_readonly(key, signed_state)
                    } else {
                        Meta::new(key, signed_state)
                    }],
                    data,
                };
                let mut tx = Transaction::new_with_payer(&[ix], Some(&payer.pubkey()));
                tx.message.recent_blockhash = vm.latest_blockhash();
                if !fast {
                    let signers = [&payer, &signer];
                    tx.sign(
                        &signers[..if signed_state { 2 } else { 1 }],
                        vm.latest_blockhash(),
                    );
                }
                let res = vm.simulate_transaction(tx);
                if bad > 0 {
                    assert!(res.is_err(), "{imp} {g} accepted {bad}");
                    continue;
                }
                let r = res.unwrap_or_else(|e| panic!("{imp} {line} {e:?}"));
                let state = &r.post_accounts.iter().find(|p| p.0 == key).unwrap().1;
                assert_eq!(
                    state.data(),
                    [42u64.to_le_bytes(), n[6].to_le_bytes()].concat(),
                    "{imp} {line}"
                );
                println!(
                    "{imp},{g},{},{},{},{}",
                    t[1], n[1], r.meta.compute_units_consumed, size
                );
            }
        }
    }
}
