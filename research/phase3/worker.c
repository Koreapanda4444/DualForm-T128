/* Research-only paired-state diagnostics; production sources are unchanged. */
#include "dualform.h"
#include "research_helpers.h"
#include "timer.h"
#include <stdio.h>
#include <openssl/evp.h>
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
static uint32_t carry1(uint64_t x) {
    uint32_t a=(uint32_t)x,b=df_rol32((uint32_t)(x>>32),7),sum=a+b;
    return (a&b)|((a|b)&~sum);
}
static unsigned bit32(uint32_t x,unsigned i) {return (x>>i)&1u;}
static unsigned carry_in(uint32_t carries,unsigned i) {return i?bit32(carries,i-1):0;}
static unsigned classify(uint64_t x,uint64_t y,uint64_t c,uint64_t d,unsigned ib,unsigned k,unsigned *joint) {
    uint64_t dv=df_odd(x)^df_odd(x^d),ey=df_even(y),dw=d^ey^df_even(y^dv),z=x^ey^c;
    uint32_t a=carry1(z),b=carry1(z^dw);unsigned h=(k+4)%32;
    unsigned ck=carry_in(a,k)^carry_in(b,k),ch=carry_in(a,h)^carry_in(b,h);
    unsigned nc=(unsigned)((dv>>k)^(dw>>k)^(dw>>(32+(k+25)%32))^(dw>>(32+(k+15)%32))^(dw>>h)^(dw>>(32+(k+29)%32)))&1u;
    *joint=2*nc+(ck^ch);
    return bit32(carry1(x),ib)|2*bit32(carry1(x^d),ib)|4*ck|8*ch;
}
static int cmp16(const void *a,const void *b) {return memcmp(a,b,16);}
static void hex(const uint8_t *p,size_t n) {for(size_t i=0;i<n;i++)printf("%02x",p[i]);}
static unsigned rot4(unsigned x,unsigned r) {r%=4;return ((x<<r)|(x>>((4-r)%4)))&15u;}
static unsigned g8(unsigned x) {
    unsigned a=x&15u,b=x>>4;a=(a+rot4(b,7))&15u;b^=rot4(a,11);a^=rot4(b,17);b=(b+rot4(a,5))&15u;return a|(b<<4);
}
static unsigned e8(unsigned x) {static const unsigned s[16]={12,5,6,11,9,0,10,13,3,14,15,8,4,7,1,2};return s[x&15u]|(s[x>>4]<<4);}
static int toy(void) {
    printf("[");for(unsigned j=0;j<2;j++) {unsigned c=j?255:0;unsigned long hits=0;
        for(unsigned x=0;x<256;x++)for(unsigned y=0;y<256;y++) {unsigned dv=g8(x)^g8(x^4),dw=4^e8(y)^e8(y^dv),z=x^e8(y)^c;hits+=((dv^g8(z)^g8(z^dw))>>1)&1u;}
        printf("%s%lu",j?",":"",hits);
    }printf("]\n");return 0;
}
int main(int argc,char **argv) {
    if(argc==2 && !strcmp(argv[1],"toy"))return toy();
    if(argc!=6)return 2;
    const char *mode=argv[1],*label=argv[2];unsigned j=(unsigned)strtoul(argv[3],NULL,10),v=(unsigned)strtoul(argv[4],NULL,10);
    size_t n=(size_t)strtoull(argv[5],NULL,10);int identity=!strcmp(mode,"identity"),free_c=!strcmp(mode,"free");
    if((!identity && !free_c && strcmp(mode,"holdout")) || v>1 || !n || n>524288)return 2;
    const unsigned ibits[]={26,27},obits[]={17,28};uint64_t d=UINT64_C(1)<<ibits[v],hits=0,mismatches=0,c=0,strata[16][2]={{0}},joint_counts[4]={0};uint8_t key[32],tweak[16],p[16],p2[16],out[16],out2[16];
    dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL;double start=df_now();uint8_t *audit=malloc(n*16);if(!audit)return 3;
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
        memcpy(audit+16*i,p,16);if(!free_c)audit[16*i+ibits[v]/8]&=(uint8_t)~(1u<<(ibits[v]%8));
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
        unsigned joint=0,stratum=classify(x,y,c,d,ibits[v],obits[v],&joint),hit=(unsigned)((ds>>obits[v])&1u);
        mismatches+=hit!=((joint>>1)^(joint&1u));
        strata[stratum][hit]++;joint_counts[joint]++;hits+=hit;
        if(i<4)printf("%s{\"x\":\"%016llx\",\"y\":\"%016llx\",\"c\":\"%016llx\",\"ds\":\"%016llx\"}",i?",":"",(unsigned long long)x,(unsigned long long)y,(unsigned long long)c,(unsigned long long)ds);
    }
    qsort(audit,n,16,cmp16);size_t duplicates=0;for(size_t i=1;i<n;i++)duplicates+=!memcmp(audit+16*(i-1),audit+16*i,16);
    uint8_t digest[32];unsigned dn=0;if(EVP_Digest(audit,n*16,digest,&dn,EVP_sha256(),NULL)!=1 || dn!=32)goto fail;
    printf("],\"input_sha256\":\"");hex(digest,32);printf("\",\"duplicates_retained\":%zu,\"strata\":[",duplicates);for(unsigned h=0;h<16;h++)printf("%s[%llu,%llu]",h?",":"",(unsigned long long)strata[h][0],(unsigned long long)strata[h][1]);
    printf("],\"joint_nocarry_carry\":[");for(unsigned h=0;h<4;h++)printf("%s%llu",h?",":"",(unsigned long long)joint_counts[h]);
    printf("],\"executed\":%zu,\"hits\":%llu,\"mismatches\":%llu,\"c\":\"%016llx\",\"key\":\"",n,(unsigned long long)hits,(unsigned long long)mismatches,(unsigned long long)c);hex(key,32);printf("\",\"tweak\":\"");hex(tweak,16);printf("\",\"elapsed_seconds\":%.9f}\n",df_now()-start);
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return mismatches?4:0;
fail:dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return 3;
}
