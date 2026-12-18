#include "dualform.h"
#include "structure_worker.h"
#include "timer.h"
#include <openssl/evp.h>
#include <stdlib.h>
#include <string.h>
static int decode(const char *s,uint8_t out[16]) {
    if(strlen(s)!=32)return 0;
    for(unsigned i=0;i<16;i++){unsigned v;if(sscanf(s+2*i,"%2x",&v)!=1)return 0;out[i]=(uint8_t)v;}return 1;
}
static unsigned parity(uint64_t x) {x^=x>>32;x^=x>>16;x^=x>>8;x^=x>>4;return (0x6996u>>(x&15u))&1u;}
static void segment(const uint64_t sk[24],const uint8_t in[16],uint8_t out[16],unsigned start,unsigned q,int inverse) {
    uint64_t l=df_load64(in),r=df_load64(in+8);
    for(unsigned j=0;j<q;j++) {
        unsigned i=start+(inverse?q-1-j:j);
        if(inverse){uint64_t x=r^((i&1)?df_odd(l^sk[i]):df_even(l^sk[i]));r=l;l=x;}
        else {uint64_t x=l^((i&1)?df_odd(r^sk[i]):df_even(r^sk[i]));l=r;r=x;}
    }df_store64(out,l);df_store64(out+8,r);
}
static int cmp16(const void *a,const void *b) {return memcmp(a,b,16);}
int main(int argc,char **argv) {
    if(argc!=12)return 2;
    const char *label=argv[1];unsigned j=(unsigned)strtoul(argv[2],NULL,10),v=(unsigned)strtoul(argv[3],NULL,10),start=(unsigned)strtoul(argv[6],NULL,10),q=(unsigned)strtoul(argv[7],NULL,10);int inverse=atoi(argv[8]),linear=atoi(argv[9]);size_t n=(size_t)strtoull(argv[10],NULL,10);unsigned diagnostic=(unsigned)strtoul(argv[11],NULL,10);
    uint8_t im[16],om[16],key[32],tweak[16],p[16],p2[16],o[16],o2[16];
    if(!decode(argv[4],im) || !decode(argv[5],om) || start+q>24 || !q || !n || n>524288)return 2;
    dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL;uint8_t *audit=malloc(n*16);uint64_t hits=0;double t0=df_now();if(!audit)return 3;
    if(!sample3(label,"key",j,0,key,32) || !sample3(label,"tweak",j,0,tweak,16) || dualform_key_ctx_create(&base,key,32) || dualform_tweak_ctx_create(&ctx,base,tweak,16))goto fail;
    printf("{\"records\":[");
    for(size_t i=0;i<n;i++) {
        if(!sample3(label,"plain",j,((uint64_t)v<<32)|i,p,16))goto fail;
        for(unsigned k=0;k<16;k++){p2[k]=p[k]^im[k];}
        segment(ctx->sk,p,o,start,q,inverse);
        if(!linear)segment(ctx->sk,p2,o2,start,q,inverse);
        unsigned value=parity((df_load64(o)^(linear?0:df_load64(o2)))&df_load64(om))^parity((df_load64(o+8)^(linear?0:df_load64(o2+8)))&df_load64(om+8));
        if(linear)value^=parity(df_load64(p)&df_load64(im))^parity(df_load64(p+8)&df_load64(im+8));
        hits+=linear?!value:value;memcpy(audit+16*i,linear || memcmp(p,p2,16)<0?p:p2,16);
        if(i<diagnostic) {printf("%s{\"plain\":\"",i?",":"");hex(p,16);printf("\",\"out\":\"");hex(o,16);if(!linear){printf("\",\"paired_out\":\"");hex(o2,16);}printf("\"}");}
    }
    qsort(audit,n,16,cmp16);size_t dup=0;for(size_t i=1;i<n;i++)dup+=!memcmp(audit+16*i,audit+16*(i-1),16);uint8_t digest[32];unsigned dn=0;if(EVP_Digest(audit,n*16,digest,&dn,EVP_sha256(),NULL)!=1 || dn!=32)goto fail;
    printf("],\"executed\":%zu,\"hits\":%llu,\"duplicates_retained\":%zu,\"input_sha256\":\"",n,(unsigned long long)hits,dup);hex(digest,32);printf("\",\"elapsed_seconds\":%.9f}\n",df_now()-t0);dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return 0;
fail:dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return 3;
}
