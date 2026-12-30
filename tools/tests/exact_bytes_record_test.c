/* This translation unit intentionally has only one size and one direct
 * call site. Combining it with the varying-size checks changes x86 LTCG. */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include "../../src/qcommon/cod1_exact_bytes_r242.h"
typedef struct Record {unsigned words[4825];} record_t;
_Static_assert(sizeof(record_t)==19300 && __alignof(record_t)==4,"receipt shape");
__declspec(align(32)) static unsigned char red[19300+64],blue[19300+64];
static int compare(const record_t *a,const record_t *b){
    return R242ExactATRBytesEqual(a,b,sizeof(*a));
}
int main(int argc,char **argv){
    unsigned loops=0;
    for(int aa=0;aa<32;aa+=4)for(int ba=0;ba<32;ba+=4){
        unsigned char *x=red+aa,*y=blue+ba;
        memset(x,argc+1,19300);memset(y,argc+1,19300);
        for(int i=0;i<19300;i+=19299){
            if(!compare((record_t*)x,(record_t*)y))return 2;
            y[i]^=1;
            if(compare((record_t*)x,(record_t*)y))return 3;
            y[i]^=1;
            ++loops;
        }
    }
    printf("PASS record %u pairs %u bytes align %u AVX2 %d\n",loops,(unsigned)sizeof(record_t),(unsigned)__alignof(record_t),R325_HasAvx2());
    return 0;
}
