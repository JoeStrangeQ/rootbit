#[inline(always)]
fn evaluate(op:u64,x:u64,y:u64,z:u64,[a,b,c,d]:[u64;4])->Option<[u64;4]>{
if !(x>0){return None;}
if !(op<5){return None;}
if !(x<=1000000){return None;}
if !(y<=1000000){return None;}
if !(z<=1000000){return None;}
if !(a<=1000000){return None;}
if !(b<=1000000){return None;}
if !(c<=1000000){return None;}
if !(d<=1000000){return None;}
if (op==0){
if !(y>0){return None;}
if !(b==0){return None;}
if !(d==0){return None;}
Some([y,x,c,d])
}
else if (op==1){
if !(b>0){return None;}
if !(y>a){return None;}
if !(d==0){return None;}
Some([a,b,y,x])
}
else if (op==2){
if !(y>=a){return None;}
if !(b>x){return None;}
Some([a,b-x,c,d])
}
else if (op==3){
if !(y>=a){return None;}
if !(b==x){return None;}
Some([c,d,0,0])
}
else {
if !(d==x){return None;}
if !(c==y){return None;}
Some([a,b,0,0])
}
}
