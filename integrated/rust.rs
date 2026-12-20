#![no_std]
use solana_define_syscall::definitions::*;
include!("common.rs");
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {}
}

// Only the aligned loader may call this entrypoint. Validate each record
// before accessing its contents. All raw borrows end before invocation.
#[derive(Clone, Copy)]
struct Acc(*mut u8);
impl Acc {
    unsafe fn ptr(self, i: usize) -> *mut u8 {
        self.0.add(i)
    }
    unsafe fn len(self) -> usize {
        self.ptr(80).cast::<usize>().read()
    }
    unsafe fn key(&self) -> &[u8; 32] {
        &*self.ptr(8).cast()
    }
    unsafe fn owner(&self) -> &[u8; 32] {
        &*self.ptr(40).cast()
    }
    unsafe fn data(&self) -> &[u8] {
        core::slice::from_raw_parts(self.ptr(88), self.len())
    }
    unsafe fn info(self) -> [u64; 7] {
        [
            self.ptr(8) as _,
            self.ptr(72) as _,
            self.len() as _,
            self.ptr(88) as _,
            self.ptr(40) as _,
            0,
            self.ptr(1).cast::<u32>().read_unaligned() as u64 & 0xffffff,
        ]
    }
}
#[no_mangle]
pub unsafe extern "C" fn entrypoint(mut p: *mut u8) -> u64 {
    if p.cast::<usize>().read() != COUNT {
        return 1;
    }
    p = p.add(8);
    let mut accounts = [Acc(p); 7];
    for a in &mut accounts[..COUNT] {
        if *p != 255 {
            return 2;
        }
        *a = Acc(p);
        p = p.add(10336 + ((a.len() + 7) & !7));
    }
    if p.cast::<u64>().read() != 24 {
        return 3;
    }
    let tag = p.add(8).cast::<u64>().read();
    let n = p.add(16).cast::<u64>().read();
    let pid = p.add(32).cast::<[u8; 32]>();
    let [a, s, c, e, d, f, t] = accounts;
    if *a.ptr(1) == 0 || *s.ptr(2) == 0 || s.owner() != &*pid || s.len() != SIZE {
        return 4;
    }
    let mut bump = 0u8;
    let mut derived = [0u8; 32];
    let bump_ptr = core::ptr::addr_of_mut!(bump);
    let seeds = [
        SEED.as_ptr() as u64,
        SEED.len() as _,
        a.ptr(8) as _,
        32,
        bump_ptr as _,
        1,
    ];
    if sol_try_find_program_address(
        seeds.as_ptr().cast(),
        2,
        pid.cast(),
        derived.as_mut_ptr(),
        bump_ptr,
    ) != 0
        || &derived != s.key()
    {
        return 5;
    }
    let state = core::slice::from_raw_parts_mut(s.ptr(88), SIZE);
    if t.key() != &TOKEN || *t.ptr(3) == 0 {
        return 7;
    }
    for b in [c, e, d, f] {
        if *b.ptr(2) == 0 || b.owner() != &TOKEN {
            return 7;
        }
    }
    let Some(out) = settle(
        state,
        a.key(),
        s.key(),
        c.key(),
        d.key(),
        c.data(),
        e.data(),
        d.data(),
        f.data(),
        tag,
        n,
        p.add(24).cast::<u64>().read(),
    ) else {
        return 8;
    };
    for (src, dst, auth, n, signed) in [(e, c, a, n, 0), (d, f, s, out, 1)] {
        let mut data = [3u8; 9];
        data[1..].copy_from_slice(&n.to_le_bytes());
        let metas = [
            src.ptr(8) as u64,
            1,
            dst.ptr(8) as _,
            1,
            auth.ptr(8) as _,
            256,
        ];
        let infos = [src.info(), dst.info(), auth.info()];
        let ix = [
            t.ptr(8) as u64,
            metas.as_ptr() as _,
            3,
            data.as_ptr() as _,
            9,
        ];
        let list = [seeds.as_ptr() as u64, 3];
        let rc = sol_invoke_signed_c(
            ix.as_ptr().cast(),
            infos.as_ptr().cast(),
            3,
            list.as_ptr().cast(),
            signed,
        );
        if rc != 0 {
            return rc;
        }
    }
    0
}
