#include <stdint.h>
typedef uint64_t U;
typedef unsigned __int128 Wide;
#define check(x) do { if (!(x)) return 1; } while(0)
#define checked(x,y,op) ({ U z; check(!__builtin_##op##_overflow((x),(y),&z)); z; })
#define add(x,y) checked(x,y,add)
#define sub(x,y) checked(x,y,sub)
#define mul(x,y) checked(x,y,mul)
#define div(x,y) ({ U n=(x),d=(y);check(d);n/d; })
#define rem(x,y) ({ U n=(x),d=(y);check(d);n%d; })
#define ratio(x,y,d,bias) ({ Wide p=(Wide)(x)*(y); U den=(d); check(den); Wide q=(p+(bias))/den;check(q<=UINT64_MAX);(U)q; })
#define muldiv(x,y,d) ratio(x,y,d,0)
#define muldiv_up(x,y,d) ratio(x,y,d,den-1)
#define muldiv_strict(x,y,d) sub(muldiv_up(x,y,d),1)
#define pow_scaled(x,n) ({ U u=(x),k=(n),v=1000000000000000000ULL; while(k){if(k&1)v=muldiv(v,u,1000000000000000000ULL);k/=2;if(k)u=muldiv(u,u,1000000000000000000ULL);} v; })
U entrypoint(uint8_t *buf) {
  U *words=(U*)buf;
  check(words[0]==1 && buf[10] && words[11]==48 && words[1299]==80);
  for(int j=0;j<4;j++) check(words[6+j]==words[1310+j]);
