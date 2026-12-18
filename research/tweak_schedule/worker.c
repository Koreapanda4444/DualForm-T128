#include "dualform.h"
#include "structure_worker.h"
#include "timer.h"
#include <stdlib.h>
#include <string.h>
static int cmp16(const void *a,const void *b) {return memcmp(a,b,16);}
static int cmp64(const void *a,const void *b) {uint64_t x=*(const uint64_t *)a,y=*(const uint64_t *)b;return x<y?-1:x>y;}
static unsigned pop(uint64_t x) {unsigned n=0;while(x){n+=(unsigned)(x&1u);x>>=1;}return n;}
int main(int argc,char **argv) {
    if(argc!=3)return 2;
    unsigned j=(unsigned)strtoul(argv[1],NULL,10);size_t n=(size_t)strtoull(argv[2],NULL,10);if(!n || n>4096)return 2;
    uint8_t key[32],tweak[16],derived[192],decoded[16];uint64_t enc[2],mismatch=0,repeats=0,ones[25]={0};
    uint8_t *tweaks=malloc(n*16),*pairs=malloc(n*16);uint64_t *words=malloc(n*25*sizeof(uint64_t));dualform_key_ctx *base=NULL;dualform_tweak_ctx *ctx=NULL,*again=NULL;double t0=df_now();
    if(!tweaks || !pairs || !words || !sample3("schedule","key",j,0,key,32) || dualform_key_ctx_create(&base,key,32))goto fail;
    printf("{\"records\":[");
    for(size_t i=0;i<n;i++) {
        if(!sample3("schedule","tweak",j,i,tweak,16) || dualform_tweak_ctx_create(&ctx,base,tweak,16) || dualform_tweak_ctx_create(&again,base,tweak,16) || !df_encode_tweak(key,tweak,enc))goto fail;
        static const char domain[]="DualForm-T128/derived";df_span spans[]={{domain,sizeof(domain)},{key,32},{tweak,16}};if(!df_shake(spans,3,derived,192))goto fail;
        mismatch+=memcmp(ctx->sk,again->sk,sizeof(ctx->sk))!=0;repeats++;
        for(unsigned k=0;k<24;k++){uint64_t expected=base->base[k]^(k<2?enc[k]:df_load64(derived+8*k));mismatch+=expected!=ctx->sk[k];words[k*n+i]=ctx->sk[k];ones[k]+=pop(ctx->sk[k]);}
        uint64_t c=ctx->sk[1]^ctx->sk[3];mismatch+=c!=(base->base[1]^base->base[3]^enc[1]^df_load64(derived+24));words[24*n+i]=c;ones[24]+=pop(c);
        memcpy(tweaks+16*i,tweak,16);df_store64(pairs+16*i,ctx->sk[0]);df_store64(pairs+16*i+8,ctx->sk[1]);
        if(i<2){if(!df_decode_tweak(key,enc,decoded))goto fail;mismatch+=memcmp(decoded,tweak,16)!=0;printf("%s{\"tweak\":\"",i?",":"");hex(tweak,16);printf("\",\"subkeys\":[");for(unsigned k=0;k<24;k++)printf("%s\"%016llx\"",k?",":"",(unsigned long long)ctx->sk[k]);printf("],\"c\":\"%016llx\"}",(unsigned long long)c);}
        dualform_tweak_ctx_free(ctx);dualform_tweak_ctx_free(again);ctx=NULL;again=NULL;
    }
    qsort(tweaks,n,16,cmp16);qsort(pairs,n,16,cmp16);size_t tweak_dup=0,pair_dup=0;
    for(size_t i=1;i<n;i++){tweak_dup+=!memcmp(tweaks+16*(i-1),tweaks+16*i,16);pair_dup+=!memcmp(pairs+16*(i-1),pairs+16*i,16);}
    printf("],\"word_collisions\":[");for(unsigned k=0;k<25;k++){qsort(words+k*n,n,sizeof(uint64_t),cmp64);size_t collisions=0;for(size_t i=1;i<n;i++)collisions+=words[k*n+i]==words[k*n+i-1];printf("%s%zu",k?",":"",collisions);}
    printf("],\"ones_totals\":[");for(unsigned k=0;k<25;k++)printf("%s%llu",k?",":"",(unsigned long long)ones[k]);
    printf("],\"executed\":%zu,\"repeat_contexts\":%llu,\"tweak_duplicates\":%zu,\"pair_collisions\":%zu,\"mismatches\":%llu,\"elapsed_seconds\":%.9f}\n",n,(unsigned long long)repeats,tweak_dup,pair_dup,(unsigned long long)mismatch,df_now()-t0);
    dualform_key_ctx_free(base);free(tweaks);free(pairs);free(words);return mismatch || tweak_dup || pair_dup?4:0;
fail:dualform_tweak_ctx_free(ctx);dualform_tweak_ctx_free(again);dualform_key_ctx_free(base);free(tweaks);free(pairs);free(words);return 3;
}
