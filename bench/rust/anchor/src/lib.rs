use anchor_lang::solana_program::{
    instruction::{AccountMeta, Instruction},
    program::invoke_signed,
};
use anchor_lang::{
    prelude::*,
    solana_program::{entrypoint, entrypoint::ProgramResult},
};
const TOKEN_ID: Pubkey = Pubkey::new_from_array(TOKEN);
include!("../../common.rs");
entrypoint!(process);

#[derive(Accounts)]
struct ContextAccounts<'info> {
    authority: Signer<'info>,
    /// CHECK: exact size and authority checked by transition
    #[account(mut,seeds=[SEED,authority.key.as_ref()],bump)]
    state: UncheckedAccount<'info>,
}
#[derive(Accounts)]
struct Tokens<'info> {
    /// CHECK: canonical program owner and token layout checked
    #[account(mut,owner=TOKEN_ID)]
    custody: UncheckedAccount<'info>,
    /// CHECK: canonical program owner and token layout checked
    #[account(mut,owner=TOKEN_ID)]
    external: UncheckedAccount<'info>,
    #[account(address=TOKEN_ID, executable)]
    token: UncheckedAccount<'info>,
}
fn process<'a>(pid: &Pubkey, accounts: &'a [AccountInfo<'a>], data: &[u8]) -> ProgramResult {
    if data.len() != 16 || accounts.len() != COUNT {
        return Err(ProgramError::Custom(1));
    }
    for (i, a) in accounts.iter().enumerate() {
        if accounts[..i].iter().any(|b| a.key == b.key) {
            return Err(ProgramError::Custom(2));
        }
    }
    let tag = word(data);
    let n = word(&data[8..]);
    let mut rem = accounts;
    let mut bumps = ContextAccountsBumps::default();
    let ctx =
        ContextAccounts::try_accounts(pid, &mut rem, data, &mut bumps, &mut Default::default())?;
    let a = ctx.authority.to_account_info();
    let s = ctx.state.to_account_info();
    if s.owner != pid {
        return Err(ProgramError::Custom(4));
    }
    transition(&mut s.try_borrow_mut_data()?, a.key.as_ref(), tag, n)
        .ok_or(ProgramError::Custom(6))?;
    if KIND != 42 {
        let tok = Tokens::try_accounts(
            pid,
            &mut rem,
            data,
            &mut TokensBumps::default(),
            &mut Default::default(),
        )?;
        let c = tok.custody.to_account_info();
        let e = tok.external.to_account_info();
        if !valid(
            &s.try_borrow_data()?,
            s.key.as_ref(),
            &c.try_borrow_data()?,
            &e.try_borrow_data()?,
            c.key.as_ref(),
            e.key.as_ref(),
            tag,
        ) {
            return Err(ProgramError::Custom(7));
        }
        let seeds: &[&[u8]] = &[SEED, a.key.as_ref(), &[bumps.state]];
        let signed = &[seeds];
        let (from, to, authority) = if tag == 1 {
            (e, c, a.clone())
        } else {
            (c, e, s)
        };
        let mut payload = vec![3u8];
        payload.extend_from_slice(&n.to_le_bytes());
        let ix = Instruction {
            program_id: tok.token.key(),
            accounts: vec![
                AccountMeta::new(from.key(), false),
                AccountMeta::new(to.key(), false),
                AccountMeta::new_readonly(authority.key(), true),
            ],
            data: payload,
        };
        invoke_signed(
            &ix,
            &[from, to, authority],
            if tag == 1 { &[] } else { signed },
        )?;
    }
    Ok(())
}
