#include "dualform.h"
#include "df_memory.h"
#include <assert.h>
#include <openssl/crypto.h>
#include <string.h>
static size_t calls,temporary_calls,sixteen_byte_calls;
void __real_OPENSSL_cleanse(void *,size_t);
void __wrap_OPENSSL_cleanse(void *ptr,size_t size) {
    __real_OPENSSL_cleanse(ptr,size);
    const unsigned char *bytes=ptr;for(size_t i=0;i<size;i++)assert(bytes[i]==0);
    calls++;if(size==8 || size==192)temporary_calls++;if(size==16)sixteen_byte_calls++;
}
static void reset(long at) {df_test_fail_after=at;df_test_calls=0;}
int main(void) {
    uint8_t k[32]={1},t[16]={2},p[16]={3},c[16],d[16];dualform_key_ctx *key=NULL;dualform_tweak_ctx *ctx=NULL;
    reset(-1);assert(dualform_key_ctx_create(&key,k,32)==DUALFORM_OK);size_t key_calls=df_test_calls;dualform_key_ctx_free(key);key=NULL;
    for(size_t i=0;i<key_calls;i++){reset((long)i);assert(dualform_key_ctx_create(&key,k,32)!=DUALFORM_OK);assert(!key && !df_test_live);}
    reset(-1);assert(dualform_key_ctx_create(&key,k,32)==DUALFORM_OK);reset(-1);assert(dualform_tweak_ctx_create(&ctx,key,t,16)==DUALFORM_OK);size_t tweak_calls=df_test_calls;dualform_tweak_ctx_free(ctx);ctx=NULL;
    for(size_t i=0;i<tweak_calls;i++){reset((long)i);assert(dualform_tweak_ctx_create(&ctx,key,t,16)!=DUALFORM_OK);assert(!ctx && df_test_live==1);}
    reset(-1);assert(dualform_tweak_ctx_create(&ctx,key,t,16)==DUALFORM_OK);
    size_t before_blocks=sixteen_byte_calls;
    assert(dualform_encrypt_block(ctx,p,16,c,16)==DUALFORM_OK);assert(dualform_decrypt_block(ctx,c,16,d,16)==DUALFORM_OK && !memcmp(p,d,16));
    assert(sixteen_byte_calls-before_blocks==2);
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(key);
    assert(df_test_live==0 && calls>0 && temporary_calls>0);return 0;
}
