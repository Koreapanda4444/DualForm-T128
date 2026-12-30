#include "dualform.h"
#include <assert.h>
#include <string.h>
int main(void) {
    uint8_t key_bytes[32],t0[16]={0},t1[16]={1},p[16]={3},before0[16],before1[16],out[16],back[16];
    memset(key_bytes,0x39,sizeof(key_bytes));dualform_key_ctx *key=NULL;dualform_tweak_ctx *a=NULL,*b=NULL;
    assert(dualform_key_ctx_create(&key,key_bytes,32)==DUALFORM_OK);
    assert(dualform_tweak_ctx_create(&a,key,t0,16)==DUALFORM_OK);
    assert(dualform_tweak_ctx_create(&b,key,t1,16)==DUALFORM_OK);
    assert(dualform_encrypt_block(a,p,16,before0,16)==DUALFORM_OK);
    assert(dualform_encrypt_block(b,p,16,before1,16)==DUALFORM_OK);
    memset(key_bytes,0x81,32);memset(t0,0x82,16);memset(t1,0x83,16);
    dualform_key_ctx_free(key);key=NULL;
    for(unsigned i=0;i<128;i++) {
        dualform_key_ctx *other=NULL;assert(dualform_key_ctx_create(&other,key_bytes,32)==DUALFORM_OK);dualform_key_ctx_free(other);
        assert(dualform_encrypt_block(a,p,16,out,16)==DUALFORM_OK && !memcmp(out,before0,16));
        assert(dualform_encrypt_block(b,p,16,out,16)==DUALFORM_OK && !memcmp(out,before1,16));
    }
    dualform_tweak_ctx_free(a);a=NULL;
    assert(dualform_decrypt_block(b,before1,16,back,16)==DUALFORM_OK && !memcmp(back,p,16));
    dualform_tweak_ctx_free(b);b=NULL;dualform_tweak_ctx_free(b);dualform_key_ctx_free(key);return 0;
}
