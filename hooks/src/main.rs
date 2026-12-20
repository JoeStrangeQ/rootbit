use solana_program::{instruction::AccountMeta, pubkey::Pubkey};
use spl_tlv_account_resolution::state::ExtraAccountMetaList;
use spl_transfer_hook_interface::{
    get_extra_account_metas_address,
    instruction::{execute, ExecuteInstruction},
};
use spl_type_length_value::state::TlvStateBorrowed;
use std::{fs, path::Path};
type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
fn resolve(keys: [Pubkey; 5], amount: u64, dir: &Path) -> Result<Vec<AccountMeta>> {
    let [program, src, mint, dst, authority] = keys;
    let list = get_extra_account_metas_address(&mint, &program);
    let ix = execute(&program, &src, &mint, &dst, &authority, &list, amount);
    let read = |k: Pubkey| fs::read(dir.join(k.to_string()));
    let list_data = read(list)?;
    let tlv = TlvStateBorrowed::unpack(&list_data)?;
    let metas = ExtraAccountMetaList::unpack_with_tlv_state::<ExecuteInstruction>(&tlv)?;
    let mut inputs: Vec<_> = ix
        .accounts
        .iter()
        .map(|m| (m.pubkey, read(m.pubkey).ok()))
        .collect();
    let mut result = vec![];
    for meta in metas.data() {
        let acc = meta.resolve(&ix.data, &program, |i| {
            inputs.get(i).map(|(k, d)| (k, d.as_deref()))
        })?;
        if acc.is_signer || acc.pubkey == program || inputs.iter().any(|x| x.0 == acc.pubkey) {
            return Err("unsupported signer or duplicate hook account".into());
        }
        inputs.push((acc.pubkey, read(acc.pubkey).ok()));
        result.push(acc);
    }
    result.extend([
        AccountMeta::new_readonly(program, false),
        AccountMeta::new_readonly(list, false),
    ]);
    Ok(result)
}
fn main() -> Result<()> {
    let a: Vec<_> = std::env::args().collect();
    if a.len() != 8 {
        return Err("expected PROGRAM SOURCE MINT DESTINATION AUTHORITY AMOUNT SNAPSHOT_DIR".into());
    }
    let keys = [
        a[1].parse()?,
        a[2].parse()?,
        a[3].parse()?,
        a[4].parse()?,
        a[5].parse()?,
    ];
    for acc in resolve(keys, a[6].parse()?, Path::new(&a[7]))? {
        println!(
            "{} {}",
            acc.pubkey,
            if acc.is_writable { "write" } else { "read" }
        );
    }
    Ok(())
}
#[test]
fn dynamic() {
    use spl_tlv_account_resolution::{account::ExtraAccountMeta, seeds::Seed};
    let keys = [1, 2, 3, 4, 5].map(|i| Pubkey::new_from_array([i; 32]));
    let addr = get_extra_account_metas_address(&keys[2], &keys[0]);
    let dir = std::env::temp_dir().join(format!("rootbit-test-{}", std::process::id()));
    fs::create_dir(&dir).unwrap();
    let data = [ExtraAccountMeta::new_with_seeds(
        &[
            Seed::AccountKey { index: 1 },
            Seed::InstructionData {
                index: 8,
                length: 8,
            },
        ],
        false,
        true,
    )
    .unwrap()];
    let mut buf = vec![0; ExtraAccountMetaList::size_of(1).unwrap()];
    ExtraAccountMetaList::init::<ExecuteInstruction>(&mut buf, &data).unwrap();
    fs::write(dir.join(addr.to_string()), buf).unwrap();
    let r = resolve(keys, 50, &dir).unwrap();
    assert_eq!(
        r[0].pubkey,
        Pubkey::find_program_address(&[keys[2].as_ref(), &50u64.to_le_bytes()], &keys[0]).0
    );
    assert!(r[0].is_writable);
    assert_eq!(r[2].pubkey, addr);
    fs::remove_file(dir.join(addr.to_string())).unwrap();
    fs::remove_dir(dir).unwrap();
}
