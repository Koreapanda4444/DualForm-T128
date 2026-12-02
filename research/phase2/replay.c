#include "research_helpers.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int decode(const char *s,uint8_t *out,size_t n) {
    if(strlen(s)!=2*n)return 0;
    for(size_t i=0;i<n;i++){unsigned x;if(sscanf(s+2*i,"%2x",&x)!=1)return 0;out[i]=(uint8_t)x;}return 1;
}
int main(void) {
    char line[1400],plain[33],keys[385];unsigned q;
    while(fgets(line,sizeof(line),stdin)) {
        uint8_t p[16],raw[192],out[16];uint64_t sk[24]={0};
        if(sscanf(line,"%u %32s %384s",&q,plain,keys)!=3 || q>24 || !decode(plain,p,16) || !decode(keys,raw,q*8))return 2;
        for(unsigned i=0;i<q;i++)sk[i]=df_load64(raw+8*i);
        df_prefix(sk,p,out,q,0);for(unsigned i=0;i<16;i++)printf("%02x",out[i]);printf("\n");
    }
    return ferror(stdin)?3:0;
}
