#![no_std]
use quasar_lang::prelude::*;
use quasar_derive::Accounts;
declare_id!("3qbR1eZRqXUWroWKKYhbDmR3FfqTHfqSU8zZSxtANzYh");
#[account(discriminator = [42,0,0,0,0,0,0,0], set_inner)]
pub struct Cell {pub value:u64}
#[derive(Accounts)]
pub struct Run { #[account(mut)] pub cell:Account<Cell> }
include!("math.rs");
#[program]
mod kernels {
use super::*;
#[instruction(discriminator = 1)]
pub fn run(ctx:Ctx<Run>, op:u64, x:u64, y:u64, z:u64)->Result<(),ProgramError>{
let v:u64 = ctx.accounts.cell.value.into();
let value = evaluate(op,x,y,z,v).ok_or(ProgramError::Custom(1))?;
ctx.accounts.cell.set_inner(CellInner{value});
Ok(())
}
}
