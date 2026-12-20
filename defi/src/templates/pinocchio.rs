#![no_std]
use pinocchio::{entrypoint::{InstructionContext,MaybeAccount},error::ProgramError::Custom,ProgramResult};
pinocchio::lazy_program_entrypoint!(process);
pinocchio::no_allocator!();
pinocchio::nostd_panic_handler!();
include!("math.rs");
fn process(mut ctx:InstructionContext)->ProgramResult{
    if ctx.remaining()!=1{return Err(Custom(1))}
    let MaybeAccount::Account(mut cell)=ctx.next_account()? else{return Err(Custom(1))};
    let d=ctx.instruction_data()?;
    if d.len()!=33 || d[0]!=1 || !cell.is_signer()||!cell.is_writable() || !cell.owned_by(ctx.program_id()?) || cell.data_len()!=40{return Err(Custom(2))}
    let mut state=cell.try_borrow_mut()?;
    if state[..8]!=42u64.to_le_bytes(){return Err(Custom(3))}
    let read=|i:usize|u64::from_le_bytes(d[i..i+8].try_into().unwrap());
    let v=core::array::from_fn(|i|u64::from_le_bytes(state[8+i*8..16+i*8].try_into().unwrap()));
    let out=evaluate(read(1),read(9),read(17),read(25),v).ok_or(Custom(4))?;
    for (i,v) in out.iter().enumerate(){state[8+i*8..16+i*8].copy_from_slice(&v.to_le_bytes());}
    Ok(())
}
