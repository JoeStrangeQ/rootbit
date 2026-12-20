#![no_std]
use pinocchio::{
    cpi::{invoke_signed, Seed, Signer},
    entrypoint::{InstructionContext, MaybeAccount},
    error::ProgramError::Custom,
    instruction::{InstructionAccount as Meta, InstructionView},
    Address, ProgramResult,
};
include!("../../common.rs");
pinocchio::lazy_program_entrypoint!(process);
pinocchio::no_allocator!();
pinocchio::nostd_panic_handler!();

fn process(mut ctx: InstructionContext) -> ProgramResult {
    if ctx.remaining() != COUNT as u64 {
        return Err(Custom(1));
    }
    let mut next = || match ctx.next_account()? {
        MaybeAccount::Account(a) => Ok(a),
        _ => Err(Custom(2)),
    };
    let a = next()?;
    let mut s = next()?;
    let extras = if KIND != 42 {
        Some((next()?, next()?, next()?))
    } else {
        None
    };
    let data = ctx.instruction_data()?;
    if data.len() != 16 {
        return Err(Custom(3));
    }
    let tag = word(data);
    let n = word(&data[8..]);
    let pid = ctx.program_id()?;
    if !a.is_signer() || !s.is_writable() || !s.owned_by(pid) {
        return Err(Custom(4));
    }
    let (derived, bump) = Address::find_program_address(&[SEED, a.address().as_ref()], pid);
    if &derived != s.address() {
        return Err(Custom(5));
    }
    transition(&mut s.try_borrow_mut()?, a.address().as_ref(), tag, n).ok_or(Custom(6))?;
    if let Some((c, e, t)) = extras {
        if t.address().as_ref() != TOKEN
            || !t.executable()
            || !c.is_writable()
            || !e.is_writable()
            || !c.owned_by(t.address())
            || !e.owned_by(t.address())
            || !valid(
                &s.try_borrow()?,
                s.address().as_ref(),
                &c.try_borrow()?,
                &e.try_borrow()?,
                c.address().as_ref(),
                e.address().as_ref(),
                tag,
            )
        {
            return Err(Custom(7));
        }
        let (src, dst, auth) = if tag == 1 { (&e, &c, &a) } else { (&c, &e, &s) };
        let mut payload = [3u8; 9];
        payload[1..].copy_from_slice(&n.to_le_bytes());
        let metas = [
            Meta::writable(src.address()),
            Meta::writable(dst.address()),
            Meta::readonly_signer(auth.address()),
        ];
        let ix = InstructionView {
            program_id: t.address(),
            accounts: &metas,
            data: &payload,
        };
        let b = [bump];
        let seeds = [
            Seed::from(SEED),
            Seed::from(a.address().as_ref()),
            Seed::from(&b),
        ];
        let signers = [Signer::from(&seeds)];
        invoke_signed(
            &ix,
            &[src, dst, auth],
            if tag == 1 { &[] } else { &signers },
        )?;
    }
    Ok(())
}
