#include <stdint.h>
static inline uint64_t load(uint8_t*p){uint64_t v;__builtin_memcpy(&v,p,8);return v;}
static inline void store(uint8_t*p,uint64_t v){__builtin_memcpy(p,&v,8);}
uint64_t entrypoint(uint8_t*p){
 if(load(p)!=1||!p[9]||!p[10]||load(p+88)!=40||load(p+96)!=42)return 1;
 uint8_t*ix=p+10392;
 if(load(ix-8)!=33||*ix!=1)return 2;
 for(int i=0;i<32;i+=8)if(load(p+48+i)!=load(ix+33+i))return 3;
 uint64_t op=load(ix+1),x=load(ix+9),y=load(ix+17),z=load(ix+25);
 uint64_t a=load(p+104),b=load(p+112),c=load(p+120),d=load(p+128);
if(!(x>0ULL))return 4;
if(!(op<2ULL))return 4;
if(!(x<=1000000ULL))return 4;
if(!(y<=1000000ULL))return 4;
if(!(z<=1000000ULL))return 4;
if(!(a<=1000000ULL))return 4;
if(!(b<=1000000ULL))return 4;
if(!(c<=1000000ULL))return 4;
if(!(d<=1000000ULL))return 4;
if (op==0ULL){
if(!(a>0ULL))return 4;
if(!(b>0ULL))return 4;
if(!(y>0ULL))return 4;
uint64_t q=x*9970ULL;
uint64_t w=b*q/(a*10000ULL+q);
if(!(w>=y))return 4;
store(p+104,a+x);
store(p+112,b-w);
store(p+120,c+x*30ULL/10000ULL);
}
else {
if(!(a>0ULL))return 4;
if(!(b>0ULL))return 4;
if(!(y>0ULL))return 4;
uint64_t q=x*9970ULL;
uint64_t w=a*q/(b*10000ULL+q);
if(!(w>=y))return 4;
store(p+104,a-w);
store(p+112,b+x);
store(p+128,d+x*30ULL/10000ULL);
}
return 0;
}
