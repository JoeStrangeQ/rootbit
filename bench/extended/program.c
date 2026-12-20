#include <solana_sdk.h>
typedef uint64_t U;
typedef uint8_t B;
typedef struct {B bytes[32];} Key;
#define COUNT (KIND==42?2:5)
#define SIZE (KIND==42?48:112)
#if KIND == 42
#define PREFIX "counter"
#elif KIND == 43
#define PREFIX "vault"
#else
#define PREFIX "escrow"
#endif
static const B token[]={6,221,246,225,215,101,161,147,217,203,225,70,206,235,121,172,28,180,133,237,95,91,55,145,58,140,245,133,126,255,0,169};
static inline U word(const B*p){U x;__builtin_memcpy(&x,p,8);return x;}
static inline int eq(const B*a,const B*b){
 for(int i=0;i<32;i+=8)if(word(a+i)!=word(b+i))return 0;
 return 1;
}
static inline int derive(SolSignerSeed *seeds,B *pid,B *out,B *bump){
 SolBytes parts[]={{seeds[0].addr,seeds[0].len},{seeds[1].addr,32},{bump,1},{pid,32},{(B*)"ProgramDerivedAddress",21}};
 B ignored;
 for(int b=255;b>0;b--){
   *bump=b;
   if(sol_sha256(parts,5,out))return 1;
   U ok=((U(*)(U,B*,B*))2854619082ULL)(0,out,&ignored);
   if(ok==1)return 0;
   if(ok)return 1;
 }
 return sol_try_find_program_address(seeds,2,(SolPubkey*)pid,(SolPubkey*)out,bump);
}
uint64_t entrypoint(const uint8_t *input){
 B *p=(B*)input;
 if(word(p)!=COUNT)return 1;
 B *acc[5]={0};
 p+=8;
 for(int i=0;i<COUNT;i++){
  if(p[0]!=255)return 2;
  acc[i]=p;
  p+=10336+((word(p+80)+7)&~7ULL);
 }
 B *a=acc[0],*s=acc[1],*c=acc[2],*e=acc[3],*t=acc[4],*pid=p+24;
 if(word(p)!=16||!a[1]||!s[2]||word(s+80)!=SIZE||!eq(s+40,pid))return 3;
 U tag=word(p+8),n=word(p+16),v=word(s+128);
 if(!n||!tag||tag>(KIND==42?1:2)||word(s+88)!=KIND||!eq(s+96,a+8))return 4;
 B bump,out[32];
 SolSignerSeed seeds[]={{(B*)PREFIX,sizeof(PREFIX)-1},{a+8,32},{&bump,1}};
 if(derive(seeds,pid,out,&bump)||!eq(out,s+8))return 5;
 if(KIND==44){
  if(v!=(tag==1?0:n))return 6;
  v=tag==1?n:0;
 }else if(tag==1){
  if(v+n<v)return 7;
  v+=n;
 }else{
  if(v<n)return 8;
  v-=n;
 }
 __builtin_memcpy(s+128,&v,8);
 if(KIND==42)return 0;
 if(!c[2]||!e[2]||!t[3]||!eq(t+8,token)||!eq(c+40,token)||!eq(e+40,token)
 ||word(c+80)!=165||word(e+80)!=165||c[196]!=1||e[196]!=1||!eq(c+88,e+88)
 ||!eq(s+136,c+8)||!eq(c+120,s+8)||!(KIND==44&&tag==2?eq(e+8,s+168):eq(e+120,a+8)))return 9;
 B *args[]={tag==1?e:c,tag==1?c:e,tag==1?a:s};
 SolAccountInfo infos[3];
 SolAccountMeta metas[3];
 for(int i=0;i<3;i++){
   B*q=args[i];
   infos[i]=(SolAccountInfo){(SolPubkey*)(q+8),(U*)(q+72),word(q+80),q+88,(SolPubkey*)(q+40),0,q[1],q[2],q[3]};
   metas[i]=(SolAccountMeta){(SolPubkey*)(q+8),i!=2,i==2};
 }
 B data[9]={3};
 __builtin_memcpy(data+1,&n,8);
 SolInstruction ix={(SolPubkey*)(t+8),metas,3,data,9};
 SolSignerSeeds sign={seeds,3};
 return sol_invoke_signed(&ix,infos,3,&sign,tag==2);
}
