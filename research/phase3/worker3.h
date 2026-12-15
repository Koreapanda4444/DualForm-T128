#ifndef DF_WORKER3_H
#define DF_WORKER3_H
#include "research_helpers.h"
#include <stdio.h>
static int sample3(const char *label,const char *part,uint64_t j,uint64_t i,uint8_t *out,size_t n) {
    char domain[224];uint8_t index[20];int z=snprintf(domain,sizeof(domain),"DualForm-T128/research3/%s/%s",label,part);
    if(z<0 || (size_t)z>=sizeof(domain))return 0;
    df_store64(index,j);df_store32(index+8,0);df_store64(index+12,i);
    df_span spans[]={{domain,(size_t)z+1},{index,20}};return df_shake(spans,2,out,n);
}
static inline void hex(const uint8_t *p,size_t n) {for(size_t i=0;i<n;i++)printf("%02x",p[i]);}
#endif
