#![no_std]
use quasar_lang::{
    cpi::{CpiCall, InstructionAccount as Meta, Seed},
    pda::based_try_find_program_address,
    prelude::*,
};
no_alloc!();
panic_handler!();
include!("common.rs");

#[no_mangle]
pub unsafe extern "C" fn entrypoint(mut p: *mut u8) -> u64 {
    if p.cast::<usize>().read() != COUNT {
        return 1;
    }
    p = p.add(8);
    let mut views = [const { None }; 7];
    for cell in &mut views[..COUNT] {
        if *p != 255 {
            return 2;
        }
        let acc = AccountView::new_unchecked(p.cast());
        p = p.add(10336 + ((acc.data_len() + 7) & !7));
        *cell = Some(acc);
    }
    if p.cast::<u64>().read() != 24 {
        return 3;
    }
    let tag = p.add(8).cast::<u64>().read();
    let n = p.add(16).cast::<u64>().read();
    let pid = &*p.add(32).cast::<Address>();
    let [Some(a), Some(mut s), Some(c), Some(e), Some(d), Some(f), Some(t)] = views else {
        return 4;
    };
    if !a.is_signer() || !s.is_writable() || !s.owned_by(pid) || s.data_len() != SIZE {
        return 5;
    }
    let Ok((key, bump)) = based_try_find_program_address(&[SEED, a.address().as_ref()], pid) else {
        return 6;
    };
    if s.address() != &key {
        return 7;
    }
    if t.address().as_array() != &TOKEN || !t.executable() {
        return 7;
    }
    for b in [&c, &e, &d, &f] {
        if !b.is_writable() || !b.owned_by(t.address()) {
            return 7;
        }
    }
    let state_key = s.address().clone();
    let Some(out) = settle(
        s.borrow_unchecked_mut(),
        a.address().as_array(),
        state_key.as_array(),
        c.address().as_array(),
        d.address().as_array(),
        c.borrow_unchecked(),
        e.borrow_unchecked(),
        d.borrow_unchecked(),
        f.borrow_unchecked(),
        tag,
        n,
        p.add(24).cast::<u64>().read(),
    ) else {
        return 8;
    };
    for (src, dst, auth, n, tag) in [(&e, &c, &a, n, 1), (&d, &f, &s, out, 2)] {
        let mut data = [3; 9];
        data[1..].copy_from_slice(&n.to_le_bytes());
        let ix = CpiCall::new(
            t.address(),
            [
                Meta::writable(src.address()),
                Meta::writable(dst.address()),
                Meta::readonly_signer(auth.address()),
            ],
            [src, dst, auth],
            data,
        );
        let result = if tag == 1 {
            ix.invoke()
        } else {
            ix.invoke_signed(&[
                Seed::from(SEED),
                Seed::from(a.address().as_ref()),
                Seed::from(&[bump]),
            ])
        };
        if result.is_err() {
            return 12;
        }
    }
    0
}
