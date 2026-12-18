/* Independent normalized-state count replay: no forward Feistel segment evaluation. */
#include "dualform.h"
#include "structure_worker.h"
#include <stdlib.h>
#include <string.h>
static unsigned parity(uint64_t x) {unsigned p=0;while(x){p^=(unsigned)(x&1u);x>>=1;}return p;}
static unsigned carry_to(uint64_t x,unsigned i) {
    if(!i)return 0;
    uint64_t mask=(UINT64_C(1)<<i)-1,a=(uint32_t)x,b=df_rol32((uint32_t)(x>>32),7);return (unsigned)(((a&mask)+(b&mask))>>i);
}
int main(int argc,char **argv) {
    if(argc!=6)return 2;
    int six=!strcmp(argv[1],"six");const char *label=argv[2];unsigned j=(unsigned)strtoul(argv[3],NULL,10),v=(unsigned)strtoul(argv[4],NULL,10);size_t n=(size_t)strtoull(argv[5],NULL,10);if(!n || n>524288 || (!six && v>1))return 2;
    uint8_t key[32],tweak[16],p[16];dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL;uint64_t hits=0,strata[16][2]={{0}},joint[4]={0};unsigned ib=six?27:26+v,k=v?28:17;
    if(!sample3(label,"key",j,0,key,32) || !sample3(label,"tweak",j,0,tweak,16) || dualform_key_ctx_create(&base,key,32) || dualform_tweak_ctx_create(&ctx,base,tweak,16))goto fail;
    for(size_t i=0;i<n;i++) {
        if(!sample3(label,"plain",j,((uint64_t)v<<32)|i,p,16))goto fail;
        uint64_t l=df_load64(p),r=df_load64(p+8),u=l^df_even(r^ctx->sk[0]),vv=r^df_odd(u^ctx->sk[1]),x=u^ctx->sk[1],y=vv^ctx->sk[2],c=ctx->sk[1]^ctx->sk[3],d=UINT64_C(1)<<ib;
        uint64_t dv=df_odd(x)^df_odd(x^d),ey=df_even(y),dw=d^ey^df_even(y^dv),z=x^ey^c,ds=dv^df_odd(z)^df_odd(z^dw);unsigned hit=six?parity(ds&UINT64_C(0xffffffff)):(unsigned)((ds>>k)&1u);hits+=hit;
        if(!six) {unsigned h=(k+4)%32,ck=carry_to(z,k)^carry_to(z^dw,k),ch=carry_to(z,h)^carry_to(z^dw,h);unsigned sig=carry_to(x,ib+1)|2*carry_to(x^d,ib+1)|4*ck|8*ch;strata[sig][hit]++;joint[2*(hit^ck^ch)+(ck^ch)]++;}
    }
    printf("{\"executed\":%zu,\"hits\":%llu,\"strata\":[",n,(unsigned long long)hits);for(unsigned i=0;i<16;i++)printf("%s[%llu,%llu]",i?",":"",(unsigned long long)strata[i][0],(unsigned long long)strata[i][1]);printf("],\"joint\":[");for(unsigned i=0;i<4;i++)printf("%s%llu",i?",":"",(unsigned long long)joint[i]);printf("]}\n");dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);return 0;
fail:dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);return 3;
}
