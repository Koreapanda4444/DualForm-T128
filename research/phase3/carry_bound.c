/* Independent integer carry-state count, at most30 processed bits (denominator<=2^60). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char **argv) {
    if(argc!=5)return 2;
    uint32_t alpha=(uint32_t)strtoul(argv[1],NULL,10),beta=(uint32_t)strtoul(argv[2],NULL,10);unsigned lo=(unsigned)strtoul(argv[3],NULL,10),hi=(unsigned)strtoul(argv[4],NULL,10);
    if(hi>=30 || hi<lo || hi-lo>=8)return 2;
    uint64_t states[2][2][256]={{{0}}},next[2][2][256];states[0][0][0]=1;
    for(unsigned i=0;i<=hi;i++) {
        memset(next,0,sizeof(next));
        for(unsigned c=0;c<2;c++) {
            for(unsigned cp=0;cp<2;cp++) {
                for(unsigned d=0;d<256;d++) {
                    if(!states[c][cp][d])continue;
                    for(unsigned a=0;a<2;a++) {
                        for(unsigned b=0;b<2;b++) {
                            unsigned sum=a+b+c,paired=(a^((alpha>>i)&1u))+(b^((beta>>i)&1u))+cp;unsigned nd=d;
                            if(i>=lo)nd|=((sum^paired)&1u)<<(i-lo);
                            next[sum>>1][paired>>1][nd]+=states[c][cp][d];
                        }
                    }
                }
            }
        }
        memcpy(states,next,sizeof(states));
    }
    printf("[");for(unsigned d=0;d<(1u<<(hi-lo+1));d++) {uint64_t count=0;for(unsigned c=0;c<2;c++)for(unsigned cp=0;cp<2;cp++)count+=states[c][cp][d];printf("%s%llu",d?",":"",(unsigned long long)count);}printf("]\n");return 0;
}
