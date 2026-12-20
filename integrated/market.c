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
static inline U send(B*t,B*src,B*dst,B*auth,U n,SolSignerSeed*seeds,U signed_count){
 B*args[]={src,dst,auth};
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
 return sol_invoke_signed(&ix,infos,3,&sign,signed_count);
}
U entrypoint(const B*input){
 B*p=(B*)input,*acc[7];
 if(word(p)!=7)return 1;
 p+=8;
 for(int i=0;i<7;i++){
  if(*p!=255)return 2;
  acc[i]=p;
  p+=10336+((word(p+80)+7)&~7ULL);
 }
 B*a=acc[0],*s=acc[1],*c=acc[2],*e=acc[3],*d=acc[4],*f=acc[5],*t=acc[6],*pid=p+32;
 if(word(p)!=24||word(p+8)!=1||!a[1]||!s[2]||word(s+80)!=112||!eq(s+40,pid)||word(s+88)!=43||!eq(s+96,a+8)||!eq(s+136,c+8)||!eq(s+168,d+8)||!t[3]||!eq(t+8,token))return 3;
 for(int i=2;i<6;i++){
  B*b=acc[i];
  if(!b[2]||word(b+80)!=165||b[196]!=1||!eq(b+40,token)||!eq(b+120,(i%2?a:s)+8))return 4;
 }
 if(!eq(c+88,e+88)||!eq(d+88,f+88)||eq(c+88,d+88))return 5;
 B bump,out[32];
 SolSignerSeed seeds[]={{(B*)"vault",5},{a+8,32},{&bump,1}};
 if(derive(seeds,pid,out,&bump)||!eq(out,s+8))return 6;
 U n=word(p+16),v=word(s+128),x=word(c+152),y=word(d+152),q;
 if(!n||!x||!y||!v||n>1000000||x>1000000||y>1000000||v>1000000)return 7;
 if(MODE==1){q=y*(n*997)/(x*1000+n*997);v+=n*3/1000;}
 if(MODE==2){q=n*v/x;v+=q;}
 if(MODE==3){if(n>v)return 8;q=n*y/v;v-=n;}
 if(MODE==4){if(n%10||n/10>v)return 8;q=n/10;v-=q;}
 if(!q||q<word(p+24)||q>y||word(f+152)+q<q)return 9;
 __builtin_memcpy(s+128,&v,8);
 if(send(t,e,c,a,n,seeds,0))return 10;
 return send(t,d,f,s,q,seeds,1);
}
