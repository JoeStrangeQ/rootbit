
#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,v:u64)->Option<u64>{
    if x==0||x>10000||y==0||y>10000||z==0||z>10000||v>10000||op>=4{return None}
    Some(match op{0=>((x * 10000) / (y + z)),1=>if ((x * y) >= (z * 10000)) { 1 } else { 0 },2=>if ((x + y) > v) { ((x + y) - v) } else { 0 },_=>((x * (10000 - y)) / 10000)})
}
