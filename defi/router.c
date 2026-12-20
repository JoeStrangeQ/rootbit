// Common benchmark adapter. Each group has a distinct deployment ID.
// Accounts: market program, market state, user, token program, then
// (vault program, PDA, custody, external) per asset.
#include <solana_sdk.h>
typedef uint64_t U;
typedef uint8_t B;
static inline U word(B*p){ U v; __builtin_memcpy(&v,p,8); return v; }
static inline int id(B*p,B byte){
 for(int i=0;i<32;i++) if(p[8+i]!=byte)return 0;
 return p[3];
}
static __attribute__((noinline)) U settle(B**a,U old,U next){
 if(old==next)return 0;
 U data[]={next>old?1:2,next>old?next-old:old-next};
 SolAccountInfo info[5];
 SolAccountMeta meta[5];
 for(int i=0;i<5;i++){
  B*p=a[i+1];
  info[i]=(SolAccountInfo){(SolPubkey*)(p+8),(U*)(p+72),word(p+80),p+88,(SolPubkey*)(p+40),0,p[1],p[2],p[3]};
  meta[i]=(SolAccountMeta){info[i].key,i>0&&i<4,i==0};
 }
 SolInstruction ix={(SolPubkey*)(a[0]+8),meta,5,(B*)data,16};
 return sol_invoke(&ix,info,5);
}
U entrypoint(const B*input){
 B*p=(B*)input,*a[12];
 if(word(p)!=12)return 1;
 p+=8;
 for(int i=0;i<12;i++){
  if(*p!=255)return 2;
  a[i]=p;
  p+=10336+((word(p+80)+7)&~7ULL);
 }
 B*s=a[1];
 if(word(p)!=33||word(s+80)!=40||!s[1]||!s[2]||!a[2][1]||
    !id(a[0],42)||!id(a[4],43)||!id(a[8],45))return 3;
 B group=p[41];
 U before[4],after[4];
 __builtin_memcpy(before,s+96,32);
 SolAccountInfo info={(SolPubkey*)(s+8),(U*)(s+72),40,s+88,(SolPubkey*)(s+40),0,1,1,0};
 SolAccountMeta meta={info.key,1,1};
 SolInstruction ix={(SolPubkey*)(a[0]+8),&meta,1,p+8,33};
 if(sol_invoke(&ix,&info,1))return 4;
 __builtin_memcpy(after,s+96,32);
 U x=before[0],y=after[0],u=before[3],v=after[3];
 if(group==50){u=before[1];v=after[1];}
 else if(group==53){
  x=before[1]+before[3];y=after[1]+after[3];
  if(x<before[1]||y<after[1])return 5;
  u=v=0;
  U op=word(p+9);
  if(op==2||op==3){
   if(x<y||x-y>1000000000ULL||before[0]>1000000000ULL)return 6;
   v=(x-y)*before[0];
  }
 }else if(group!=51&&group!=52)return 7;
 B*one[]={a[4],a[2],a[5],a[6],a[7],a[3]};
 B*two[]={a[8],a[2],a[9],a[10],a[11],a[3]};
 if(settle(one,x,y))return 8;
 return settle(two,u,v);
}
