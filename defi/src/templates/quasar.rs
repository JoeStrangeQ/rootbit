#![no_std]
use quasar_lang::prelude::*;
use quasar_derive::Accounts;
declare_id!("3qbR1eZRqXUWroWKKYhbDmR3FfqTHfqSU8zZSxtANzYh");
#[account(discriminator = [42,0,0,0,0,0,0,0], set_inner)]
pub struct Cell {pub a:u64,pub b:u64,pub c:u64,pub d:u64}
#[derive(Accounts)]
pub struct Run { #[account(mut)] pub cell:Account<Cell> }
include!("math.rs");
#[program]
mod kernels {
use super::*;
#[instruction(discriminator = 1)]
pub fn run(ctx:Ctx<Run>, op:u64, x:u64, y:u64, z:u64)->Result<(),ProgramError>{
if !ctx.accounts.cell.to_account_view().is_signer(){return Err(ProgramError::Custom(1))}
let v=&ctx.accounts.cell;
let [a,b,c,d]=evaluate(op,x,y,z,[v.a.into(),v.b.into(),v.c.into(),v.d.into()]).ok_or(ProgramError::Custom(1))?;
ctx.accounts.cell.set_inner(CellInner{a,b,c,d});
Ok(())
}
}
