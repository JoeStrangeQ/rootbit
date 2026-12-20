//! One fresh, unsigned, local LiteSVM transaction per Playground invocation.
use litesvm::LiteSVM;
use solana_account::{Account, ReadableAccount};
use solana_address::Address;
use solana_instruction::{AccountMeta, Instruction};
use solana_transaction::Transaction;
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    #[wasm_bindgen(js_namespace = console)]
    fn error(message: &str);
}

#[wasm_bindgen]
pub fn measure(elf: &[u8], data: &[u8], accounts: &[u8]) -> Result<String, String> {
    std::panic::set_hook(Box::new(|info| error(&info.to_string())));
    let pid = Address::from([42; 32]);
    let payer = Address::from([125; 32]);
    let mut vm = LiteSVM::new().with_sigverify(false);
    vm.set_account(
        payer,
        Account {
            lamports: 1_000_000_000,
            ..Account::default()
        },
    )
    .map_err(|e| e.to_string())?;
    vm.add_program(pid, elf)
        .map_err(|e| format!("ELF rejected: {e:?}"))?;
    let mut metas = Vec::new();
    let mut remaining = accounts;
    while !remaining.is_empty() {
        if remaining.len() < 3 || metas.len() >= 32 {
            return Err("Invalid account list".into());
        }
        let flags = remaining[0];
        let len = u16::from_le_bytes([remaining[1], remaining[2]]) as usize;
        let bytes = remaining.get(3..3 + len).ok_or("Short account")?;
        remaining = &remaining[3 + len..];
        let key = Address::from([metas.len() as u8 + 1; 32]);
        vm.set_account(
            key,
            Account {
                lamports: 1_000_000_000,
                owner: pid,
                data: bytes.to_vec(),
                ..Account::default()
            },
        )
        .map_err(|e| e.to_string())?;
        metas.push(AccountMeta {
            pubkey: key,
            is_signer: flags & 1 != 0,
            is_writable: flags & 2 != 0,
        });
    }
    let ix = Instruction {
        program_id: pid,
        accounts: metas,
        data: data.to_vec(),
    };
    let mut tx = Transaction::new_with_payer(std::slice::from_ref(&ix), Some(&payer));
    tx.message.recent_blockhash = vm.latest_blockhash();
    let result = vm
        .simulate_transaction(tx)
        .map_err(|e| format!("{:?}", e.err))?;
    let writes: Vec<_> = ix
        .accounts
        .iter()
        .filter(|m| m.is_writable)
        .map(|m| {
            result
                .post_accounts
                .iter()
                .find(|(k, _)| *k == m.pubkey)
                .map(|(_, a)| a.data())
        })
        .collect();
    Ok(serde_json::json!({"cu":result.meta.compute_units_consumed,"writes":writes}).to_string())
}
