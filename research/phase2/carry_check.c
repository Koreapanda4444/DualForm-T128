#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char **argv) {
    if(argc!=2)return 2;
    if(!strcmp(argv[1],"observed")) {
        uint64_t current[4][16]={{0}},next[4][16];current[0][0]=1;
        for(unsigned i=0;i<24;i++) {
            memset(next,0,sizeof(next));
            for(unsigned cc=0;cc<4;cc++) for(unsigned d=0;d<16;d++) for(unsigned x=0;x<4;x++) {
                unsigned a=x&1,b=x>>1,c=cc&1,cp=cc>>1;
                unsigned a2=a^((UINT32_C(1)<<10)>>i&1u),b2=b^((UINT32_C(17)>>i)&1u);
                unsigned s=a+b+c,sp=a2+b2+cp;
                unsigned nd=d;if(i>=20)nd|=((s^sp)&1u)<<(i-20);
                next[(s>>1)|((sp>>1)<<1)][nd]+=current[cc][d];
            }
            memcpy(current,next,sizeof(current));
        }
        printf("[");for(unsigned d=0;d<16;d++) {
            uint64_t sum=0;for(unsigned cc=0;cc<4;cc++)sum+=current[cc][d];
            printf("%s%llu",d?",":"",(unsigned long long)sum);
        }printf("]\n");return 0;
    }
    unsigned maxw=(unsigned)strtoul(argv[1],NULL,10);if(maxw<1 || maxw>6)return 2;
    for(unsigned w=1;w<=maxw;w++) {
        unsigned n=1u<<w;
        for(unsigned da=0;da<n;da++) for(unsigned db=0;db<n;db++) {
            unsigned counts[64]={0};
            for(unsigned a=0;a<n;a++) for(unsigned b=0;b<n;b++)counts[((a+b)^((a^da)+(b^db)))&(n-1)]++;
            printf("[%u,%u,%u",w,da,db);for(unsigned d=0;d<n;d++)printf(",%u",counts[d]);printf("]\n");
        }
    }
    return 0;
}
