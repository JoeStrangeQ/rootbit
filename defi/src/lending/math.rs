#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,[a,b,c,d]:[u64;4])->Option<[u64;4]>{
if !(x>0){return None;}
if !(op<4){return None;}
if !(x<=1000000){return None;}
if !(y<=1000000){return None;}
if !(z<=1000000){return None;}
if !(a<=1000000){return None;}
if !(b<=1000000){return None;}
if !(c<=1000000){return None;}
if !(d<=1000000){return None;}
if (op==0){
if !(b>=x){return None;}
Some([a+x,b-x,c,d])
}
else if (op==1){
if !(d>=x){return None;}
let q=c+x;
if !(q*2<=a){return None;}
Some([a,b,q,d-x])
}
else if (op==2){
if !(c>=x){return None;}
Some([a,b,c-x,d+x])
}
else {
if !(a>=x){return None;}
let w=a-x;
if !(w>=c*2){return None;}
Some([w,b+x,c,d])
}
}
