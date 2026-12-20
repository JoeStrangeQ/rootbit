use anchor_lang::{prelude::*,solana_program::{entrypoint,entrypoint::ProgramResult}};
entrypoint!(process);
declare_id!("3qbR1eZRqXUWroWKKYhbDmR3FfqTHfqSU8zZSxtANzYh");
#[account(discriminator = [42,0,0,0,0,0,0,0])]
pub struct Cell{pub a:u64,pub b:u64,pub c:u64,pub d:u64}
#[derive(Accounts)]
struct Run<'info>{#[account(mut)] cell: Account<'info,Cell>}
include!("math.rs");
fn process<'a>(pid:&Pubkey,accounts:&'a [AccountInfo<'a>],d:&[u8])->ProgramResult{
    if d.len()!=33 || d[0]!=1 || accounts.len()!=1 || !accounts[0].is_signer || accounts[0].data_len()!=40{return Err(ProgramError::Custom(1))}
    let mut rem=accounts;
    let mut ctx=Run::try_accounts(pid,&mut rem,d,&mut RunBumps::default(),&mut Default::default())?;
    let read=|i:usize|u64::from_le_bytes(d[i..i+8].try_into().unwrap());
    let v=&ctx.cell; let [a,b,c,d]=evaluate(read(1),read(9),read(17),read(25),[v.a,v.b,v.c,v.d]).ok_or(ProgramError::Custom(2))?;
    ctx.cell.set_inner(Cell{a,b,c,d});ctx.exit(pid)?;
    Ok(())
}
