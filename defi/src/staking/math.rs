#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,[a,b,c,d]:[u64;4])->Option<[u64;4]>{
if !(x>0){return None;}
if !(op<3){return None;}
if !(x<=1000000){return None;}
if !(y<=1000000){return None;}
if !(z<=1000000){return None;}
if !(a<=1000000){return None;}
if !(b<=1000000){return None;}
if !(c<=1000000){return None;}
if !(d<=1000000){return None;}
if (op==0){
if !(z>=c){return None;}
let w=a*(z-c)/1000;
Some([a+x,b+w,z,d])
}
else if (op==1){
if !(z>=c){return None;}
if !(a>=x){return None;}
let w=a*(z-c)/1000;
Some([a-x,b+w,z,d])
}
else {
if !(z>=c){return None;}
let w=b+a*(z-c)/1000;
if !(w>=x){return None;}
if !(d>=x){return None;}
Some([a,w-x,z,d-x])
}
}
