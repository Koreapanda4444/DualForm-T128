/* Thin test adapter: every functional value comes from the production library. */
#include "dualform_internal.h"
#include <inttypes.h>
#include <stdio.h>
int main(void) {
    uint64_t x;
    while(scanf("%" SCNx64,&x)==1) {
        printf("%016" PRIx64 " %016" PRIx64 " %016" PRIx64 "\n",df_substitute(x),df_even(x),df_odd(x));
    }
    return ferror(stdin)?1:0;
}
