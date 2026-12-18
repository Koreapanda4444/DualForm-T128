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
static int cmp16(const void *a,const void *b) {return memcmp(a,b,16);}
static int cmp64(const void *a,const void *b) {return memcmp(a,b,64);}
static unsigned pop(uint64_t x) {
    x-=((x>>1)&UINT64_C(0x5555555555555555));
    x=(x&UINT64_C(0x3333333333333333))+((x>>2)&UINT64_C(0x3333333333333333));
    x=(x+(x>>4))&UINT64_C(0x0f0f0f0f0f0f0f0f);
    return (unsigned)((x*UINT64_C(0x0101010101010101))>>56);
}
int main(int argc,char **argv) {
    if(argc!=10)return 2;
    const char *mode=argv[1],*label=argv[2];
    int matrix=!strcmp(mode,"linear"),single_linear=!strcmp(mode,"clin");
    int chosen=!strcmp(mode,"chosen") || !strcmp(mode,"ctweak");
    int all_diff=!strcmp(mode,"diff") || !strcmp(mode,"chosen");
    int single_pair=!strcmp(mode,"roundwise") || !strcmp(mode,"cdiff") || !strcmp(mode,"ctweak");
    if(!matrix && !single_linear && !all_diff && !single_pair)return 2;
    unsigned j=(unsigned)strtoul(argv[3],NULL,10),v=(unsigned)strtoul(argv[4],NULL,10);
    size_t n=(size_t)strtoull(argv[5],NULL,10);uint64_t offset=strtoull(argv[6],NULL,10);
    unsigned qmask=(unsigned)strtoul(argv[7],NULL,10),ibit=(unsigned)strtoul(argv[8],NULL,10),obit=(unsigned)strtoul(argv[9],NULL,10);
    if(!n || n>262144 || offset+n>UINT64_C(0x100000000) || !qmask || qmask>=(1u<<25) || ibit>=128 || obit>=128 || v>127 || (chosen && v>3))return 2;
    unsigned columns=matrix?1024u:all_diff?128u:1u;
    size_t bytes=matrix || single_linear?16:chosen?64:32,words=(n+63)/64;
    uint8_t key[32],tweak[16]={0},tweak2[16],p[16],p2[16],first[16],first_tweak[16],out[16];uint64_t a[25][2],b[25][2];
    dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL,*ctx2=NULL;
    uint8_t *audit=malloc(n*bytes);uint64_t *inplanes=NULL,*outplanes=NULL;
    uint64_t counts[25][1024]={{0}},mismatch=0,duplicates=0;
    double start=df_now();if(!audit || start<0)goto fail;
    if(matrix) {
        inplanes=calloc(32*words,sizeof(uint64_t));outplanes=calloc(25*32*words,sizeof(uint64_t));
        if(!inplanes || !outplanes)goto fail;
    }
    if(!labeled(label,"key",j,0,key,32) || dualform_key_ctx_create(&base,key,32))goto fail;
    if(!chosen && (!labeled(label,"tweak",j,0,tweak,16) || dualform_tweak_ctx_create(&ctx,base,tweak,16)))goto fail;
    const uint64_t aa[]={1,0,1,UINT64_C(0x8000000000000000)},bb[]={0,1,1,UINT64_C(0x8000000000000000)};
    for(size_t i=0;i<n;i++) {
        uint64_t index=((uint64_t)v<<32)|(offset+i);
        if(!labeled(label,"plain",j,index,p,16))goto fail;
        if(chosen) {
            if(!labeled(label,"tweak",j,index,tweak,16))goto fail;
            df_store64(tweak2,df_load64(tweak)^aa[v]);df_store64(tweak2+8,df_load64(tweak+8)^bb[v]);
            df_store64(p2,df_load64(p)^bb[v]);df_store64(p2+8,df_load64(p+8)^aa[v]);
            if(dualform_tweak_ctx_create(&ctx,base,tweak,16) || dualform_tweak_ctx_create(&ctx2,base,tweak2,16))goto fail;
            uint8_t tuple[64];memcpy(tuple,tweak,16);memcpy(tuple+16,p,16);memcpy(tuple+32,tweak2,16);memcpy(tuple+48,p2,16);
            if(memcmp(tuple,tuple+32,32)<0)memcpy(audit+bytes*i,tuple,64);
            else {memcpy(audit+bytes*i,tuple+32,32);memcpy(audit+bytes*i+32,tuple,32);}
        } else if(matrix || single_linear) memcpy(audit+bytes*i,p,16);
        else {
            memcpy(p2,p,16);p2[ibit/8]^=(uint8_t)(1u<<(ibit%8));
            if(memcmp(p,p2,16)<0) {memcpy(audit+bytes*i,p,16);memcpy(audit+bytes*i+16,p2,16);}
            else {memcpy(audit+bytes*i,p2,16);memcpy(audit+bytes*i+16,p,16);}
        }
        trace(ctx->sk,p,a);if(!matrix && !single_linear)trace(chosen?ctx2->sk:ctx->sk,p2,b);
        if(i==0) {
            memcpy(first,p,16);memcpy(first_tweak,tweak,16);
            if(dualform_encrypt_block(ctx,p,16,out,16) || df_load64(out)!=a[24][0] || df_load64(out+8)!=a[24][1])goto fail;
        }
        if(matrix) {
            for(unsigned k=0;k<32;k++)if((a[0][(4*k)/64]>>((4*k)%64))&1u)inplanes[k*words+i/64]|=UINT64_C(1)<<(i%64);
        } else if(!single_linear)mismatch+=((a[3][1]^b[3][1])&2u)!=((a[4][0]^b[4][0])&2u);
        for(unsigned q=0;q<=24;q++)if((qmask>>q)&1u) {
            if(matrix) {
                for(unsigned k=0;k<32;k++)if((a[q][(4*k)/64]>>((4*k)%64))&1u)outplanes[(q*32+k)*words+i/64]|=UINT64_C(1)<<(i%64);
            } else if(single_linear) {
                unsigned before=(unsigned)((a[0][ibit/64]>>(ibit%64))&1u),after=(unsigned)((a[q][obit/64]>>(obit%64))&1u);
                counts[q][0]+=before==after;
            } else if(all_diff) {
                for(unsigned k=0;k<128;k++)counts[q][k]+=((a[q][k/64]^b[q][k/64])>>(k%64))&1u;
            } else counts[q][0]+=((a[q][obit/64]^b[q][obit/64])>>(obit%64))&1u;
        }
        if(chosen){dualform_tweak_ctx_free(ctx);dualform_tweak_ctx_free(ctx2);ctx=NULL;ctx2=NULL;}
    }
    if(matrix)for(unsigned q=0;q<=24;q++)if((qmask>>q)&1u) {
        for(unsigned u=0;u<32;u++)for(unsigned v2=0;v2<32;v2++)for(size_t i=0;i<words;i++) {
            uint64_t value=~(inplanes[u*words+i]^outplanes[(q*32+v2)*words+i]);
            if(i==words-1 && n%64)value&=(UINT64_C(1)<<(n%64))-1;
            counts[q][u*32+v2]+=pop(value);
        }
    }
    qsort(audit,n,bytes,bytes==16?cmp16:bytes==32?cmp32:cmp64);
    for(size_t i=1;i<n;i++)duplicates+=!memcmp(audit+bytes*(i-1),audit+bytes*i,bytes);
    uint8_t digest[32];unsigned digest_len=0;if(EVP_Digest(audit,n*bytes,digest,&digest_len,EVP_sha256(),NULL)!=1 || digest_len!=32)goto fail;
    printf("{\"executed\":%zu,\"columns\":%u,\"raw_counts\":[",n,columns);
    unsigned printed=0;for(unsigned q=0;q<=24;q++)if((qmask>>q)&1u)for(unsigned k=0;k<columns;k++)printf("%s%llu",printed++?",":"",(unsigned long long)counts[q][k]);
    printf("],\"identity_mismatches\":%llu,\"duplicate_or_reversed_pairs\":%llu,\"audit_scope\":\"canonical tuples within this key/difference/chunk; duplicates retained in index-sampled counts\",\"input_sha256\":\"",(unsigned long long)mismatch,(unsigned long long)duplicates);
    hex(digest,32);printf("\",\"first_plain\":\"");hex(first,16);printf("\",\"first_tweak\":\"");hex(first_tweak,16);
    printf("\",\"public24_diagnostic_queries\":1,\"audit_bytes\":%zu,\"elapsed_seconds\":%.9f}\n",n*bytes,df_now()-start);
    dualform_tweak_ctx_free(ctx);dualform_tweak_ctx_free(ctx2);dualform_key_ctx_free(base);free(audit);free(inplanes);free(outplanes);return 0;
fail:
    dualform_tweak_ctx_free(ctx);dualform_tweak_ctx_free(ctx2);dualform_key_ctx_free(base);free(audit);free(inplanes);free(outplanes);return 3;
}
