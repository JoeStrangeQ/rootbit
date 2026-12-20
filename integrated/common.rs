const COUNT: usize = 7;
const SIZE: usize = 112;
const SEED: &[u8] = b"vault";
const TOKEN: [u8; 32] = [
    6, 221, 246, 225, 215, 101, 161, 147, 217, 203, 225, 70, 206, 235, 121, 172, 28, 180, 133, 237,
    95, 91, 55, 145, 58, 140, 245, 133, 126, 255, 0, 169,
];
fn word(b: &[u8]) -> u64 {
    u64::from_le_bytes(b[..8].try_into().unwrap())
}
#[inline(always)]
fn settle(
    s: &mut [u8],
    a: &[u8],
    pool: &[u8],
    ck: &[u8],
    dk: &[u8],
    c: &[u8],
    e: &[u8],
    d: &[u8],
    f: &[u8],
    tag: u64,
    n: u64,
    min: u64,
) -> Option<u64> {
    if s.len() != SIZE
        || word(s) != 43
        || &s[8..40] != a
        || &s[48..80] != ck
        || &s[80..] != dk
        || tag != 1
    {
        return None;
    }
    for (t, auth) in [(c, pool), (e, a), (d, pool), (f, a)] {
        if t.len() != 165 || t[108] != 1 || &t[32..64] != auth {
            return None;
        }
    }
    if c[..32] != e[..32] || d[..32] != f[..32] || c[..32] == d[..32] {
        return None;
    }
    let (x, y, v) = (word(&c[64..]), word(&d[64..]), word(&s[40..]));
    if n == 0
        || n > 1000000
        || x == 0
        || x > 1000000
        || y == 0
        || y > 1000000
        || v == 0
        || v > 1000000
    {
        return None;
    }
    let (q, next) = match MODE {
        1 => {
            let b = n * 997;
            (y * b / (x * 1000 + b), v + n * 3 / 1000)
        }
        2 => {
            let shares = n * v / x;
            (shares, v + shares)
        }
        3 => {
            if n > v {
                return None;
            }
            (n * y / v, v - n)
        }
        _ => {
            if n % 10 != 0 || n / 10 > v {
                return None;
            }
            (n / 10, v - n / 10)
        }
    };
    if q == 0 || q < min || q > y || word(&f[64..]).checked_add(q).is_none() {
        return None;
    }
    s[40..48].copy_from_slice(&next.to_le_bytes());
    Some(q)
}
