#include "dualform_internal.h"
#include <assert.h>
#include <string.h>
static uint64_t rot64_steps(uint64_t x,unsigned n) {for(unsigned i=0;i<n%64;i++)x=(x<<1)|(x>>63);return x;}
static uint32_t rot32_steps(uint32_t x,unsigned n) {for(unsigned i=0;i<n%32;i++)x=(x<<1)|(x>>31);return x;}
int main(void) {
    for(unsigned width=4;width<=8;width+=4) {
        for(unsigned offset=0;offset<8;offset++) {
            for(unsigned pos=0;pos<width;pos++) {
                for(unsigned value=0;value<256;value++) {
                    uint8_t b[32],expected[8]={0};memset(b,0xa5,sizeof(b));expected[pos]=(uint8_t)value;
                    uint64_t word=(uint64_t)value<<(8*pos);
                    if(width==8)df_store64(b+offset+1,word);else df_store32(b+offset+1,(uint32_t)word);
                    assert(!memcmp(b+offset+1,expected,width));
                    assert((width==8?df_load64(b+offset+1):df_load32(b+offset+1))==word);
                    for(unsigned i=0;i<32;i++)if(i<offset+1 || i>=offset+1+width)assert(b[i]==0xa5);
                }
            }
        }
    }
    uint64_t patterns[]={0,1,UINT64_MAX,UINT64_C(0x8000000080000000),UINT64_C(0xfedcba9876543210)};
    for(unsigned j=0;j<sizeof(patterns)/sizeof(*patterns);j++) {
        for(unsigned n=0;n<256;n++) {
            assert(df_rol64(patterns[j],n)==rot64_steps(patterns[j],n));
            assert(df_rol32((uint32_t)patterns[j],n)==rot32_steps((uint32_t)patterns[j],n));
        }
    }
    return 0;
}
