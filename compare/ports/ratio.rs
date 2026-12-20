fn muldiv(a:u64,b:u64,d:u64)->Option<u64>{
    ((a as u128*b as u128).checked_div(d as u128)?).try_into().ok()
}
fn muldiv_up(a:u64,b:u64,d:u64)->Option<u64>{
    ((a as u128*b as u128+(d.checked_sub(1)? as u128))/d as u128).try_into().ok()
}
fn muldiv_strict(a:u64,b:u64,d:u64)->Option<u64>{
    muldiv_up(a,b,d)?.checked_sub(1)
}
fn pow_scaled(mut x:u64,mut n:u64)->Option<u64>{
    let mut y=1_000_000_000_000_000_000;
    let scale=y;
    while n>0 {
        if n&1!=0 {y=muldiv(x,y,scale)?;}
        n/=2;
        if n>0 {x=muldiv(x,x,scale)?;}
    }
    Some(y)
}
