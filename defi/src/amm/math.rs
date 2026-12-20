#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,[a,b,c,d]:[u64;4])->Option<[u64;4]>{
if !(x>0){return None;}
if !(op<2){return None;}
if !(x<=1000000){return None;}
if !(y<=1000000){return None;}
if !(z<=1000000){return None;}
if !(a<=1000000){return None;}
if !(b<=1000000){return None;}
if !(c<=1000000){return None;}
if !(d<=1000000){return None;}
if (op==0){
if !(a>0){return None;}
if !(b>0){return None;}
if !(y>0){return None;}
let q=x*9970;
let w=b*q/(a*10000+q);
if !(w>=y){return None;}
Some([a+x,b-w,c+x*30/10000,d])
}
else {
if !(a>0){return None;}
if !(b>0){return None;}
if !(y>0){return None;}
let q=x*9970;
let w=a*q/(b*10000+q);
if !(w>=y){return None;}
Some([a-w,b+x,c,d+x*30/10000])
}
}
