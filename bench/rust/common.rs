#[cfg(feature = "counter")]
const KIND: u64 = 42;
#[cfg(feature = "vault")]
const KIND: u64 = 43;
#[cfg(feature = "escrow")]
const KIND: u64 = 44;
const SEED: &[u8] = match KIND {
    42 => b"counter",
    43 => b"vault",
    _ => b"escrow",
};
const COUNT: usize = if KIND == 42 { 2 } else { 5 };
const SIZE: usize = if KIND == 42 { 48 } else { 112 };
const TOKEN: [u8; 32] = [
    6, 221, 246, 225, 215, 101, 161, 147, 217, 203, 225, 70, 206, 235, 121, 172, 28, 180, 133, 237,
    95, 91, 55, 145, 58, 140, 245, 133, 126, 255, 0, 169,
];

#[inline(always)]
fn word(bytes: &[u8]) -> u64 {
    u64::from_le_bytes(bytes[..8].try_into().unwrap())
}

#[inline(always)]
fn transition(s: &mut [u8], authority: &[u8], tag: u64, n: u64) -> Option<()> {
    if s.len() != SIZE || word(s) != KIND || &s[8..40] != authority || n == 0 {
        return None;
    }
    let old = word(&s[40..]);
    let new = match (KIND, tag) {
        (42 | 43, 1) => old.checked_add(n)?,
        (43, 2) => old.checked_sub(n)?,
        (44, 1) if old == 0 => n,
        (44, 2) if old == n => 0,
        _ => return None,
    };
    s[40..48].copy_from_slice(&new.to_le_bytes());
    Some(())
}

#[inline(always)]
fn valid(s: &[u8], state: &[u8], c: &[u8], e: &[u8], ck: &[u8], ek: &[u8], tag: u64) -> bool {
    c.len() == 165
        && e.len() == 165
        && c[108] == 1
        && e[108] == 1
        && c[..32] == e[..32]
        && &s[48..80] == ck
        && &c[32..64] == state
        && if KIND == 44 && tag == 2 {
            &s[80..112] == ek
        } else {
            e[32..64] == s[8..40]
        }
}
