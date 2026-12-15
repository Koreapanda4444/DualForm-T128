/* Research-only paired-state diagnostics; production sources are unchanged. */
#include "dualform.h"
#include "research_helpers.h"
#include "timer.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int sample3(const char *label,const char *part,uint64_t j,uint64_t i,uint8_t *out,size_t n) {
    char domain[224];uint8_t index[20];int z=snprintf(domain,sizeof(domain),"DualForm-T128/research3/%s/%s",label,part);
    if(z<0 || (size_t)z>=sizeof(domain))return 0;
    df_store64(index,j);df_store32(index+8,0);df_store64(index+12,i);
    df_span spans[]={{domain,(size_t)z+1},{index,20}};return df_shake(spans,2,out,n);
}
static uint64_t normalized(uint64_t x,uint64_t y,uint64_t c,uint64_t d) {
    uint64_t dv=df_odd(x)^df_odd(x^d),ey=df_even(y),dw=d^ey^df_even(y^dv),z=x^ey^c;
    return dv^df_odd(z)^df_odd(z^dw);
}
static void hex(const uint8_t *p,size_t n) {for(size_t i=0;i<n;i++)printf("%02x",p[i]);}
int main(int argc,char **argv) {
    if(argc!=6)return 2;
    const char *mode=argv[1],*label=argv[2];unsigned j=(unsigned)strtoul(argv[3],NULL,10),v=(unsigned)strtoul(argv[4],NULL,10);
    size_t n=(size_t)strtoull(argv[5],NULL,10);int identity=!strcmp(mode,"identity"),free_c=!strcmp(mode,"free");
    if((!identity && !free_c && strcmp(mode,"holdout")) || v>1 || !n || n>524288)return 2;
    const unsigned ibits[]={26,27},obits[]={17,28};uint64_t d=UINT64_C(1)<<ibits[v],hits=0,mismatches=0,c=0;uint8_t key[32],tweak[16],p[16],p2[16],out[16],out2[16];
    dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL;double start=df_now();
    if(!sample3(label,"key",j,0,key,32) || !sample3(label,"tweak",j,0,tweak,16))goto fail;
    if(dualform_key_ctx_create(&base,key,32) || dualform_tweak_ctx_create(&ctx,base,tweak,16))goto fail;
    c=ctx->sk[1]^ctx->sk[3];
    if(free_c) {
        uint8_t b[8];if(!sample3("free","c",j,0,b,8))goto fail;
        c=j==0?0:j==1?UINT64_MAX:df_load64(b);
    }
    printf("{\"records\":[");
    for(size_t i=0;i<n;i++) {
        if(!sample3(label,"plain",j,((uint64_t)v<<32)|i,p,16))goto fail;
        uint64_t x,y,l=df_load64(p),r=df_load64(p+8),ds;
        if(free_c) {x=l;y=r;ds=normalized(x,y,c,d);}
        else {
            uint64_t u=l^df_even(r^ctx->sk[0]),vv=r^df_odd(u^ctx->sk[1]);x=u^ctx->sk[1];y=vv^ctx->sk[2];
            memcpy(p2,p,16);df_store64(p2,l^d);df_prefix(ctx->sk,p,out,5,0);df_prefix(ctx->sk,p2,out2,5,0);ds=df_load64(out)^df_load64(out2);
            mismatches+=ds!=normalized(x,y,c,d);
            if(identity) {
                uint64_t sk[24];memcpy(sk,ctx->sk,sizeof(sk));sk[0]^=UINT64_C(0x13579bdf2468ace0);sk[1]^=UINT64_C(0xa5a5a5a5a5a5a5a5);sk[2]^=UINT64_MAX;sk[3]=sk[1]^c;sk[4]^=UINT64_MAX;
                uint64_t u2=x^sk[1],v2=y^sk[2],r2=v2^df_odd(u2^sk[1]),l2=u2^df_even(r2^sk[0]);
                df_store64(p,l2);df_store64(p+8,r2);df_store64(p2,l2^d);df_store64(p2+8,r2);df_prefix(sk,p,out,5,0);df_prefix(sk,p2,out2,5,0);
                mismatches+=ds!=(df_load64(out)^df_load64(out2));df_prefix(sk,p,out,4,0);df_prefix(sk,p2,out2,4,0);mismatches+=ds!=(df_load64(out+8)^df_load64(out2+8));
            }
        }
        hits+=(ds>>obits[v])&1u;
        if(i<4)printf("%s{\"x\":\"%016llx\",\"y\":\"%016llx\",\"c\":\"%016llx\",\"ds\":\"%016llx\"}",i?",":"",(unsigned long long)x,(unsigned long long)y,(unsigned long long)c,(unsigned long long)ds);
    }
    printf("],\"executed\":%zu,\"hits\":%llu,\"mismatches\":%llu,\"c\":\"%016llx\",\"key\":\"",n,(unsigned long long)hits,(unsigned long long)mismatches,(unsigned long long)c);hex(key,32);printf("\",\"tweak\":\"");hex(tweak,16);printf("\",\"elapsed_seconds\":%.9f}\n",df_now()-start);
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);return mismatches?4:0;
fail:dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);return 3;
}
