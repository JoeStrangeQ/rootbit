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
fn number(vm: &LiteSVM, key: Address, offset: usize) -> u64 {
    u64::from_le_bytes(
        vm.get_account(&key).unwrap().data[offset..offset + 8]
            .try_into()
            .unwrap(),
    )
}
fn main() {
    let token = Address::from_str("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA").unwrap();
    let time = Address::from_str("SysvarC1ock11111111111111111111111111111111").unwrap();
    let tmp = std::path::PathBuf::from(std::env::args().nth(1).unwrap());
    let feed = Address::from_str("7UVimffxr9ow1uXYxsr4LHAcV58mLzhmwaeKvJ1pjLiE").unwrap();
    let receiver = Address::from_str("rec5EKMGg6MxZYaMdyBfgwp4d5rB9T1VQH5pJv5LtFJ").unwrap();
    let pid = Address::from([42; 32]);
    let [pay, receive, inbound, outbound] = [21, 22, 23, 24].map(|b| Address::from([b; 32]));
    let pool =
        Address::find_program_address(&[b"market", inbound.as_ref(), outbound.as_ref()], &pid).0;
    let keys = [pool, pay, receive, inbound, outbound];
    let user = Keypair::new_from_array([13; 32]);
    for case in ["stale", "fresh"] {
        let raw = std::fs::read(tmp.join(case)).unwrap();
        let mut vm = LiteSVM::new();
        let mut clock = vm.get_account(&time).unwrap();
        clock.data = raw[..40].to_vec();
        vm.set_account(time, clock).unwrap();
        vm.set_account(feed, account(receiver, raw[40..].to_vec()))
            .unwrap();
        vm.add_program(pid, &std::fs::read("sol_usd.so").unwrap())
            .unwrap();
        vm.airdrop(&user.pubkey(), 100000000).unwrap();
        let amount = 50000u64;
        let mut state = 2u64.to_le_bytes().to_vec();
        for k in [
            inbound.as_ref(),
            outbound.as_ref(),
            &raw[81..113],
            receiver.as_ref(),
        ] {
            state.extend(k);
        }
        for v in [1000, amount, 0, 0] {
            state.extend(v.to_le_bytes())
        }
        vm.set_account(pool, account(pid, state)).unwrap();
        for (k, owner, mint, n) in [
            (pay, user.pubkey(), 7, amount),
            (receive, user.pubkey(), 8, 0),
            (inbound, pool, 7, 500),
            (outbound, pool, 8, 1000),
        ] {
            let mut d = vec![0; 165];
            d[..32].fill(mint);
            d[32..64].copy_from_slice(owner.as_ref());
            d[64..72].copy_from_slice(&n.to_le_bytes());
            d[108] = 1;
            vm.set_account(k, account(token, d)).unwrap();
        }
        let before = keys.map(|k| vm.get_account(&k));
        let ix = Instruction {
            program_id: pid,
            accounts: std::iter::once(Meta::new_readonly(user.pubkey(), true))
                .chain(keys.map(|k| Meta::new(k, false)))
                .chain([feed, time, token].map(|k| Meta::new_readonly(k, false)))
                .collect(),
            data: [amount, 1].into_iter().flat_map(u64::to_le_bytes).collect(),
        };
        let tx = Transaction::new_signed_with_payer(
            &[ix],
            Some(&user.pubkey()),
            &[&user],
            vm.latest_blockhash(),
        );
        let result = vm.send_transaction(tx);
        if case == "stale" {
            result.unwrap_err();
            assert_eq!(keys.map(|k| vm.get_account(&k)), before);
            continue;
        }
        let meta = result.unwrap();
        let price = number(&vm, feed, 73) + number(&vm, feed, 81);
        let payout = amount * 105000000 / price;
        assert_eq!(number(&vm, pool, 144), 0);
        assert_eq!(number(&vm, pool, 136), 1000 - payout);
        assert_eq!(
            [pay, receive, inbound, outbound].map(|k| number(&vm, k, 64)),
            [0, payout, 500 + amount, 1000 - payout]
        );
        println!(
            "replayed {} CU, payout {}",
            meta.compute_units_consumed, payout
        );
    }
}
