#include "dualform.h"
#include <assert.h>
#include <openssl/crypto.h>
#include <string.h>
#ifndef OPENSSL_THREADS
#error "Concurrent preparation test requires a thread-enabled OpenSSL build"
#endif
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
static HANDLE gate;
static void wait_gate(void) {assert(WaitForSingleObject(gate,INFINITE)==WAIT_OBJECT_0);}
#else
#include <pthread.h>
static pthread_mutex_t gate_mutex=PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t gate_cond=PTHREAD_COND_INITIALIZER;
static int gate_open;
static void wait_gate(void) {assert(!pthread_mutex_lock(&gate_mutex));while(!gate_open)assert(!pthread_cond_wait(&gate_cond,&gate_mutex));assert(!pthread_mutex_unlock(&gate_mutex));}
#endif
struct job {const dualform_key_ctx *key;const dualform_tweak_ctx *ctx;unsigned id;uint8_t expected[256][16];};
static void plain(uint8_t p[16],unsigned id,unsigned i) {for(unsigned k=0;k<16;k++)p[k]=(uint8_t)(17*k+id);p[15]=(uint8_t)i;}
#ifdef _WIN32
static DWORD WINAPI worker(LPVOID arg)
#else
static void *worker(void *arg)
#endif
{
    struct job *job=arg;wait_gate();
    for(unsigned j=0;j<512;j++) {
        uint8_t p[16],c[16],d[16];plain(p,job->id,j);
        assert(dualform_encrypt_block(job->ctx,p,16,c,16)==DUALFORM_OK && !memcmp(c,job->expected[j&255u],16));
        assert(dualform_decrypt_block(job->ctx,c,16,d,16)==DUALFORM_OK && !memcmp(d,p,16));
        if(j%32==0) {
            uint8_t t[16]={0};t[0]=(uint8_t)job->id;t[1]=(uint8_t)j;dualform_tweak_ctx *local=NULL;
            assert(dualform_tweak_ctx_create(&local,job->key,t,16)==DUALFORM_OK);
            assert(dualform_encrypt_block(local,p,16,c,16)==DUALFORM_OK && dualform_decrypt_block(local,c,16,d,16)==DUALFORM_OK && !memcmp(d,p,16));dualform_tweak_ctx_free(local);
        }
    }
    return 0;
}
int main(void) {
    uint8_t k[32]={1},t[16]={2};dualform_key_ctx *key=NULL;dualform_tweak_ctx *ctx=NULL;struct job jobs[8];
    assert(dualform_key_ctx_create(&key,k,32)==DUALFORM_OK && dualform_tweak_ctx_create(&ctx,key,t,16)==DUALFORM_OK);
#ifdef _WIN32
    HANDLE threads[8];gate=CreateEvent(NULL,TRUE,FALSE,NULL);assert(gate);
#else
    pthread_t threads[8];
#endif
    for(unsigned i=0;i<8;i++) {
        jobs[i].key=key;jobs[i].ctx=ctx;jobs[i].id=i;
        for(unsigned j=0;j<256;j++){uint8_t p[16];plain(p,i,j);assert(dualform_encrypt_block(ctx,p,16,jobs[i].expected[j],16)==DUALFORM_OK);}
#ifdef _WIN32
        threads[i]=CreateThread(NULL,0,worker,&jobs[i],0,NULL);assert(threads[i]);
#else
        assert(!pthread_create(&threads[i],NULL,worker,&jobs[i]));
#endif
    }
#ifdef _WIN32
    assert(SetEvent(gate));assert(WaitForMultipleObjects(8,threads,TRUE,INFINITE)==WAIT_OBJECT_0);for(unsigned i=0;i<8;i++)assert(CloseHandle(threads[i]));assert(CloseHandle(gate));
#else
    assert(!pthread_mutex_lock(&gate_mutex));gate_open=1;assert(!pthread_cond_broadcast(&gate_cond));assert(!pthread_mutex_unlock(&gate_mutex));for(unsigned i=0;i<8;i++)assert(!pthread_join(threads[i],NULL));assert(!pthread_cond_destroy(&gate_cond));assert(!pthread_mutex_destroy(&gate_mutex));
#endif
    dualform_tweak_ctx_free(ctx);dualform_key_ctx_free(key);return 0;
}
