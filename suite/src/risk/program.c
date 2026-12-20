#include <stdint.h>
static inline uint64_t load(uint8_t *p) {
    uint64_t v;
    __builtin_memcpy(&v,p,8);
    return v;
}
uint64_t entrypoint(uint8_t *p) {
    if(load(p)!=1 || p[10]!=1 || load(p+88)!=16 || load(p+96)!=42) return 1;
    uint8_t *ix=p+10368;
    if(load(ix-8)!=33 || *ix!=1) return 2;
    for(int i=0;i<32;i+=8) if(load(p+48+i)!=load(ix+33+i)) return 2;
    uint64_t op=load(ix+1), x=load(ix+9), y=load(ix+17), z=load(ix+25), v=load(p+104);
    if(op>=4 || x==0 || x>10000 || y==0 || y>10000 || z==0 || z>10000 || v>10000) return 3;
    uint64_t result;
    switch(op) {
        case 0: result = ((x * 10000ULL) / (y + z)); break;
        case 1: result = (((x * y) >= (z * 10000ULL)) ? 1ULL : 0ULL); break;
        case 2: result = (((x + y) > v) ? ((x + y) - v) : 0ULL); break;
        case 3: result = ((x * (10000ULL - y)) / 10000ULL); break;
        default: return 4;
    }
    __builtin_memcpy(p+104,&result,8);
    return 0;
}
