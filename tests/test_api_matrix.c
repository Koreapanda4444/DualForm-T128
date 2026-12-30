#include "dualform.h"
#include "dualform_internal.h"
#include <assert.h>
#include <string.h>
typedef dualform_status (*block_fn)(const dualform_tweak_ctx*,const uint8_t*,size_t,uint8_t*,size_t);
int main(void) {
    uint8_t k[32]={0},t[16]={0};dualform_key_ctx *key=NULL,*bad_key=NULL;dualform_tweak_ctx *ctx=NULL,*bad_ctx=NULL;
    assert(dualform_key_ctx_create(&key,k,32)==DUALFORM_OK && dualform_tweak_ctx_create(&ctx,key,t,16)==DUALFORM_OK);
    assert(dualform_key_ctx_create(&bad_key,k,SIZE_MAX)==DUALFORM_ELENGTH && !bad_key);
    assert(dualform_tweak_ctx_create(&bad_ctx,key,t,SIZE_MAX)==DUALFORM_ELENGTH && !bad_ctx);
    block_fn funcs[]={dualform_encrypt_block,dualform_decrypt_block};
    for(unsigned f=0;f<2;f++) {
        for(unsigned in=0;in<=32;in++) {
            for(unsigned out=0;out<=32;out++) {
                uint8_t b[64],before[64],plain[16],expected[16];for(unsigned i=0;i<64;i++)b[i]=(uint8_t)(i*7+in+out);memcpy(before,b,64);memcpy(plain,b+in,16);
                assert(funcs[f](ctx,plain,16,expected,16)==DUALFORM_OK);
                int overlap=in!=out && in<out+16 && out<in+16;dualform_status st=funcs[f](ctx,b+in,16,b+out,16);
                if(overlap){assert(st==DUALFORM_EOVERLAP && !memcmp(b,before,64));}
                else {assert(st==DUALFORM_OK && !memcmp(b+out,expected,16));for(unsigned i=0;i<64;i++)if(i<out || i>=out+16)assert(b[i]==before[i]);}
            }
        }
        uint8_t input[16]={0},output[33],saved[33];memset(output,0x77,33);memcpy(saved,output,33);
        size_t lengths[]={0,15,17,SIZE_MAX};for(unsigned i=0;i<4;i++){assert(funcs[f](ctx,input,lengths[i],output+1,16)==DUALFORM_ELENGTH);assert(!memcmp(output,saved,33));}
        assert(funcs[f](ctx,input,16,output+1,SIZE_MAX)==DUALFORM_OK);assert(output[0]==0x77);for(unsigned i=17;i<33;i++)assert(output[i]==0x77);
        unsigned char snapshot[sizeof(*ctx)];memcpy(snapshot,ctx,sizeof(*ctx));
        assert(funcs[f](ctx,(const uint8_t*)(const void*)ctx,16,output,16)==DUALFORM_EOVERLAP);
        assert(funcs[f](ctx,input,16,(uint8_t*)(void*)ctx+1,16)==DUALFORM_EOVERLAP);assert(!memcmp(snapshot,ctx,sizeof(*ctx)));
    }
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(key);return 0;
}
