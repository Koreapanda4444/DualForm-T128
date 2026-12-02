#include "dualform.h"
#include "research_helpers.h"
#include "timer.h"
#include <openssl/evp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int sample2(const char *label,uint64_t j,uint32_t q,uint64_t i,uint8_t *out,size_t n) {
    char domain[192];uint8_t index[20];int len=snprintf(domain,sizeof(domain),"DualForm-T128/research2/%s",label);
    if(len<0 || (size_t)len>=sizeof(domain))return 0;
    df_store64(index,j);df_store32(index+8,q);df_store64(index+12,i);
    df_span parts[]={{domain,(size_t)len+1},{index,20}};return df_shake(parts,2,out,n);
}
static int labeled(const char *label,const char *part,uint64_t j,uint64_t i,uint8_t *out,size_t n) {
    char full[160];int len=snprintf(full,sizeof(full),"%s/%s",label,part);
    return len>=0 && (size_t)len<sizeof(full) && sample2(full,j,0,i,out,n);
}
static void trace(const uint64_t *sk,const uint8_t p[16],uint64_t s[25][2]) {
    s[0][0]=df_load64(p);s[0][1]=df_load64(p+8);
    for(unsigned r=0;r<24;r++) {
        s[r+1][0]=s[r][1];s[r+1][1]=s[r][0]^((r&1)?df_odd(s[r][1]^sk[r]):df_even(s[r][1]^sk[r]));
    }
}
static int cmp32(const void *a,const void *b) {return memcmp(a,b,32);}
static void hex(const uint8_t *p,size_t n) {for(size_t i=0;i<n;i++)printf("%02x",p[i]);}
int main(int argc,char **argv) {
    if(argc!=10 || strcmp(argv[1],"roundwise"))return 2;
    const char *label=argv[2];unsigned j=(unsigned)strtoul(argv[3],NULL,10),v=(unsigned)strtoul(argv[4],NULL,10);
    size_t n=(size_t)strtoull(argv[5],NULL,10);uint64_t offset=strtoull(argv[6],NULL,10);
    unsigned qmask=(unsigned)strtoul(argv[7],NULL,10);unsigned ibit=(unsigned)strtoul(argv[8],NULL,10),obit=(unsigned)strtoul(argv[9],NULL,10);
    if(!n || n>262144 || !qmask || qmask>=(1u<<25) || ibit>=128 || obit>=128 || v>127)return 2;
    uint8_t key[32],tweak[16],p[16],p2[16],first[16],out[16];uint64_t a[25][2],b[25][2];
    dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL;uint8_t *audit=malloc(n*32);
    if(!audit)return 3;
    uint64_t counts[25]={0},mismatch=0,duplicates=0;double start=df_now();if(start<0)goto fail;
    if(!labeled(label,"key",j,0,key,32) || !labeled(label,"tweak",j,0,tweak,16) || dualform_key_ctx_create(&base,key,32) || dualform_tweak_ctx_create(&ctx,base,tweak,16))goto fail;
    for(size_t i=0;i<n;i++) {
        if(!labeled(label,"plain",j,((uint64_t)v<<32)| (offset+i),p,16))goto fail;
        memcpy(p2,p,16);p2[ibit/8]^=(uint8_t)(1u<<(ibit%8));
        if(memcmp(p,p2,16)<0) {memcpy(audit+32*i,p,16);memcpy(audit+32*i+16,p2,16);}
        else {memcpy(audit+32*i,p2,16);memcpy(audit+32*i+16,p,16);}
        trace(ctx->sk,p,a);trace(ctx->sk,p2,b);
        if(i==0) {
            memcpy(first,p,16);
            if(dualform_encrypt_block(ctx,p,16,out,16) || df_load64(out)!=a[24][0] || df_load64(out+8)!=a[24][1])goto fail;
        }
        mismatch+=((a[3][1]^b[3][1])&2u)!=((a[4][0]^b[4][0])&2u);
        for(unsigned q=0;q<=24;q++)if((qmask>>q)&1u) counts[q]+=((a[q][obit/64]^b[q][obit/64])>>(obit%64))&1u;
    }
    qsort(audit,n,32,cmp32);for(size_t i=1;i<n;i++)duplicates+=!memcmp(audit+32*(i-1),audit+32*i,32);
    uint8_t digest[32];unsigned digest_len=0;if(EVP_Digest(audit,n*32,digest,&digest_len,EVP_sha256(),NULL)!=1 || digest_len!=32)goto fail;
    printf("{\"executed\":%zu,\"raw_counts\":[",n);
    for(unsigned q=0;q<=24;q++)if((qmask>>q)&1u)printf("%s%llu",(qmask&((1u<<q)-1))?",":"",(unsigned long long)counts[q]);
    printf("],\"identity_mismatches\":%llu,\"duplicate_or_reversed_pairs\":%llu,\"audit_scope\":\"canonical pairs within this key/difference/chunk; duplicates retained in index-sampled counts\",\"input_sha256\":\"",(unsigned long long)mismatch,(unsigned long long)duplicates);
    hex(digest,32);printf("\",\"first_plain\":\"");hex(first,16);printf("\",\"first_tweak\":\"");hex(tweak,16);
    printf("\",\"public24_diagnostic_queries\":1,\"audit_bytes\":%zu,\"elapsed_seconds\":%.9f}\n",n*32,df_now()-start);
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return 0;
fail:
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return 3;
}
