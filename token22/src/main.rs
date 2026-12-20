// Offline Token-2022 layout inspector. Does not request RPC access or keys.
use spl_token_2022_interface::{
    extension::{BaseStateWithExtensions, ExtensionType, StateWithExtensions},
    state::{Account, Mint},
};
use std::collections::HashSet;
fn layout(mint: bool, d: &[u8]) -> Result<Vec<(ExtensionType, usize)>, String> {
    let types = if mint {
        StateWithExtensions::<Mint>::unpack(d)
            .map_err(|e| e.to_string())?
            .get_extension_types()
    } else {
        StateWithExtensions::<Account>::unpack(d)
            .map_err(|e| e.to_string())?
            .get_extension_types()
    }
    .map_err(|e| e.to_string())?;
    let mut out = vec![];
    let mut seen = HashSet::new();
    let mut pos = 166;
    for kind in types {
        let k = kind as u16;
        if !seen.insert(k) || k == 0 {
            return Err("duplicate or invalid extension".into());
        }
        let want = if mint { 1 } else { 2 };
        if kind.get_account_type() as u8 != want {
            return Err("wrong extension scope".into());
        }
        let header = d.get(pos..pos + 4).ok_or("short header")?;
        let n = u16::from_le_bytes([header[2], header[3]]) as usize;
        if k != u16::from_le_bytes([header[0], header[1]]) || d.len() < pos + 4 + n {
            return Err("invalid TLV".into());
        }
        if kind != ExtensionType::TokenMetadata {
            let len = ExtensionType::try_calculate_account_len::<Account>(&[kind])
                .map_err(|e| e.to_string())?;
            if len != 170 + n && !(len == 357 && n == 185) {
                return Err("incorrect extension size".into());
            }
        }
        out.push((kind, n));
        pos += 4 + n;
    }
    if d.get(pos..).unwrap_or_default().iter().any(|b| *b != 0) {
        return Err("invalid trailing bytes".into());
    }
    Ok(out)
}
fn main() -> Result<(), String> {
    let args = std::env::args().skip(1).collect::<Vec<_>>();
    if args == ["catalog"] {
        for n in 1..=27u16 {
            let t = ExtensionType::try_from(n).map_err(|e| format!("{e:?}"))?;
            println!("{n},{t:?},{:?}", t.get_account_type());
        }
        return Ok(());
    }
    if args.len() != 2 || !matches!(args[0].as_str(), "account" | "mint") {
        return Err("rb-token22 catalog | (mint|account) FILE".into());
    }
    let bytes = std::fs::read(&args[1]).map_err(|e| e.to_string())?;
    for (t, n) in layout(args[0] == "mint", &bytes)? {
        println!("{t:?},{n}")
    }
    Ok(())
}
#[test]
fn catalog() {
    for k in 1..=27u16 {
        let t = ExtensionType::try_from(k).unwrap();
        let mint = t.get_account_type() as u8 == 1;
        let mut data = vec![0; 166];
        data[if mint { 45 } else { 108 }] = 1;
        data[165] = if mint { 1 } else { 2 };
        let n = if t == ExtensionType::TokenMetadata {
            80
        } else {
            ExtensionType::try_calculate_account_len::<Account>(&[t]).unwrap() - 170
        };
        data.extend(k.to_le_bytes());
        data.extend((n as u16).to_le_bytes());
        data.resize(170 + n, 0);
        assert_eq!(layout(mint, &data).unwrap(), vec![(t, n)]);
        data.pop();
        assert!(layout(mint, &data).is_err());
    }
}
