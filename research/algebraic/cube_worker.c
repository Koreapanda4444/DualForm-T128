#include "dualform.h"
#include "structure_worker.h"
#include "timer.h"
#include <openssl/evp.h>
#include <stdlib.h>
#include <string.h>
static uint32_t carry2(uint64_t x) {
    uint32_t a=(uint32_t)x,b=(uint32_t)(x>>32);a+=df_rol32(b,7);b^=df_rol32(a,11);a^=df_rol32(b,17);uint32_t v=df_rol32(a,5),sum=b+v;return (b&v)|((b|v)&~sum);
}
static uint64_t linear(uint64_t x) {return x^df_rol64(x,11)^df_rol64(x,37);}
int main(int argc,char **argv) {
    if(argc!=3)return 2;
    unsigned j=(unsigned)strtoul(argv[1],NULL,10);size_t n=(size_t)strtoull(argv[2],NULL,10);if(!n || n>128)return 2;
    uint8_t key[32],tweak[16],base_plain[16],p[16];dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL;uint8_t *audit=malloc(n*16*32);uint64_t mismatches=0;double t0=df_now();if(!audit)return 3;
    if(!sample3("cube","key",j,0,key,32) || !sample3("cube","tweak",j,0,tweak,16) || dualform_key_ctx_create(&base,key,32) || dualform_tweak_ctx_create(&ctx,base,tweak,16))goto fail;
    printf("{\"cubes\":[");
    for(size_t bi=0;bi<n;bi++) {
        if(!sample3("cube","base",j,bi,base_plain,16))goto fail;
        base_plain[3]&=15u;uint64_t sx[5][2]={{0}},sub=0;uint32_t cx=0;
        for(unsigned v=0;v<16;v++) {
            memcpy(p,base_plain,16);p[3]|=(uint8_t)(v<<4);uint64_t l=df_load64(p),r=df_load64(p+8);
            for(unsigned q=0;q<4;q++) {
                uint64_t x=l^((q&1)?df_odd(r^ctx->sk[q]):df_even(r^ctx->sk[q]));l=r;r=x;sx[q+1][0]^=l;sx[q+1][1]^=r;
                if(q==0)cx^=carry2(r^ctx->sk[1]);
                if(q==1)sub^=df_substitute(r^ctx->sk[2]);
                if(q>=2){size_t off=(bi*16+v)*32+(q-2)*16;df_store64(audit+off,l);df_store64(audit+off+8,r);}
            }
        }
        mismatches+=sx[1][1]!=0;mismatches+=(uint32_t)sx[2][1]!=0;mismatches+=(uint32_t)(sx[2][1]>>32)!=(uint32_t)(cx<<1);mismatches+=sx[3][1]!=linear(sub);
        printf("%s{\"base\":\"",bi?",":"");hex(base_plain,16);printf("\",\"xor_u\":\"%016llx\",\"xor_v\":\"%016llx\",\"xor_w\":\"%016llx\",\"substitution_xor\":\"%016llx\",\"carry2_xor\":\"%08x\",\"xor_q4_R\":\"%016llx\"}",(unsigned long long)sx[1][1],(unsigned long long)sx[2][1],(unsigned long long)sx[3][1],(unsigned long long)sub,(unsigned)cx,(unsigned long long)sx[4][1]);
    }
    uint8_t digest[32];unsigned dn=0;if(EVP_Digest(audit,n*16*32,digest,&dn,EVP_sha256(),NULL)!=1 || dn!=32)goto fail;
    printf("],\"member_q3_q4_sha256\":\"");hex(digest,32);printf("\",\"executed\":%zu,\"mismatches\":%llu,\"elapsed_seconds\":%.9f}\n",n,(unsigned long long)mismatches,df_now()-t0);dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return mismatches?4:0;
fail:dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(base);free(audit);return 3;
}
