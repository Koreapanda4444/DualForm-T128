#include "dualform.h"
#include <assert.h>
_Static_assert(DUALFORM_KEY_BYTES==32u && DUALFORM_TWEAK_BYTES==16u && DUALFORM_BLOCK_BYTES==16u,"wire sizes");
_Static_assert(DUALFORM_OK==0 && DUALFORM_EINVAL==1 && DUALFORM_ELENGTH==2 && DUALFORM_ECAPACITY==3 && DUALFORM_EOVERLAP==4 && DUALFORM_ENOMEM==5 && DUALFORM_ECRYPTO==6,"status ABI");
int main(void) {
    dualform_status (*key_new)(dualform_key_ctx **,const uint8_t *,size_t)=dualform_key_ctx_create;
    dualform_status (*tweak_new)(dualform_tweak_ctx **,const dualform_key_ctx *,const uint8_t *,size_t)=dualform_tweak_ctx_create;
    dualform_status (*enc)(const dualform_tweak_ctx *,const uint8_t *,size_t,uint8_t *,size_t)=dualform_encrypt_block;
    dualform_status (*dec)(const dualform_tweak_ctx *,const uint8_t *,size_t,uint8_t *,size_t)=dualform_decrypt_block;
    void (*key_free)(dualform_key_ctx *)=dualform_key_ctx_free;
    void (*tweak_free)(dualform_tweak_ctx *)=dualform_tweak_ctx_free;
    assert(key_new && tweak_new && enc && dec && key_free && tweak_free);
    key_free(NULL);tweak_free(NULL);return 0;
}
